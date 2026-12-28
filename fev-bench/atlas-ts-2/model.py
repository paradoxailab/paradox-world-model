"""Atlas-TS v2 (ParadoxAI Lab): Atlas-TS with a holdout-chosen statistical fallback, decided once per task.

Pre-registered in fev-bench/PREREG_FEV_V2.md of github.com/paradoxailab/paradox-world-model before any v2 run.

1. Atlas-TS is fitted exactly as v1 (package `atlas-ts`, pinned): on window 0's past data only, two context lengths
   tried with seed 1 on a holdout (the last H steps of each training series), seeds 1-3 at the chosen length, nine
   quantiles averaged.
2. On that same holdout (at most 1,000 series, fixed seed), Atlas-TS, AutoETS and AutoTheta are scored with the scaled
   quantile loss (pinball loss over the task's quantile levels and H steps, divided by the series' in-sample
   seasonal-naive MAE; mean over series).
3. A statistical model is used for the whole task only if its holdout loss is at least 10% lower than Atlas-TS's
   (the lower one if both qualify); otherwise Atlas-TS.
4. Every evaluation window is forecast by the chosen model from that window's own context. No covariates, no per-task
   or per-dataset settings. `training_time_s` covers the Atlas-TS fit and the selection.
"""

import warnings

import datasets
import numpy as np
import pandas as pd

import fev

MARGIN = 0.10          # a statistical model must be this much better on the holdout to replace Atlas-TS
MAX_SERIES = 1000      # holdout series scored for the choice
STAT_CONTEXT = 1000    # context points given to the statistical models (as fev's statsforecast wrapper)


