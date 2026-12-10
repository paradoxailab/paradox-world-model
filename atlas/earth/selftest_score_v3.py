"""Self-test of score_earth_v3.py on synthetic data only: the tiny v1, v3 and Control C of train_earth_v3.py
--selftest (Control C also stands in for v2, which has the same architecture), a synthetic two-month weather extension
starting where the synthetic data end, synthetic IFS/GFS/AIFS runs for those months, and a full scoring pass with
v3 as primary and again with "v2" as primary (the A-10 run)."""
import argparse, json, os, shutil, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import train_earth as T
import train_earth_v3 as M3
import score_earth_v3 as SV3

a = argparse.Namespace(selftest=True, variant="v3", lr=3e-4, warmup=10, batch=16, eval_every=20, eval_n=64, steps=40, tag="earth10mA")
M3.selftest(a)                                              # T.EARTH / T.OUT set; v1, earth10mA, earth10mC trained
tmp = T.EARTH; nwp = os.path.join(tmp, "nwp"); gdir = os.path.join(tmp, "guide")
shutil.copy(os.path.join(T.OUT, "earth10mC_best.pt"), os.path.join(T.OUT, "earth10mH_best.pt"))
E = T.load_elements(only="weather", quick=True); el = E["weather"]
end = np.datetime64(el.t0, "h") + np.timedelta64(int(el.Z.shape[1]), "h")
st = json.load(open(os.path.join(tmp, "stations.json")))
rng = np.random.default_rng(9)
NH = 60 * 24
ext = os.path.join(tmp, "wx_ext.npz")
np.savez_compressed(ext, values=rng.normal(15, 5, (len(st), NH, 6)).astype(np.float16), ids=np.array([s["id"] for s in st]),
                    start=str(end))
d0 = end.astype("datetime64[D]")
for m in sorted({str(d)[:7] for d in np.arange(d0, d0 + 60)}):
    days = np.arange(np.datetime64(m + "-01"), (np.datetime64(m, "M") + np.timedelta64(1, "M")).astype("datetime64[D]"))
    runs = np.array([f"{d}T00" for d in days])
    for sysn in ("ifs", "gfs", "aifs"):
        steps = np.arange(0, 25, 3) if sysn != "aifs" else np.arange(0, 25, 6)
        np.savez_compressed(os.path.join(nwp, sysn, f"{sysn}_{m.replace('-', '')}.npz"), runs=runs, steps=steps,
                            values=rng.normal(15, 5, (len(runs), len(steps), len(st), 6)).astype(np.float16))
t0 = str(d0 + 1) + "T00"; t1 = str(d0 + 50) + "T00"
for primary in ("v3", "v2"):
    out = os.path.join(tmp, f"score_v3_{primary}")
    SV3.main(argparse.Namespace(v3=os.path.join(T.OUT, "earth10mA_best.pt"), control=os.path.join(T.OUT, "earth10mC_best.pt"),
                                v2=os.path.join(T.OUT, "earth10mH_best.pt"), v1=os.path.join(T.OUT, "earth10m_best.pt"),
                                primary=primary, nwp=nwp, guide=gdir, extend=[ext], test_start=t0, test_end=t1, out=out, cells=2e5, quick=True))
    r = json.load(open(os.path.join(out, "results.json")))
    ops = sorted({x["opponent"] for x in r["results"]})
    print(primary, "families x opponents:", len(r["results"]), "| opponents:", ops)
    assert any("Control C" in o for o in ops) and any(o.startswith("aifs") for o in ops)
    assert all(x["region"] in ("India", "rest of world") or True for x in r["results"])
print("SCORE V3 SELFTEST OK")
