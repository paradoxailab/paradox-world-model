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
        from statsforecast.models import AutoARIMA, AutoETS, AutoTheta, RandomWalkWithDrift, SeasonalNaive

        return {"AutoETS": lambda: AutoETS(season_length=season), "AutoTheta": lambda: AutoTheta(season_length=season),
                "AutoARIMA": lambda: AutoARIMA(season_length=season), "Drift": lambda: RandomWalkWithDrift(),
                "SeasonalNaive": lambda: SeasonalNaive(season_length=season)}[name]()

    @staticmethod
    def _levels(q_levels) -> list[int]:
        return sorted({round(abs(q - 0.5) * 200) for q in q_levels if round(abs(q - 0.5) * 200) > 0})

    @staticmethod
    def _q_from_sf(fc: pd.DataFrame, name: str, q_levels) -> np.ndarray:
        name = {"Drift": "RWD"}.get(name, name)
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
        if name in NP_MODELS:
            return np_quantiles(contexts, H, name, season, q_levels)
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
        med = fc[{"Drift": "RWD"}.get(name, name)].to_numpy().reshape(len(contexts), H)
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



# ---- two non-transformer forecasters for the pool (experiments) ------------------------------------------------
def _norm(y):
    y = pd.Series(np.asarray(y, dtype=np.float64)).ffill().bfill().fillna(0.0).to_numpy()
    mu, sd = y.mean(), y.std()
    return y, mu, (sd if sd > 1e-8 else 1.0)


