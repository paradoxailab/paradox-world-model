"""Why did Atlas-Earth-10M-H (v2) get worse than v1 on India weather? A post-hoc diagnostic (8 Dec 2026).

This is exploration AFTER the single 2026 scoring run. It changes no scored result and no verdict: it only re-runs the
frozen v1 and v2 checkpoints on the India stations (and a fixed random sample of 400 other stations for contrast) and
breaks the day-1 error down, to find the cause. Anything learned here can only be tested on new data (a later
pre-registered run), never on 2026.

Questions:
  Q1  Is the regression already in the validation period (Sep-Dec 2025), or only in 2026?
  Q2  Does the guidance cause it? v2 with guidance vs v2 with guidance switched off (flags 0, as in dropout).
  Q3  When: by month, by hour of day (UTC), by forecast lead.
  Q4  Where: per station; does it depend on how many observations the 48-h input window has?
  Q5  Inputs: guidance coverage and raw NWP error at Indian vs other stations; observation density in v1's training
      years, v2's training window (2024-02..2025-08) and 2026; India's share of v2's training samples.

  python3 atlas/earth/diag_india_v2.py --v1 $R/earth10m_best.pt --v2 $R/earth10mH_best.pt \\
          --nwp /content/drive/MyDrive/PWM-WX/nwp --guide /content/earth-guide --extend /content/earth-data-v2 \\
          --out $R/diag_india
"""
import argparse, json, os, sys, time

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import train_earth as T                                      # noqa: E402

VARS = ["T", "Td", "WD", "WS", "SLP"]
log = T.log


class ZeroGuide:
    """Guidance switched off: every channel and flag 0 (what training showed the model under guidance dropout)."""
    def __init__(self, g):
        self.g = g

    def day_index(self, date):
        return self.g.day_index(date)

    def get(self, sites, days):
        out = self.g.get(sites, days)
        return torch.zeros_like(out)


def mae(F, Y, v):
    e = np.abs(F[..., v] - Y[..., v])
    if v == 2:
        e = np.minimum(e, 360 - e)
    return e


def nanmean(x, axis=None):
    with np.errstate(invalid="ignore"):
        return np.nanmean(x, axis=axis)


