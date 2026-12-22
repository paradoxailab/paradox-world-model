"""Atlas-TS (ParadoxAI Lab): the Atlas world-model core, trained from scratch on each task.

One model ensemble per task, fitted once on the history before the task's first cutoff (window 0's past data) and
applied to every window with that window's own context. No pretraining, no external data, covariates not used.
The final forecast is a fixed, pre-declared combination: each quantile is the average of the Atlas quantile and the mean
of two classical models (AutoETS and Dynamic Optimized Theta, StatsForecast) fitted on the same window's history.
The weight is fixed at 0.5 for every task; nothing is chosen per task.
The package (`atlas-ts`, pinned in requirements.txt) holds the model and the training protocol used for GIFT-Eval:
two context lengths tried with seed 1 on a holdout (the last H steps of each training series), seeds 1-3 at the chosen
length, nine quantiles averaged.
"""

import datasets
import numpy as np
import pandas as pd

import fev


class AtlasTSModel(fev.ForecastingModel):
    model_name = "atlas-ts"
    trained_on_datasets = []

    def __init__(self, steps: int | None = None, device: str | None = None, batch_size: int = 1024,
                 stat_weight: float = 0.5, stat_max_context: int = 1000):
        super().__init__()
        self.stat_weight = stat_weight
        self.stat_max_context = stat_max_context
        self.steps = steps
        self.device = device
        self.batch_size = batch_size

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

    def _stat_forecast(self, window: fev.EvaluationWindow, ids: list, seasonality: int,
                       quantile_levels: list[float]) -> tuple[np.ndarray, np.ndarray] | None:
        """Mean of AutoETS and Dynamic Optimized Theta: point [n, H] and quantiles [n, Q, H], rows in `ids` order."""
        import warnings

        from statsforecast import StatsForecast
        from statsforecast.models import AutoETS, DynamicOptimizedTheta, SeasonalNaive

        df, _, _ = fev.convert_input_data(window, adapter="nixtla", as_univariate=True)
        df = df[["unique_id", "ds", "y"]].copy()
        df["y"] = pd.to_numeric(df["y"], errors="coerce")
        if df["y"].isna().any():
            df["y"] = df.groupby("unique_id", sort=False)["y"].ffill()
            df["y"] = df.groupby("unique_id", sort=False)["y"].bfill()
            df = df.fillna(0.0)
        df = df.groupby("unique_id", sort=False).tail(self.stat_max_context).reset_index(drop=True)
        df["ds"] = df.groupby("unique_id", sort=False).cumcount()                  # integer time index
        m = seasonality if 1 < seasonality <= self.stat_max_context // 2 else 1
        models = [AutoETS(season_length=m), DynamicOptimizedTheta(season_length=m)]
        sf = StatsForecast(models=models, freq=1, fallback_model=SeasonalNaive(season_length=m), n_jobs=1)
        levels = sorted(set(round(abs(q - 0.5) * 200) for q in quantile_levels) - {0})
        H = window.horizon
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                f = sf.forecast(h=H, df=df, level=levels) if levels else sf.forecast(h=H, df=df)
        except Exception:
            return None
        names = [str(x) for x in models]
        f = f.reset_index() if "unique_id" not in f.columns else f
        g = {u: d for u, d in f.groupby("unique_id", sort=False)}
        P = np.zeros((len(ids), H)); Q = np.zeros((len(ids), len(quantile_levels), H))
        for i, u in enumerate(ids):
            d = g[u]
            P[i] = d[names].to_numpy(dtype=float).mean(1)
            for j, q in enumerate(quantile_levels):
                if abs(q - 0.5) < 1e-9:
                    Q[i, j] = P[i]
                else:
                    suf = f"-lo-{round(100 - 200 * q)}" if q < 0.5 else f"-hi-{round(200 * q - 100)}"
                    Q[i, j] = d[[n + suf for n in names]].to_numpy(dtype=float).mean(1)
        if not (np.isfinite(P).all() and np.isfinite(Q).all()):
            return None
        return P, Q

    def _steps(self, horizon: int) -> int:
        if self.steps is not None:
            return self.steps
        return 3000 if horizon <= 48 else (4000 if horizon <= 200 else 5000)

    def _fit_predict(self, task: fev.Task) -> list[datasets.DatasetDict]:
        import atlas_ts

        task.load_full_dataset()
        freq, H = task.freq, task.horizon
        device = self._device()
        train_entries, _ = self._entries(task.get_window(0))
        train_entries = [e for e in train_entries if np.isfinite(e["target"]).any()] or train_entries
        with self._record_training_time():
            ensemble, _ = atlas_ts.fit(train_entries, H, freq, task.seasonality, steps=self._steps(H), device=device,
                                       log=lambda *a: None)

        q_levels = [float(q) for q in task.quantile_levels]
        out = []
        for window in task.iter_windows():
            entries, ids = self._entries(window)
            with self._record_inference_time():
                Q = np.concatenate([ensemble.quantiles(entries[s:s + self.batch_size])
                                    for s in range(0, len(entries), self.batch_size)], 0)        # [n, 9, H]
            for i, e in enumerate(entries):                                                 # non-finite -> series mean
                bad = ~np.isfinite(Q[i])
                if bad.any():
                    v = e["target"][np.isfinite(e["target"])]
                    Q[i][bad] = float(v.mean()) if len(v) else 0.0
            if np.allclose(q_levels, atlas_ts.QL):
                Qt = Q
            else:                                                                           # other quantile levels
                Qt = np.stack([np.apply_along_axis(lambda c: np.interp(q_levels, atlas_ts.QL, c), 1, Q[i])
                               for i in range(len(Q))])
            mid = list(atlas_ts.QL).index(0.5)
            point = Q[:, mid, :]
            if self.stat_weight > 0:
                with self._record_inference_time():
                    st = self._stat_forecast(window, ids, task.seasonality, q_levels)
                if st is not None:
                    w = self.stat_weight
                    point = (1 - w) * point + w * st[0]
                    Qt = np.sort((1 - w) * Qt + w * st[1], axis=1)                     # keep quantiles ordered
            df = {"predictions": point.reshape(-1)}
            for j, q in enumerate(task.quantile_levels):
                df[str(q)] = Qt[:, j, :].reshape(-1)
            out.append(fev.utils.convert_forecast_df_to_predictions(
                pd.DataFrame(df), horizon=window.horizon, quantile_levels=task.quantile_levels,
                target_columns=window.target_columns))
        return out