def hankel_dmd(y, H, season=1, max_len=1024, max_rank=20):
    """Koopman / Hankel-DMD: linear dynamics on a delay embedding, rolled forward H steps."""
    y, mu, sd = _norm(y)
    z = ((y - mu) / sd)[-max_len:]
    n = len(z)
    if n < 8:
        return np.full(H, y[-1])
    d = int(min(max(2 * season, 8), 64, n // 3))
    X = np.stack([z[i:n - d + i] for i in range(d)])               # [d, n-d]
    X0, X1 = X[:, :-1], X[:, 1:]
    U, S, Vt = np.linalg.svd(X0, full_matrices=False)
    e = np.cumsum(S ** 2) / max((S ** 2).sum(), 1e-12)
    r = int(min(max_rank, max(1, np.searchsorted(e, 0.999) + 1)))
    U, S, Vt = U[:, :r], S[:r], Vt[:r]
    A = U.T @ X1 @ Vt.T @ np.diag(1 / S)                             # reduced operator [r, r]
    ev = np.abs(np.linalg.eigvals(A)).max()
    if ev > 1.0:                                                     # keep the rollout stable
        A = A / ev
    x = U.T @ X[:, -1]
    out = []
    for _ in range(H):
        x = A @ x
        out.append((U @ x)[-1])
    f = np.asarray(out) * sd + mu
    lo, hi = y.min() - 2 * (y.max() - y.min()), y.max() + 2 * (y.max() - y.min())
    return np.clip(f, lo, hi)


_RES = {}


def _reservoir(n_res, rho, seed):
    """The fixed random reservoir, built once per (size, radius, seed); identical to building it per series."""
    k = (n_res, rho, seed)
    if k not in _RES:
        rng = np.random.default_rng(seed)
        Wr = rng.normal(size=(n_res, n_res)) * (rng.random((n_res, n_res)) < 0.05)
        Wr *= rho / max(np.abs(np.linalg.eigvals(Wr)).max(), 1e-8)
        _RES[k] = (Wr, rng.uniform(-0.5, 0.5, size=(n_res, 2)))
    return _RES[k]


def echo_state(y, H, n_res=200, rho=0.9, leak=0.3, ridge=1e-4, max_len=1024, seed=0):
    """Reservoir computing: fixed random recurrent network, linear readout by ridge regression, recursive rollout."""
    y, mu, sd = _norm(y)
    z = ((y - mu) / sd)[-max_len:]
    if len(z) < 20:
        return np.full(H, y[-1])
    Wr, Win = _reservoir(n_res, rho, seed)
    x = np.zeros(n_res); states = []
    for t in range(len(z) - 1):
        x = (1 - leak) * x + leak * np.tanh(Wr @ x + Win @ np.array([1.0, z[t]]))
        states.append(np.concatenate([[1.0, z[t]], x]))
    S = np.asarray(states)[10:]; T = z[11:]
    w = np.linalg.solve(S.T @ S + ridge * np.eye(S.shape[1]), S.T @ T)
    u = z[-1]; out = []
    for _ in range(H):
        x = (1 - leak) * x + leak * np.tanh(Wr @ x + Win @ np.array([1.0, u]))
        u = float(np.clip(np.concatenate([[1.0, u], x]) @ w, -10, 10))
        out.append(u)
    return np.asarray(out) * sd + mu


NP_MODELS = {"HankelDMD": hankel_dmd, "ESN": echo_state}


def np_quantiles(contexts, H, name, season, q_levels):
    """Point forecast from a numpy model; quantiles from the task's pooled, scaled backtest errors per horizon step."""
    f = NP_MODELS[name]
    kw = {"season": season} if name == "HankelDMD" else {}
    pts = np.stack([f(c, H, **kw) for c in contexts])
    errs = []
    for c in contexts[:300]:
        c = np.asarray(c, dtype=np.float64)
        if len(c) <= 2 * H + 8:
            continue
        b = f(c[:-H], H, **kw); t = c[-H:]
        sc = np.nanmean(np.abs(np.diff(c[np.isfinite(c)]))) or 1.0
        errs.append((t - b) / sc)
    E = np.asarray(errs) if errs else np.zeros((1, H))
    qe = np.nanquantile(E, q_levels, axis=0) if np.isfinite(E).any() else np.zeros((len(q_levels), H))  # [Q, H]
    qe = np.nan_to_num(qe)
    sc = np.array([np.nanmean(np.abs(np.diff(np.asarray(c, float)[np.isfinite(np.asarray(c, float))]))) or 1.0
                   for c in contexts])
    sc = np.nan_to_num(sc, nan=1.0)
    Q = pts[:, None, :] + sc[:, None, None] * qe[None]
    return np.sort(Q, axis=1), pts


class AtlasTSX1Model(AtlasTS2Model):
    """Atlas-TS-X1: per-task, per-quantile combination weights over a pool of forecasters, fitted on the task's own
    training holdout by linear programming (minimum scaled pinball loss, weights >= 0 summing to 1).
    Pre-registered in fev-bench/PREREG_X1.md."""

    model_name = "atlas-ts-x1"
    POOL = ("AutoETS", "AutoTheta", "AutoARIMA", "Drift", "SeasonalNaive", "HankelDMD", "ESN")
    MAX_POINTS = 20000
    # X1.1 (PREREG_X1.md, amendment of 29 Dec 2026): runtime limits only, the combination rule is unchanged.
    MAX_SERIES_X1 = 500          # holdout series used to fit the weights (was MAX_SERIES = 1,000)
    ARIMA_MAX_SEASON = 12        # AutoARIMA joins the pool only when the seasonal period is at most 12
    PROBE = 20                   # series timed first, to project each model's holdout runtime
    BUDGET_S = 240.0             # a model projected to take longer than this on the holdout is left out of the pool
    skipped: dict = {}

    @staticmethod
    def _scales(contexts, season):
        out = []
        for c in contexts:
            c = np.asarray(c, dtype=np.float64)
            m = season if len(c) > season else 1
            d = np.abs(c[m:] - c[:-m]) if len(c) > m else np.array([])
            d = d[np.isfinite(d)]
            out.append(d.mean() if len(d) and d.mean() > 0 else np.nan)
        return np.array(out)

    def _pool_forecasts(self, ensemble, entries_or_ctx, H, season, q_levels, is_entries=True):
        ctx = [e["target"] for e in entries_or_ctx] if is_entries else entries_or_ctx
        ents = entries_or_ctx if is_entries else [{"target": c, "start": pd.Timestamp("2000-01-01")} for c in ctx]
        import time

        F = {"atlas": self._atlas_quantiles(ensemble, ents, q_levels)[0]}
        self.skipped = {}
        for name in self.POOL:
            if name == "AutoARIMA" and season > self.ARIMA_MAX_SEASON:
                self.skipped[name] = f"season {season} > {self.ARIMA_MAX_SEASON}"
                continue
            try:
                p = min(self.PROBE, len(ctx))
                t0 = time.time()
                first = self._stat_forecast(ctx[:p], H, name, season, q_levels)[0]
                proj = (time.time() - t0) * len(ctx) / max(p, 1)
                if proj > self.BUDGET_S:
                    self.skipped[name] = f"projected {proj:.0f}s > {self.BUDGET_S:.0f}s"
                    continue
                rest = self._stat_forecast(ctx[p:], H, name, season, q_levels)[0] if len(ctx) > p else first[:0]
                F[name] = np.concatenate([first, rest], 0)
            except Exception as err:
                self.skipped[name] = repr(err)[:120]
        return F

    @classmethod
    def _fit_weights(cls, F, y, scale, q_levels):
        """F: {name: [n, Q, H]}, y: [n, H], scale: [n]. Returns names, W [Q, K]."""
        from scipy.optimize import linprog
        from scipy.sparse import csr_matrix, hstack, identity

        names = list(F)
        ok = np.isfinite(y) & np.isfinite(scale)[:, None]
        for n in names:
            ok &= np.isfinite(F[n]).all(1)
        idx = np.argwhere(ok)
        if len(idx) == 0:
            W = np.zeros((len(q_levels), len(names))); W[:, names.index("atlas")] = 1.0
            return names, W
        if len(idx) > cls.MAX_POINTS:
            idx = idx[np.random.default_rng(0).choice(len(idx), cls.MAX_POINTS, replace=False)]
        i, h = idx[:, 0], idx[:, 1]
        s = scale[i]; yv = y[i, h] / s
        W = np.zeros((len(q_levels), len(names)))
        for qi, q in enumerate(q_levels):
            X = np.stack([F[n][i, qi, h] / s for n in names], 1)            # [m, K]
            m, K = X.shape
            c = np.concatenate([np.zeros(K), np.full(m, q), np.full(m, 1 - q)]) / m
            A_eq = hstack([csr_matrix(X), identity(m, format="csr"), -identity(m, format="csr")]).tocsr()
            A_eq = __import__("scipy.sparse", fromlist=["vstack"]).vstack(
                [A_eq, csr_matrix(np.concatenate([np.ones(K), np.zeros(2 * m)])[None, :])]).tocsr()
            b_eq = np.concatenate([yv, [1.0]])
            r = linprog(c, A_eq=A_eq, b_eq=b_eq, bounds=[(0, None)] * (K + 2 * m), method="highs")
            if r.success:
                W[qi] = np.clip(r.x[:K], 0, None); W[qi] /= W[qi].sum() or 1.0
            else:
                W[qi, names.index("atlas")] = 1.0
        return names, W

    @staticmethod
    def _combine(F, names, W):
        ks = [k for k, n in enumerate(names) if n in F]
        tot = W[:, ks].sum(1)
        tot = np.where(tot > 0, tot, 1.0)
        Q = sum(W[None, :, k, None] * F[names[k]] for k in ks) / tot[None, :, None]
        return np.sort(Q, axis=1)                                            # no quantile crossing

    def _weights(self, ensemble, entries, H, season, q_levels):
        ok = [i for i, e in enumerate(entries) if len(e["target"]) > H + 1 and np.isfinite(e["target"][-H:]).any()]
        if not ok:
            return ["atlas"], np.ones((len(q_levels), 1)), {"reason": "no holdout"}
        if len(ok) > self.MAX_SERIES_X1:
            ok = sorted(np.random.default_rng(0).choice(ok, self.MAX_SERIES_X1, replace=False).tolist())
        hold = [{"target": entries[i]["target"][:-H], "start": entries[i]["start"]} for i in ok]
        y = np.stack([entries[i]["target"][-H:].astype(np.float64) for i in ok])
        F = self._pool_forecasts(ensemble, hold, H, season, q_levels)
        names, W = self._fit_weights(F, y, self._scales([h["target"] for h in hold], season), q_levels)
        return names, W, {"pool": names, "weights": np.round(W, 3).tolist(), "skipped": dict(self.skipped)}

    def _fit_predict(self, task):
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
            names, W, info = self._weights(ensemble, train_entries, H, season, q_levels)
        self.choices[task.task_name] = info
        out = []
        for window in task.iter_windows():
            entries, _ = self._entries(window)
            with self._record_inference_time():
                F = {"atlas": self._atlas_quantiles(ensemble, entries, q_levels)[0]}
                for n in names:
                    if n != "atlas" and W[:, names.index(n)].max() > 0:
                        F[n] = self._stat_forecast([e["target"] for e in entries], window.horizon, n, season, q_levels)[0]
                Qt = self._combine(F, names, W)
            mid = q_levels.index(0.5) if 0.5 in q_levels else len(q_levels) // 2
            df = {"predictions": Qt[:, mid, :].reshape(-1)}
            for j, q in enumerate(task.quantile_levels):
                df[str(q)] = Qt[:, j, :].reshape(-1)
            out.append(fev.utils.convert_forecast_df_to_predictions(
                pd.DataFrame(df), horizon=window.horizon, quantile_levels=task.quantile_levels,
                target_columns=window.target_columns))
        return out


class AtlasTSX12Model(AtlasTSX1Model):
    """Atlas-TS-X1.2 (PREREG_X12.md): X1.1 made robust.

    * three rolling holdout windows instead of one (the last H steps, the H before them, the H before those),
      at most 300 series per window;
    * the weights are first fitted on the two older windows and checked on the newest: unless the combination's scaled
      pinball loss there is at least 3% below Atlas-TS's, the task uses Atlas-TS alone; if it passes, the weights are
      refitted on all three windows;
    * the fitted weights are shrunk half-way to Atlas-TS (w = 0.5 * w_LP + 0.5 * atlas);
    * every pool member's quantiles are clipped to [min - 2 * range, max + 2 * range] of the series' own context, and
      non-finite values fall back to Atlas-TS's.
    """

    model_name = "atlas-ts-x12"
    N_WINDOWS = 3
    SERIES_PER_WINDOW = 300
    GUARD = 0.03
    SHRINK = 0.5

    def _stat_forecast(self, contexts, H, name, season, q_levels):
        Q, med = super()._stat_forecast(contexts, H, name, season, q_levels)
        lo = np.empty(len(contexts)); hi = np.empty(len(contexts))
        for i, c in enumerate(contexts):
            c = np.asarray(c, dtype=np.float64); c = c[np.isfinite(c)]
            if len(c) == 0:
                lo[i], hi[i] = -1.0, 1.0
            else:
                r = c.max() - c.min() or max(abs(c.max()), 1.0)
                lo[i], hi[i] = c.min() - 2 * r, c.max() + 2 * r
        Q = np.clip(np.where(np.isfinite(Q), Q, np.nan), lo[:, None, None], hi[:, None, None])
        med = np.clip(np.where(np.isfinite(med), med, np.nan), lo[:, None], hi[:, None])
        return Q, med

    @staticmethod
    def _combine(F, names, W):
        atlas = F["atlas"]
        G = {k: np.where(np.isfinite(v), v, atlas) for k, v in F.items()}
        return AtlasTSX1Model._combine(G, names, W)

    def _windows(self, entries, H):
        """Holdout window j (0 = newest): context = series[:-(j+1)H], target = the next H steps."""
        rng = np.random.default_rng(0)
        out = []
        for j in range(self.N_WINDOWS):
            cut = (j + 1) * H
            ok = [i for i, e in enumerate(entries)
                  if len(e["target"]) > cut + max(H, 8) and np.isfinite(e["target"][len(e["target"]) - cut:][:H]).any()]
            if len(ok) > self.SERIES_PER_WINDOW:
                ok = sorted(rng.choice(ok, self.SERIES_PER_WINDOW, replace=False).tolist())
            if not ok:
                break
            ctx = [entries[i]["target"][:len(entries[i]["target"]) - cut] for i in ok]
            y = np.stack([entries[i]["target"][len(entries[i]["target"]) - cut:][:H].astype(np.float64) for i in ok])
            out.append((ctx, y, [entries[i]["start"] for i in ok]))
        return out

    @staticmethod
    def _loss(Q, y, scale, q_levels):
        qs = np.asarray(q_levels, dtype=np.float64)[None, :, None]
        ok = np.isfinite(y) & np.isfinite(scale)[:, None]
        e = np.where(ok[:, None, :], y[:, None, :] - Q, 0.0) / np.where(np.isfinite(scale), scale, 1.0)[:, None, None]
        pin = np.maximum(qs * e, (qs - 1) * e)
        return float(2 * pin.sum() / max(ok.sum() * len(q_levels), 1))

    def _weights(self, ensemble, entries, H, season, q_levels):
        wins = self._windows(entries, H)
        if len(wins) < 2:
            return ["atlas"], np.ones((len(q_levels), 1)), {"reason": f"{len(wins)} holdout window(s); Atlas-TS alone"}
        n_total = sum(len(w[0]) for w in wins)
        Fs, ys, ss = [], [], []
        budget, self.BUDGET_S = self.BUDGET_S, self.BUDGET_S * len(wins[0][0]) / max(n_total, 1)   # budget over all windows
        try:
            for ctx, y, starts in wins:
                hold = [{"target": c, "start": s} for c, s in zip(ctx, starts)]
                Fs.append(self._pool_forecasts(ensemble, hold, H, season, q_levels))
                ys.append(y); ss.append(self._scales(ctx, season))
        finally:
            self.BUDGET_S = budget
        common = [n for n in Fs[0] if all(n in F for F in Fs)]
        cat = lambda parts: {n: np.concatenate([F[n] for F in parts], 0) for n in common}
        # 1. fit on the older windows, check on the newest
        names, W_old = self._fit_weights(cat(Fs[1:]), np.concatenate(ys[1:]), np.concatenate(ss[1:]), q_levels)
        W_old = self.SHRINK * W_old + (1 - self.SHRINK) * np.eye(len(names))[names.index("atlas")][None, :]
        F0 = {n: Fs[0][n] for n in common}
        l_atlas = self._loss(F0["atlas"], ys[0], ss[0], q_levels)
        l_comb = self._loss(self._combine(F0, names, W_old), ys[0], ss[0], q_levels)
        info = {"windows": len(wins), "series": [len(w[0]) for w in wins], "guard_atlas": l_atlas, "guard_comb": l_comb}
        if not (np.isfinite(l_comb) and np.isfinite(l_atlas) and l_comb <= (1 - self.GUARD) * l_atlas):
            return ["atlas"], np.ones((len(q_levels), 1)), {**info, "reason": "guard: combination not 3% better"}
        # 2. refit on all windows, shrink
        names, W = self._fit_weights(cat(Fs), np.concatenate(ys), np.concatenate(ss), q_levels)
        W = self.SHRINK * W + (1 - self.SHRINK) * np.eye(len(names))[names.index("atlas")][None, :]
        return names, W, {**info, "pool": names, "weights": np.round(W, 3).tolist(), "skipped": dict(self.skipped)}
