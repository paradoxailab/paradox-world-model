"""Atlas-TS: the Atlas world-model core for univariate forecasting, trained from scratch on each dataset (package module).

ParadoxAI Lab (paradoxailab.com), Apache-2.0. Model and training code: gift-eval/atlas_ts.py of
github.com/paradoxailab/paradox-world-model; `fit` below is the GIFT-Eval protocol (gift-eval/run_gifteval.py): two context
lengths tried with seed 1 on a holdout (the last H steps of every training series), then seeds 1-3 at the chosen length,
quantiles averaged.
"""

from __future__ import annotations

import math
import time

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F

QL = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9)
NQ = len(QL)
MID = NQ // 2
CLIP = 50.0          # standardised values are clipped to +-CLIP (cloud and traffic series have extreme spikes)
MAX_PARAMS = 10_000_000


# --------------------------------------------------------------------------------------------- calendar (forcing)
def calendar(index: pd.DatetimeIndex, freq: str) -> np.ndarray:
    """Calendar features in [-0.5, 0.5] for a DatetimeIndex, chosen by the data frequency. Shape [T, U], U >= 1."""
    f = pd.tseries.frequencies.to_offset(freq).name.upper()
    base = "".join(ch for ch in f if ch.isalpha())
    cols = []
    if base.startswith(("S", "T", "MIN", "H", "U", "L")):              # sub-daily
        cols += [index.minute / 59.0 - 0.5, index.hour / 23.0 - 0.5, index.dayofweek / 6.0 - 0.5,
                 (index.dayofyear - 1) / 365.0 - 0.5]
    elif base.startswith(("D", "B")):
        cols += [index.dayofweek / 6.0 - 0.5, (index.day - 1) / 30.0 - 0.5, (index.dayofyear - 1) / 365.0 - 0.5,
                 (index.month - 1) / 11.0 - 0.5]
    elif base.startswith("W"):
        cols += [(index.isocalendar().week.to_numpy(dtype=float) - 1) / 52.0 - 0.5, (index.month - 1) / 11.0 - 0.5]
    elif base.startswith("M"):
        cols += [(index.month - 1) / 11.0 - 0.5]
    elif base.startswith("Q"):
        cols += [(index.quarter - 1) / 3.0 - 0.5]
    if not cols:                                                        # yearly: one constant channel
        cols = [np.zeros(len(index))]
    return np.stack([np.asarray(c, dtype=np.float32) for c in cols], -1)


def n_calendar(freq: str) -> int:
    return calendar(pd.date_range("2000-01-01", periods=2, freq="D"), freq).shape[1]


def timestamps(start, n: int, freq: str) -> pd.DatetimeIndex:
    """n timestamps from a pandas Period start (gluonts entries carry a Period)."""
    if isinstance(start, pd.Period):
        return pd.period_range(start=start, periods=n, freq=start.freq).to_timestamp()
    return pd.date_range(pd.Timestamp(start), periods=n, freq=freq)


# --------------------------------------------------------------------------------------------- model
class Block(nn.Module):
    """Atlas block: x + W2 GELU(W1 LN(x)) (identical to atlas/atlas/model.py)."""

    def __init__(self, d, r=2, drop=0.0):
        super().__init__()
        self.n = nn.LayerNorm(d); self.a = nn.Linear(d, r * d); self.b = nn.Linear(r * d, d); self.drop = drop

    def forward(self, x):
        return x + F.dropout(self.b(F.gelu(self.a(self.n(x)))), self.drop, self.training)


