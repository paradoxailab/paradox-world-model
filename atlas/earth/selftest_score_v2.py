"""Self-test of the v2 scoring path (score_earth.py --year 2026 --extend --v1-opp) on synthetic data only: trains the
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
T.ram_gb = lambda: 999.0                                     # small machine: keep the in-memory path
out = os.path.join(tmp, "score_2026")
S.main(argparse.Namespace(ckpt=os.path.join(T.OUT, "earth10mH_best.pt"), opp=gdir, nwp=nwp, out=out, cells=2e5,
                          year="2026", test_end="2026-12-01", extend=d2, v1_opp=os.path.join(T.OUT, "earth10m_best.pt"), wx_s2=None))
r = json.load(open(os.path.join(out, "results.json")))
print("families x opponents:", len(r["results"]), "| opponents:", sorted({x["opponent"] for x in r["results"]}))
print("not tested:", r["not_tested"])
print(open(os.path.join(out, "RESULTS.md")).read()[:800])
print("SCORE V2 SELFTEST OK")