class AtlasTS2Model(fev.ForecastingModel):
    model_name = "atlas-ts-2"
    trained_on_datasets = []

    def __init__(self, steps: int | None = None, device: str | None = None, batch_size: int = 1024):
        super().__init__()
        self.steps = steps
        self.device = device
        self.batch_size = batch_size
        self.choices: dict[str, dict] = {}            # task_name -> chosen model and holdout losses (for the log)

    # ---- shared helpers -------------------------------------------------------------------------------------
    def _device(self) -> str:
        if self.device is not None:
            return self.device
        import torch

        return "cuda" if torch.cuda.is_available() else "cpu"

    @staticmethod
    def _entries(window: fev.EvaluationWindow) -> tuple[list[dict], list[str]]:
        """One entry per univariate series, in the order of `convert_input_data(..., as_univariate=True)`."""
        past_df, _, _ = fev.convert_input_data(window, adapter="nixtla", as_univariate=True)
        entries, ids = [], []
        for uid, g in past_df.groupby("unique_id", sort=False):
            y = pd.to_numeric(g["y"], errors="coerce").to_numpy(dtype=np.float32)
            try:
                start = pd.Timestamp(g["ds"].iloc[0])
            except (TypeError, ValueError, OverflowError, pd.errors.OutOfBoundsDatetime):
                start = pd.Timestamp("2000-01-01")
            entries.append({"target": y, "start": start})
            ids.append(uid)
        return entries, ids

    def _steps(self, horizon: int) -> int:
        if self.steps is not None:
            return self.steps
        return 3000 if horizon <= 48 else (4000 if horizon <= 200 else 5000)

    @staticmethod
    def _season(task: fev.Task) -> int:
        m = int(task.seasonality or 1)
        return m if 1 <= m <= STAT_CONTEXT else 1

    @staticmethod
    def _stat_model(name: str, season: int):
        from statsforecast.models import AutoETS, AutoTheta

        return {"AutoETS": AutoETS(season_length=season), "AutoTheta": AutoTheta(season_length=season)}[name]

    @staticmethod
    def _levels(q_levels) -> list[int]:
        return sorted({round(abs(q - 0.5) * 200) for q in q_levels if round(abs(q - 0.5) * 200) > 0})

    @staticmethod
    def _q_from_sf(fc: pd.DataFrame, name: str, q_levels) -> np.ndarray:
        """statsforecast output columns -> [rows, len(q_levels)] quantiles."""
        cols = []
        for q in q_levels:
            lv = round(abs(q - 0.5) * 200)
            if lv == 0:
                cols.append(fc[name].to_numpy())
            elif q < 0.5:
                cols.append(fc[f"{name}-lo-{lv}"].to_numpy())
            else:
                cols.append(fc[f"{name}-hi-{lv}"].to_numpy())
        return np.stack(cols, 1)

    def _stat_forecast(self, contexts: list[np.ndarray], H: int, name: str, season: int, q_levels) -> np.ndarray:
        """Forecast each context with one statsforecast model; returns [n, len(q_levels), H] (+ median [n, H])."""
        from statsforecast import StatsForecast
        from statsforecast.models import SeasonalNaive

        rows = []
        for i, y in enumerate(contexts):
            y = pd.Series(np.asarray(y, dtype=np.float64)).ffill().fillna(0.0).to_numpy()[-STAT_CONTEXT:]
            if len(y) == 0:
                y = np.zeros(1)
            rows.append(pd.DataFrame({"unique_id": i, "ds": np.arange(len(y)), "y": y}))
        df = pd.concat(rows, ignore_index=True)
        sf = StatsForecast(models=[self._stat_model(name, season)], freq=1,
                           fallback_model=SeasonalNaive(season_length=season), n_jobs=-1, verbose=False)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fc = sf.forecast(h=H, df=df, level=self._levels(q_levels))
        if "unique_id" not in fc.columns:
            fc = fc.reset_index()
        fc = fc.sort_values(["unique_id", "ds"])
        Q = self._q_from_sf(fc, name, q_levels).reshape(len(contexts), H, len(q_levels)).transpose(0, 2, 1)
        med = fc[name].to_numpy().reshape(len(contexts), H)
        Q = np.where(np.isfinite(Q), Q, med[:, None, :])
        return np.nan_to_num(Q), np.nan_to_num(med)

    def _atlas_quantiles(self, ensemble, entries, q_levels) -> tuple[np.ndarray, np.ndarray]:
        import atlas_ts

        Q = np.concatenate([ensemble.quantiles(entries[s:s + self.batch_size])
                            for s in range(0, len(entries), self.batch_size)], 0)              # [n, 9, H]
        for i, e in enumerate(entries):                                                     # non-finite -> series mean
            bad = ~np.isfinite(Q[i])
            if bad.any():
                v = e["target"][np.isfinite(e["target"])]
                Q[i][bad] = float(v.mean()) if len(v) else 0.0
        if np.allclose(q_levels, atlas_ts.QL):
            Qt = Q
        else:
            Qt = np.stack([np.apply_along_axis(lambda c: np.interp(q_levels, atlas_ts.QL, c), 1, Q[i]) for i in range(len(Q))])
        mid = list(atlas_ts.QL).index(0.5)
        return Qt, Q[:, mid, :]

    @staticmethod
    def _sql(Q: np.ndarray, y: np.ndarray, contexts: list[np.ndarray], season: int, q_levels) -> float:
        """Scaled quantile loss, mean over series with a finite target and a positive scale."""
        qs = np.asarray(q_levels, dtype=np.float64)[None, :, None]
        out = []
        for i, c in enumerate(contexts):
            c = np.asarray(c, dtype=np.float64)
            m = season if len(c) > season else 1
            d = np.abs(c[m:] - c[:-m]) if len(c) > m else np.array([])
            d = d[np.isfinite(d)]
            scale = d.mean() if len(d) else np.nan
            t = y[i]
            ok = np.isfinite(t)
            if not ok.any() or not np.isfinite(scale) or scale <= 0:
                continue
            e = t[None, None, ok] - Q[i:i + 1][:, :, ok]
            pin = np.maximum(qs * e, (qs - 1) * e)
            out.append(2 * pin.mean() / scale)
        return float(np.mean(out)) if out else np.nan

    # ---- the rule ----------------------------------------------------------------------------------------------
    def _choose(self, ensemble, entries, H, season, q_levels) -> tuple[str, dict]:
        ok = [i for i, e in enumerate(entries) if len(e["target"]) > H + 1 and np.isfinite(e["target"][-H:]).any()]
        if not ok:
            return "atlas", {"reason": "no holdout"}
        rng = np.random.default_rng(0)
        if len(ok) > MAX_SERIES:
            ok = sorted(rng.choice(ok, MAX_SERIES, replace=False).tolist())
        ctx = [entries[i]["target"][:-H] for i in ok]
        tgt = np.stack([entries[i]["target"][-H:].astype(np.float64) for i in ok])
        hold = [{"target": c, "start": entries[i]["start"]} for c, i in zip(ctx, ok)]
        loss = {"atlas": self._sql(self._atlas_quantiles(ensemble, hold, q_levels)[0], tgt, ctx, season, q_levels)}
        for name in ("AutoETS", "AutoTheta"):
            try:
                loss[name] = self._sql(self._stat_forecast(ctx, H, name, season, q_levels)[0], tgt, ctx, season, q_levels)
            except Exception as err:                                                       # a failed model is not chosen
                loss[name] = np.nan
                loss[name + "_error"] = repr(err)[:200]
        best = "atlas"
        a = loss["atlas"]
        cands = [(loss[n], n) for n in ("AutoETS", "AutoTheta") if np.isfinite(loss[n])]
        if cands:
            lo, name = min(cands)
            if not np.isfinite(a) or lo <= (1 - MARGIN) * a:
                best = name
        return best, {"holdout_series": len(ok), **{k: (float(v) if isinstance(v, (int, float, np.floating)) else v)
                                                       for k, v in loss.items()}}

    def _fit_predict(self, task: fev.Task) -> list[datasets.DatasetDict]:
        import atlas_ts

        task.load_full_dataset()
        freq, H = task.freq, task.horizon
        season = self._season(task)
        q_levels = [float(q) for q in task.quantile_levels]
        train_entries, _ = self._entries(task.get_window(0))
        train_entries = [e for e in train_entries if np.isfinite(e["target"]).any()] or train_entries
        with self._record_training_time():
            ensemble, _ = atlas_ts.fit(train_entries, H, freq, task.seasonality, steps=self._steps(H),
                                       device=self._device(), log=lambda *a: None)
            choice, info = self._choose(ensemble, train_entries, H, season, q_levels)
        self.choices[task.task_name] = {"choice": choice, **info}

        out = []
        for window in task.iter_windows():
            entries, _ = self._entries(window)
            with self._record_inference_time():
                if choice == "atlas":
                    Qt, med = self._atlas_quantiles(ensemble, entries, q_levels)
                else:
                    Qt, med = self._stat_forecast([e["target"] for e in entries], window.horizon, choice, season, q_levels)
            df = {"predictions": med.reshape(-1)}
            for j, q in enumerate(task.quantile_levels):
                df[str(q)] = Qt[:, j, :].reshape(-1)
            out.append(fev.utils.convert_forecast_df_to_predictions(
                pd.DataFrame(df), horizon=window.horizon, quantile_levels=task.quantile_levels,
                target_columns=window.target_columns))
        return out