class AtlasTS(nn.Module):
    def __init__(self, L, H, U, d=256, enc_depth=2, dyn_depth=2, lat_steps=8, mlp=2, drop=0.1):
        super().__init__()
        self.L, self.H, self.U = L, H, U
        self.S = max(1, min(lat_steps, H))
        self.k = math.ceil(H / self.S)
        self.cfg = dict(L=L, H=H, U=U, d=d, enc_depth=enc_depth, dyn_depth=dyn_depth, lat_steps=self.S, mlp=mlp, drop=drop)
        self.inp = nn.Linear(2 * L + U, d)
        self.enc = nn.ModuleList([Block(d, mlp, drop) for _ in range(enc_depth)])
        self.uemb = nn.Linear(self.k * U, d)
        self.dyn = nn.ModuleList([Block(d, mlp, drop) for _ in range(dyn_depth)])
        self.out_n = nn.LayerNorm(d)
        self.dec = nn.Linear(d, self.k * NQ)
        nn.init.zeros_(self.dec.weight); nn.init.zeros_(self.dec.bias)   # starts at persistence (the anchor)

    def n_params(self):
        return sum(p.numel() for p in self.parameters() if p.requires_grad)

    def forward(self, x, m, uf):
        """x, m [B, L]: standardised context (0 where unobserved) and observed flags; uf [B, S*k, U] future calendar.
        Returns quantiles [B, H, NQ] in standardised units, non-crossing, ordered as QL."""
        B = x.shape[0]
        z = self.inp(torch.cat([x * m, m, uf[:, 0]], -1))
        for b in self.enc:
            z = b(z)
        pos = torch.arange(1, self.L + 1, device=x.device, dtype=x.dtype)
        last = (m * pos).argmax(1, keepdim=True)                       # index of the last observed value
        anchor = torch.gather(x * m, 1, last)                          # [B, 1]; 0 (the window mean) if none observed
        outs = []
        for s in range(self.S):
            z = z + self.uemb(uf[:, s * self.k:(s + 1) * self.k].flatten(1))
            for b in self.dyn:
                z = b(z)
            outs.append(self.dec(self.out_n(z)).view(B, self.k, NQ))
        o = torch.cat(outs, 1)[:, :self.H]                              # [B, H, NQ]
        med = anchor + o[..., MID]
        lo = torch.cumsum(F.softplus(o[..., :MID].flip(-1)), -1)        # gaps below the median, nearest first
        hi = torch.cumsum(F.softplus(o[..., MID + 1:]), -1)             # gaps above the median
        return torch.cat([(med[..., None] - lo).flip(-1), med[..., None], med[..., None] + hi], -1)


def pinball(q, y, mask):
    """Mean quantile loss over observed horizon steps. q [B, H, NQ], y [B, H], mask [B, H] (bool)."""
    tau = torch.tensor(QL, device=q.device, dtype=q.dtype)
    e = y[..., None] - q
    l = torch.maximum(tau * e, (tau - 1) * e).sum(-1)                 # [B, H]
    w = mask.to(q.dtype)
    return (l * w).sum() / w.sum().clamp(min=1.0)


# --------------------------------------------------------------------------------------------- data
def window_stats(x, m):
    """Per-window location and scale from observed values only. x, m [B, L] (numpy)."""
    cnt = m.sum(1, keepdims=True)
    loc = np.where(cnt > 0, (x * m).sum(1, keepdims=True) / np.maximum(cnt, 1), 0.0)
    var = np.where(cnt > 0, (((x - loc) * m) ** 2).sum(1, keepdims=True) / np.maximum(cnt, 1), 0.0)
    std = np.sqrt(var)
    mabs = np.where(cnt > 0, (np.abs(x) * m).sum(1, keepdims=True) / np.maximum(cnt, 1), 0.0)
    # (nearly) constant window: fall back to the mean absolute value, and to 1 when the window is all zeros
    flat = std < 1e-8 + 1e-4 * mabs
    scale = np.where(flat, np.where(mabs > 0, mabs, 1.0), std)
    return loc.astype(np.float32), scale.astype(np.float32)


