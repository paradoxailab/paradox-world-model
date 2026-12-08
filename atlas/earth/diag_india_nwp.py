"""Part 2 of the post-hoc India diagnostic (diag_india_v2.py found: v2 was 17% BETTER than v1 in India on the Sep-Dec
2025 validation period, 9% worse on 2026, and v2 with guidance switched off equals v1 on 2026, with a warm
afternoon bias of up to +1.1 C — so the 2026 guidance at Indian stations misleads v2).

Which system, and what changed? For each guidance system (IFS, GFS, AIFS) and each month 2024-02..2026-11:
  - raw forecast minus observation (bias) and MAE of T and Td at the guidance steps 3..24 h, India vs 400 other stations,
    overall and for the Indian afternoon (06-12 UTC);
  - v2 on India 2026 with ONE system's guidance switched off (its 6 channels and flag set to 0).
Post-hoc; changes no scored result.
"""
import argparse, json, os, sys

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import train_earth as T                                      # noqa: E402

SYS = ("ifs", "gfs", "aifs")
log = T.log


class DropGuide:
    def __init__(self, g, k):
        self.g, self.k = g, k

    def day_index(self, date):
        return self.g.day_index(date)

    def get(self, sites, days):
        out = self.g.get(sites, days).clone()
        out[..., 6 * self.k:6 * self.k + 6] = 0; out[..., 18 + self.k] = 0
        return out


def main(a):
    import score_earth as S
    import train_earth_v2 as V
    T.SPLIT = {"h": ("2024-01-01", "2026-01-01", "2026-12-01"), "D": ("2024-01-01", "2026-01-01", "2026-12-01"),
               "M": ("2015-01", "2018-01", "2026-01")}
    E = T.load_elements(only="weather"); S.extend(E, a.extend); el = E["weather"]
    G = V.Guide(el, "weather", a.nwp, a.guide)
    ids = [str(i) for i in el.ids]; india = np.where([i.startswith(a.india_prefix) for i in ids])[0]
    rng = np.random.default_rng(801)
    rest = np.setdiff1d(np.arange(len(ids)), india); other = np.sort(rng.choice(rest, min(400, len(rest)), replace=False))
    mu, sd = el.mu.reshape(-1), el.sd.reshape(-1)
    Z = el.Z
    R = G.R                                                       # [D, 9, N, 3, 5] float16 (T, Td, WS, WD, SLP raw)
    out = {"monthly": {}}
    months = np.arange(np.datetime64("2024-02"), np.datetime64("2026-12"))
    for m in months:
        d0 = G.day_index(str(m) + "-01"); d1 = G.day_index(str(m + 1) + "-01")
        for gname, sites in (("India", india), ("other", other)):
            st = torch.as_tensor(sites)
            for k, sysn in enumerate(SYS):
                acc = {}
                for v, vn, jn in ((0, "T", 0), (1, "Td", 1)):
                    errs, errs_pm = [], []
                    for d in range(d0, d1):
                        t00 = T.idx_of(el.t0, "h", str(G.days[d]) + "T00")
                        for si, step in enumerate(G.steps[1:], 1):
                            if t00 + step >= Z.shape[1]:
                                continue
                            obs = Z[st, t00 + step, v].float().cpu().numpy() * sd[v] + mu[v]
                            fc = R[d, si, st, k, jn].float().numpy()
                            e = fc - obs
                            errs.append(e)
                            if 6 <= step <= 12:
                                errs_pm.append(e)
                    e = np.concatenate(errs) if errs else np.array([np.nan])
                    ep = np.concatenate(errs_pm) if errs_pm else np.array([np.nan])
                    with np.errstate(invalid="ignore"):
                        acc[vn] = dict(bias=float(np.nanmean(e)), mae=float(np.nanmean(np.abs(e))),
                                       bias_06_12utc=float(np.nanmean(ep)), n=int(np.isfinite(e).sum()))
                out["monthly"][f"{m} | {gname} | {sysn}"] = acc
        log(f"{m} done")
    # v2 on India 2026 with one system switched off
    c2 = torch.load(a.v2, map_location=T.DEV)
    v2 = V.make_views_v2(c2["d"], c2["heads"], c2["enc_depth"], c2["dyn_depth"], c2["elements"])
    T.set_bounds(v2, E); v2.load_state_dict(c2["sd"]); v2 = v2.to(T.DEV); el.to(T.DEV)
    H = el.cfg["H"]
    a_, b_ = T.idx_of(el.t0, "h", "2026-01-01T00"), min(T.idx_of(el.t0, "h", "2026-12-01T00"), el.Z.shape[1])
    starts = np.arange(a_ + 1, b_ - H + 1, 24)
    abl = {}
    for name, g in [("all guidance", G)] + [(f"without {s}", DropGuide(G, k)) for k, s in enumerate(SYS)]:
        F, Y = S.atlas_forecast(v2["weather"], el, starts, india, guide=g)
        abl[name] = {vn: float(np.nanmean(np.abs(F[..., v] - Y[..., v]))) for v, vn in ((0, "T"), (1, "Td"), (4, "SLP"))}
        abl[name]["T bias"] = float(np.nanmean(F[..., 0] - Y[..., 0]))
        log(name, abl[name])
    out["v2 India 2026, one system off"] = abl
    os.makedirs(a.out, exist_ok=True)
    json.dump(out, open(os.path.join(a.out, "diag_india_nwp.json"), "w"), indent=1)
    print(json.dumps(abl, indent=1))
    log("done:", a.out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ("v2", "nwp", "guide", "extend", "out"):
        ap.add_argument("--" + k, required=True)
    ap.add_argument("--india-prefix", default="IN")
    main(ap.parse_args())
