"""Self-test of diag_india_v2.py (adapted from selftest_score_v2.py) (score_earth.py --year 2026 --extend --v1-opp) on synthetic data only: trains the
tiny v1 and v2 models of train_earth_v2.py --selftest, writes synthetic 2026 observations, guidance and opponent files
in the real formats, and runs the whole scoring pass."""
import argparse, json, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import train_earth as T
import train_earth_v2 as V
import score_earth as S

a = argparse.Namespace(selftest=True, quick=True, lr=3e-4, warmup=10, batch=16, eval_every=20, eval_n=64, steps=40, tag="earth10mH")
V.selftest(a)                                               # sets T.EARTH / T.OUT; guidance in <tmp>/guide, NWP in <tmp>/nwp
tmp = T.EARTH; d2 = os.path.join(tmp, "v2"); gdir = os.path.join(tmp, "guide"); nwp = os.path.join(tmp, "nwp")
os.makedirs(d2)
rng = np.random.default_rng(5)
NH = int((np.datetime64("2026-03-01T00") - np.datetime64("2026-01-01T00")) / np.timedelta64(1, "h"))
for nm in ("ocean", "sealevel", "uscrn", "air_0", "rivers"):
    z = np.load(os.path.join(tmp, f"{nm}.npz"))
    T_ = NH // 24 if nm == "rivers" else NH
    x = np.nanmean(z["x"][:, -T_:], 1, keepdims=True) + 0.5 * rng.standard_normal((len(z["ids"]), T_, z["x"].shape[2]))
    np.savez_compressed(os.path.join(d2, f"{nm}.npz"), **{k: z[k] for k in ("ids", "lat", "lon", "elev", "names", "vars", "units")},
                        t0="2026-01-01T00" if nm != "rivers" else "2026-01-01", step=str(z["step"]), x=x.astype(np.float32))
st = json.load(open(os.path.join(tmp, "stations.json")))
np.savez_compressed(os.path.join(d2, "wx_2026.npz"), values=rng.normal(15, 5, (len(st), NH, 6)).astype(np.float16),
                    ids=np.array([s["id"] for s in st]), start="2026-01-01T00")
for m in ("2026-01", "2026-02"):
    days = np.arange(np.datetime64(m + "-01"), (np.datetime64(m, "M") + np.timedelta64(1, "M")).astype("datetime64[D]"))
    runs = np.array([f"{d}T00" for d in days])
    for sysn in ("ifs", "gfs", "aifs"):
        steps = np.arange(0, 25, 3) if sysn != "aifs" else np.arange(0, 25, 6)
        np.savez_compressed(os.path.join(nwp, sysn, f"{sysn}_{m.replace('-', '')}.npz"), runs=runs, steps=steps,
                            values=rng.normal(15, 5, (len(runs), len(steps), len(st), 6)).astype(np.float16))
    for kind, f, steps, nv in (("gfswave", "ocean.npz", np.arange(0, 73, 3), 2), ("gfsrad", "uscrn.npz", np.arange(3, 73, 3), 1),
                               ("gfssoil", "uscrn.npz", np.arange(24, 241, 24), 2)):
        ids = np.load(os.path.join(tmp, f))["ids"]
        np.savez_compressed(os.path.join(gdir, f"{kind}_{m}.npz"), ids=ids, runs=runs, steps=steps,
                            values=rng.normal(2, 1, (len(runs), len(steps), len(ids), nv)).astype(np.float32))
oc = np.load(os.path.join(tmp, "ocean.npz")); aq = np.load(os.path.join(tmp, "air_0.npz"))
np.savez_compressed(os.path.join(gdir, "wam_2026.npz"), ids=oc["ids"], values=rng.normal(2, 1, (len(oc["ids"]), 8016, 3)),
                    runs=np.array(["2026-01-01T00"]), steps=np.arange(8016))
np.savez_compressed(os.path.join(gdir, "cams_2026.npz"), ids=aq["ids"], values=rng.normal(5, 2, (len(aq["ids"]), 8016, 3)),
                    runs=np.array(["2026-01-01T00"]), steps=np.arange(8016))
T.ram_gb = lambda: 999.0
import diag_india_v2 as D
st = json.load(open(os.path.join(tmp, "stations.json")))
D.main(argparse.Namespace(v1=os.path.join(T.OUT, "earth10m_best.pt"), v2=os.path.join(T.OUT, "earth10mH_best.pt"), nwp=nwp,
                          guide=gdir, extend=d2, out=os.path.join(tmp, "diag"), india_prefix=st[0]["id"][:4]))
import diag_india_nwp as N
N.main(argparse.Namespace(v2=os.path.join(T.OUT, "earth10mH_best.pt"), nwp=nwp, guide=gdir, extend=d2,
                          out=os.path.join(tmp, "diag"), india_prefix=st[0]["id"][:4]))
print("DIAG SELFTEST OK")