class SeriesStore:
    """All series of one dataset split with observed flags and calendar features, for window sampling."""

    def __init__(self, entries, L, H, freq, S_k):
        self.L, self.H, self.Sk = L, H, S_k
        self.y, self.m, self.cal = [], [], []
        for e in entries:
            y = np.asarray(e["target"], dtype=np.float32)
            if y.ndim > 1:
                raise ValueError("expected univariate targets; use to_univariate=True")
            ok = np.isfinite(y)
            self.y.append(np.where(ok, y, 0.0).astype(np.float32)); self.m.append(ok)
            # calendar for the whole series plus room for a horizon past its end
            self.cal.append(calendar(timestamps(e["start"], len(y) + S_k, freq), freq).astype(np.float16))
        self.U = self.cal[0].shape[1]
        self.n = np.array([len(v) for v in self.y])
        # windows whose horizon ends before the last H steps (the holdout); >= 1 so short series still appear
        self.w = np.maximum(self.n - 2 * H, 1).astype(np.float64); self.w /= self.w.sum()

    def _one(self, i, t):
        """Context ending before t, horizon from t (padded with unobserved steps at either end)."""
        L, H = self.L, self.H
        y, m = self.y[i], self.m[i]
        x = np.zeros(L, np.float32); mx = np.zeros(L, bool)
        a = max(0, t - L); seg = y[a:t]; x[L - len(seg):] = seg; mx[L - len(seg):] = m[a:t]
        yy = np.zeros(H, np.float32); my = np.zeros(H, bool)
        seg = y[t:t + H]; yy[:len(seg)] = seg; my[:len(seg)] = m[t:t + H]
        uf = self.cal[i][t:t + self.Sk].astype(np.float32)
        if len(uf) < self.Sk:
            uf = np.concatenate([uf, np.repeat(uf[-1:], self.Sk - len(uf), 0)], 0)
        return x, mx, yy, my, uf

    def batch(self, B, rng):
        idx = rng.choice(len(self.y), size=B, p=self.w)
        out = []
        for i in idx:
            T, hi = self.n[i], self.n[i] - 2 * self.H
            t = int(rng.integers(1, hi + 1)) if hi >= 1 else max(1, T - 2 * self.H)
            t = min(max(t, 1), max(T - self.H, 1))
            out.append(self._one(i, t))
        return [np.stack(z) for z in zip(*out)]

    def holdout(self, B):
        """The last H steps of every series, scored once (the validation target inside the training data)."""
        for s in range(0, len(self.y), B):
            out = [self._one(i, max(int(self.n[i]) - self.H, 1)) for i in range(s, min(s + B, len(self.y)))]
            yield [np.stack(z) for z in zip(*out)]


def to_torch(x, mx, yy, my, uf, device):
    loc, scale = window_stats(x, mx)
    xs = np.clip((x - loc) / scale, -CLIP, CLIP) * mx
    ys = np.clip((yy - loc) / scale, -CLIP, CLIP)
    T = lambda a, dt=torch.float32: torch.from_numpy(np.ascontiguousarray(a)).to(device=device, dtype=dt)
    return T(xs), T(mx), T(ys), T(my, torch.bool), T(uf)