def main(a):
    import score_earth as S
    import train_earth_v2 as V
    T.SPLIT = {"h": ("2024-01-01", "2026-01-01", "2026-12-01"), "D": ("2024-01-01", "2026-01-01", "2026-12-01"),
               "M": ("2015-01", "2018-01", "2026-01")}
    E = T.load_elements(only="weather")
    S.extend(E, a.extend)
    el = E["weather"]
    c2 = torch.load(a.v2, map_location=T.DEV); c1 = torch.load(a.v1, map_location=T.DEV)
    v2 = V.make_views_v2(c2["d"], c2["heads"], c2["enc_depth"], c2["dyn_depth"], c2["elements"])
    v1 = T.make_views(c1["d"], c1["heads"], c1["enc_depth"], c1["dyn_depth"], c1["elements"])
    for vv, cc in ((v2, c2), (v1, c1)):
        T.set_bounds(vv, E); vv.load_state_dict(cc["sd"])
    v2, v1 = v2.to(T.DEV), v1.to(T.DEV)
    el.to(T.DEV)
    G = V.Guide(el, "weather", a.nwp, a.guide)
    ids = [str(i) for i in el.ids]
    india = np.array([i.startswith(a.india_prefix) for i in ids])
    rng = np.random.default_rng(801)
    row = np.sort(rng.choice(np.where(~india)[0], min(400, int((~india).sum())), replace=False))
    groups = {"India": np.where(india)[0], "rest of world (400 random)": row}
    log(f"India stations {india.sum()}, contrast sample {len(row)}")
    H = el.cfg["H"]; L = el.cfg["L"]
    out = {"n_india": int(india.sum())}

    def starts_for(d0, d1):
        a_, b_ = T.idx_of(el.t0, "h", d0), min(T.idx_of(el.t0, "h", d1), el.Z.shape[1])
        day0 = a_ + (24 - (a_ % 24)) % 24
        return np.arange(day0 + 1, b_ - H + 1, 24)

    periods = {"validation 2025-09..12": starts_for("2025-09-01T00", "2026-01-01T00"),
               "test 2026-01..11": starts_for("2026-01-01T00", "2026-12-01T00")}
    store = {}
    for pname, st in periods.items():
        for gname, sites in groups.items():
            F2, Y = S.atlas_forecast(v2["weather"], el, st, sites, guide=G)
            F0, _ = S.atlas_forecast(v2["weather"], el, st, sites, guide=ZeroGuide(G))
            F1, _ = S.atlas_forecast(v1["weather"], el, st, sites)
            store[(pname, gname)] = (F1, F2, F0, Y, st, sites)
            log(f"{pname} / {gname}: done")

    # Q1-Q2: day-1 MAE per variable, same pairs for all three
    tab = {}
    for (pname, gname), (F1, F2, F0, Y, st, sites) in store.items():
        for v, vn in enumerate(VARS):
            ok = np.isfinite(Y[..., v])
            tab[f"{pname} | {gname} | {vn}"] = {k: float(nanmean(np.where(ok, mae(F, Y, v), np.nan)))
                                               for k, F in (("v1", F1), ("v2", F2), ("v2 no guidance", F0))}
    out["day1_mae"] = tab

    # Q3: India 2026 T and Td by month, by UTC hour, by lead
    F1, F2, F0, Y, st, sites = store[("test 2026-01..11", "India")]
    t_first = np.datetime64(el.t0, "h") + (st - 1)                          # last input hour (00 UTC)
    month = np.array([int(str(t)[5:7]) for t in t_first])
    for v, vn in ((0, "T"), (1, "Td")):
        e1, e2, e0 = (mae(F, Y, v) for F in (F1, F2, F0))                   # [N, S, H]
        out[f"India 2026 {vn} by month"] = {int(m): [float(nanmean(e[:, month == m])) for e in (e1, e2, e0)]
                                           for m in sorted(set(month))}
        out[f"India 2026 {vn} by UTC hour (= lead mod 24)"] = {int((h + 1) % 24): [float(nanmean(e[:, :, h])) for e in (e1, e2, e0)]
                                                             for h in range(H)}
        # bias by UTC hour (forecast - truth)
        out[f"India 2026 {vn} bias by UTC hour"] = {int((h + 1) % 24): [float(nanmean((F[..., h, v] - Y[..., h, v]))) for F in (F1, F2, F0)]
                                                    for h in range(H)}
        # Q4: per station
        ps = np.array([[nanmean(e[i]) for e in (e1, e2)] for i in range(len(sites))])
        d = ps[:, 1] - ps[:, 0]
        ok = np.isfinite(d)
        out[f"India 2026 {vn} per station"] = {
            "stations scored": int(ok.sum()), "v2 worse": int((d[ok] > 0).sum()), "v2 better": int((d[ok] < 0).sum()),
            "median change": float(np.median(d[ok])) if ok.any() else None,
            "worst 15": sorted([(ids[sites[i]], round(float(ps[i, 0]), 3), round(float(ps[i, 1]), 3)) for i in np.where(ok)[0]],
                               key=lambda r: r[1] - r[2])[:15]}
        # input density: finite T values in the 48-h input window
        Z = el.Z; si_t = torch.as_tensor(sites, device=Z.device)[:, None]
        dens = np.zeros((len(sites), len(st)))
        for j, s in enumerate(st):
            w = Z[si_t, torch.arange(int(s) - L, int(s), device=Z.device)[None], v].float()
            dens[:, j] = torch.isfinite(w).sum(1).cpu().numpy()
        bins = [(0, 0), (1, 8), (9, 16), (17, 32), (33, 48)]
        out[f"India 2026 {vn} by obs in 48-h input"] = {
            f"{lo}-{hi}": [float(nanmean(np.where(((dens >= lo) & (dens <= hi))[..., None], e, np.nan))) for e in (e1, e2, e0)]
            + [int(((dens >= lo) & (dens <= hi)).sum())] for lo, hi in bins}

    # Q5: guidance coverage and raw NWP T error (lead 1-24 at 3-h steps) at India vs others
    days26 = np.array([G.day_index(str(t)[:10]) for t in t_first])
    R = G.R.float().numpy()                                                  # [D, 9, N, 3, 5]
    for gname, sites_ in groups.items():
        cov = {sysn: float(np.isfinite(R[days26][:, 0, sites_, k, 0]).mean()) for k, sysn in enumerate(("ifs", "gfs", "aifs"))}
        out[f"guidance coverage 2026 | {gname}"] = cov
        trd = np.arange(0, G.day_index("2025-09-01"))
        out[f"guidance coverage train window | {gname}"] = {sysn: float(np.isfinite(R[trd][:, 0, sites_, k, 0]).mean())
                                                             for k, sysn in enumerate(("ifs", "gfs", "aifs"))}
    # raw NWP T MAE at 3-hourly steps vs observed T (2026, India vs contrast)
    mu, sd = float(el.mu.reshape(-1)[0]), float(el.sd.reshape(-1)[0])
    for gname, sites_ in groups.items():
        res = {}
        for k, sysn in enumerate(("ifs", "gfs", "aifs")):
            errs = []
            for j, s in enumerate(st):
                for si, step in enumerate(G.steps[1:], 1):
                    obs = el.Z[torch.as_tensor(sites_, device=el.Z.device), s - 1 + step, 0].float().cpu().numpy() * sd + mu
                    fc = R[days26[j], si, sites_, k, 0]
                    errs.append(np.abs(fc - obs))
            res[sysn] = float(nanmean(np.concatenate(errs)))
        out[f"raw NWP T MAE 2026 (3-h steps 3..24) | {gname}"] = res

    # observation density (fraction of hours with T) by period, India vs contrast
    def frac(sites_, d0, d1):
        a_, b_ = T.idx_of(el.t0, "h", d0), min(T.idx_of(el.t0, "h", d1), el.Z.shape[1])
        x = el.Z[torch.as_tensor(sites_, device=el.Z.device), a_:b_, 0]
        return float(torch.isfinite(x.float()).float().mean().cpu())
    for gname, sites_ in groups.items():
        out[f"obs density (T hours present) | {gname}"] = {
            "v1 train 2014-2023": frac(sites_, "2014-01-01T00", "2024-01-01T00"),
            "v2 train window 2024-02..2025-08": frac(sites_, "2024-02-01T00", "2025-09-01T00"),
            "validation 2025-09..12": frac(sites_, "2025-09-01T00", "2026-01-01T00"),
            "test 2026": frac(sites_, "2026-01-01T00", "2026-12-01T00")}
    # India's share of eligible v2 training (site, day) pairs (>= 25% of 24 targets present)
    a_, b_ = T.idx_of(el.t0, "h", "2024-02-01T00"), min(T.idx_of(el.t0, "h", "2025-09-01T00"), el.Z.shape[1] - 1)
    x = el.Z[:, a_ + 1:b_ + 1, 0]
    nd = (b_ - a_) // 24
    pres = torch.isfinite(x[:, :nd * 24].float()).reshape(x.shape[0], nd, 24).float().mean(-1) >= 0.25
    elig = pres.sum(1).cpu().numpy()
    out["v2 training: eligible (site, day) pairs"] = {"India": int(elig[india].sum()), "all": int(elig.sum()),
                                                       "India share": float(elig[india].sum() / max(1, elig.sum())),
                                                       "India share of stations": float(india.mean())}
    os.makedirs(a.out, exist_ok=True)
    json.dump(out, open(os.path.join(a.out, "diag_india.json"), "w"), indent=1)
    np.savez_compressed(os.path.join(a.out, "india_2026_day1.npz"), F1=F1, F2=F2, F0=F0, Y=Y,
                        ids=np.array([ids[i] for i in sites]), starts=np.array([str(t) for t in t_first]))
    print(json.dumps(out, indent=1)[:30000])
    log("done:", a.out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--v1", required=True); ap.add_argument("--v2", required=True)
    ap.add_argument("--nwp", required=True); ap.add_argument("--guide", required=True)
    ap.add_argument("--extend", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--india-prefix", default="IN")
    main(ap.parse_args())