# --------------------------------------------------------------------------------------------- training
def train_one(store, L, H, U, steps, batch, device, seed, lr=1e-3, patience=8, eval_every=100, log=print, **arch):
    torch.manual_seed(seed); rng = np.random.default_rng(seed)
    model = AtlasTS(L, H, U, **arch).to(device)
    assert model.n_params() <= MAX_PARAMS, model.n_params()
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
    warm = min(100, max(1, steps // 10))
    lr_at = lambda s: lr * s / warm if s <= warm else lr * (0.1 + 0.45 * (1 + math.cos(math.pi * (s - warm) / max(steps - warm, 1))))
    best, best_state, bad, t0 = math.inf, None, 0, time.time()
    vb = 256 if L <= 256 else 64
    for step in range(1, steps + 1):
        model.train()
        for g in opt.param_groups: g["lr"] = lr_at(step)
        xs, mx, ys, my, uf = to_torch(*store.batch(batch, rng), device)
        loss = pinball(model(xs, mx, uf), ys, my)
        if not torch.isfinite(loss):
            continue
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step()
        if step % eval_every == 0 or step == steps:
            model.eval(); tot = n = 0.0
            with torch.no_grad():
                for bt in store.holdout(vb):
                    xs, mx, ys, my, uf = to_torch(*bt, device)
                    l = pinball(model(xs, mx, uf), ys, my).item(); k = float(my.sum())
                    if math.isfinite(l) and k > 0: tot += l * k; n += k
            val = tot / n if n else math.inf
            if val < best - 1e-5:
                best, bad = val, 0; best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
            else:
                bad += 1
            if step % (eval_every * 5) == 0 or bad == 0:
                log(f"    seed {seed} step {step:5d} train {loss.item():.4f} holdout {val:.4f}{' *' if bad == 0 else ''} [{time.time() - t0:.0f}s]")
            if bad >= patience:
                break
    if best_state is not None:
        model.load_state_dict(best_state)
    model.eval()
    return model, dict(best_holdout=best, steps_run=step, seconds=time.time() - t0, params=model.n_params())


def context_candidates(H, season, min_len, cap=1024):
    """Two context lengths per configuration, chosen on the holdout (rules: PREREG_GIFTEVAL.md section 3)."""
    m = max(int(season), 1)
    a = int(min(max(2 * H, 2 * m, 32), cap))
    b = int(min(max(5 * H, 5 * m, 64), cap))
    lim = max(min_len - 1, 16)            # a context longer than the shortest series is mostly padding; keep >= 16
    out = sorted({max(16, min(a, max(lim, 16))), max(16, min(b, max(2 * lim, 16)))})
    return out


# --------------------------------------------------------------------------------------------- forecasting
class AtlasEnsemble:
    """Average of the quantiles of several seeds (rules: section 4)."""

    def __init__(self, models, freq, device):
        self.models, self.freq, self.device = models, freq, device
        self.L, self.H, self.U = models[0].L, models[0].H, models[0].U
        self.Sk = models[0].S * models[0].k

    @torch.no_grad()
    def quantiles(self, entries):
        """entries: gluonts test inputs. Returns [n, NQ, H] in data units."""
        X, M, UF = [], [], []
        for e in entries:
            y = np.asarray(e["target"], dtype=np.float32); ok = np.isfinite(y); y = np.where(ok, y, 0.0)
            x = np.zeros(self.L, np.float32); mx = np.zeros(self.L, bool)
            seg = y[-self.L:]; x[self.L - len(seg):] = seg; mx[self.L - len(seg):] = ok[-self.L:]
            ts = timestamps(e["start"], len(y) + self.Sk, self.freq)[len(y):]
            X.append(x); M.append(mx); UF.append(calendar(ts, self.freq))
        X, M, UF = np.stack(X), np.stack(M), np.stack(UF).astype(np.float32)
        loc, scale = window_stats(X, M)
        xs = torch.from_numpy(np.clip((X - loc) / scale, -CLIP, CLIP) * M).to(self.device)
        mt = torch.from_numpy(M.astype(np.float32)).to(self.device); ut = torch.from_numpy(UF).to(self.device)
        q = torch.stack([mdl(xs, mt, ut) for mdl in self.models]).mean(0).cpu().numpy()   # [n, H, NQ]
        q = np.sort(q, -1)                                                                 # averaging keeps order; guard
        q = q * scale[:, :, None] + loc[:, :, None]                                        # data units [n, H, NQ]
        a = getattr(self, "alpha", 1.0)
        if a < 1.0:                                   # shrink the median path toward the last observed value;
            last = np.array([X[i][M[i]][-1] if M[i].any() else loc[i, 0] for i in range(len(X))], np.float32)
            med = q[..., QL.index(0.5)]
            q = q + ((a - 1.0) * (med - last[:, None]))[..., None]                         # spreads unchanged
        return q.transpose(0, 2, 1)


def make_predictor(ensemble, batch_size=256):
    from gluonts.model.forecast import QuantileForecast
    from gluonts.model.predictor import Predictor

    class AtlasTSPredictor(Predictor):
        def __init__(self):
            super().__init__(prediction_length=ensemble.H)
            self.n_nonfinite = 0

        def predict(self, dataset, **kwargs):
            entries = list(dataset)
            for s in range(0, len(entries), batch_size):
                chunk = entries[s:s + batch_size]
                Q = ensemble.quantiles(chunk)
                for e, q in zip(chunk, Q):
                    bad = ~np.isfinite(q)
                    if bad.any():
                        v = np.asarray(e["target"], dtype=np.float64); fill = float(np.nanmean(v)) if np.isfinite(v).any() else 0.0
                        self.n_nonfinite += int(bad.sum()); q = np.where(bad, fill, q)
                    arr = np.concatenate([q.mean(0, keepdims=True), q], 0)          # "mean" = average of the 9 quantiles
                    yield QuantileForecast(forecast_arrays=arr, start_date=e["start"] + len(e["target"]),
                                           forecast_keys=["mean"] + [str(t) for t in QL], item_id=e.get("item_id"))

    return AtlasTSPredictor()


# --------------------------------------------------------------------------------------------- package API
__version__ = "0.2.0"
ARCH = dict(d=256, enc_depth=2, dyn_depth=2, lat_steps=8, mlp=2, drop=0.1)
SEEDS = (1, 2, 3)


def batch_for(L):
    return 256 if L <= 256 else (128 if L <= 512 else 64)


ALPHAS = (0.0, 0.25, 0.5, 0.75, 1.0)


def choose_shrinkage(ens, entries, H, batch=1024):
    """One output setting per task, chosen on the training holdout (the last H steps of every training series):
    alpha in ALPHAS scales the predicted median path's departure from the last observed value (1 = the model as
    trained, 0 = the last value held, quantile spreads from the model either way). Guards against tasks with too
    little history for a model trained from scratch; it never looks at the evaluation windows."""
    ctx, truth = [], []
    for e in entries:
        y = np.asarray(e["target"], dtype=np.float32)
        if len(y) > H + 1 and np.isfinite(y[:-H]).any() and np.isfinite(y[-H:]).any():
            ctx.append({"target": y[:-H], "start": e["start"]}); truth.append(y[-H:])
    if not ctx:
        return 1.0, {}
    ens.alpha = 1.0
    Q = np.concatenate([ens.quantiles(ctx[s:s + batch]) for s in range(0, len(ctx), batch)], 0)   # [n, NQ, H]
    Y = np.stack(truth); ok = np.isfinite(Y); Y = np.where(ok, Y, 0.0)
    last = np.array([c["target"][np.isfinite(c["target"])][-1] for c in ctx], np.float32)
    med = Q[:, QL.index(0.5), :]
    tau = np.asarray(QL, np.float32)[None, :, None]
    scale = np.abs(Y - last[:, None]).sum(1) / np.maximum(ok.sum(1), 1) + 1e-6   # per-series scale, so big series
    scores = {}                                                                   # do not dominate the choice
    for a in ALPHAS:
        q = Q + ((a - 1.0) * (med - last[:, None]))[:, None, :]
        e = Y[:, None, :] - q
        l = (np.maximum(tau * e, (tau - 1) * e).mean(1) * ok).sum(1) / np.maximum(ok.sum(1), 1)
        scores[a] = float(np.mean(l / scale))
    best = min(scores, key=lambda a: (round(scores[a], 6), -a))                   # ties go to the trained model
    return best, {str(k): round(v, 5) for k, v in scores.items()}


def fit(entries, H, freq, season, steps=3000, device="cpu", patience=8, eval_every=100, lr=1e-3, log=print):
    """entries: list of {"target": 1-d array (NaN = missing), "start": pandas Timestamp or Period}.
    Returns (AtlasEnsemble, info). AtlasEnsemble.quantiles(entries) -> [n, 9, H] for the quantiles QL."""
    Sk = max(1, min(ARCH["lat_steps"], H)); Sk = Sk * -(-H // Sk)
    min_len = min(len(e["target"]) for e in entries)
    cands = context_candidates(H, season, min_len)
    tried = {}
    for L in cands:
        store = SeriesStore(entries, L, H, freq, Sk)
        m, info = train_one(store, L, H, store.U, steps, batch_for(L), device, SEEDS[0], lr=lr, patience=patience,
                            eval_every=eval_every, log=log, **ARCH)
        tried[L] = (m, info, store)
        log(f"  L={L}: holdout pinball {info['best_holdout']:.4f} ({info['params']:,} params)")
    L = min(tried, key=lambda k: tried[k][1]["best_holdout"])
    models, infos = [tried[L][0]], [tried[L][1]]
    for s in SEEDS[1:]:
        m, info = train_one(tried[L][2], L, H, tried[L][2].U, steps, batch_for(L), device, s, lr=lr, patience=patience,
                            eval_every=eval_every, log=log, **ARCH)
        models.append(m); infos.append(info)
    ens = AtlasEnsemble(models, freq, device)
    alpha, scores = choose_shrinkage(ens, entries, H)
    ens.alpha = alpha
    log(f"  median shrinkage toward the last value: alpha={alpha} (holdout pinball {scores})")
    return ens, dict(shrinkage_alpha=alpha, shrinkage_holdout=scores, context_candidates=cands, context_chosen=L,
                                                     holdout={str(k): v[1]["best_holdout"] for k, v in tried.items()},
                                                     seeds=[dict(seed=s, **i) for s, i in zip(SEEDS, infos)])
