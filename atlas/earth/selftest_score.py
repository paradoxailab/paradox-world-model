"""Self-test of score_earth.py on synthetic data (never real data): trains the tiny selftest model of train_earth.py,
writes fake opponent and NWP archives in the real formats, and runs the whole scoring pass."""
import argparse, json, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import train_earth as T
import score_earth as S

a = argparse.Namespace(selftest=True, only=None, quick=True, tag="earth10m", steps=60, batch=16, lr=1e-3, heads=8,
                       enc_depth=4, dyn_depth=4, budget=400_000, eval_every=30, eval_n=64)
T.selftest(a)                                                   # sets T.EARTH / T.WX / T.OUT to a temp folder
tmp = T.EARTH; opp = os.path.join(tmp, "opp"); nwp = os.path.join(tmp, "nwp"); os.makedirs(opp); os.makedirs(nwp + "/ifs")
rng = np.random.default_rng(1)
runs = np.array([f"2025-{m:02d}-{d:02d}T00" for m in (1, 2) for d in range(1, 29)])
oc = np.load(os.path.join(tmp, "ocean.npz"))
np.savez_compressed(f"{opp}/gfswave_2025-01.npz", ids=oc["ids"], values=rng.normal(5, 2, (len(runs), 25, len(oc["ids"]), 2)),
                    runs=runs, steps=np.arange(0, 73, 3), vars=np.array(["WVHT", "DPD"]), units=np.array(["m", "s"]))
np.savez_compressed(f"{opp}/wam_2025.npz", ids=oc["ids"], values=rng.normal(5, 2, (len(oc["ids"]), 8760, 3)), runs=runs[:1],
                    steps=np.arange(8760), vars=np.array(["a", "b", "c"]), units=np.array(["u"] * 3))
aq = np.load(os.path.join(tmp, "air_0.npz"))
np.savez_compressed(f"{opp}/cams_2025.npz", ids=aq["ids"], values=rng.normal(5, 2, (len(aq["ids"]), 8760, 3)), runs=runs[:1],
                    steps=np.arange(8760), vars=np.array(["a", "b", "c"]), units=np.array(["u"] * 3))
us = np.load(os.path.join(tmp, "uscrn.npz"))
np.savez_compressed(f"{opp}/gfsrad_2025-01.npz", ids=us["ids"], values=rng.normal(5, 2, (len(runs), 24, len(us["ids"]), 1)),
                    runs=runs, steps=np.arange(3, 73, 3), vars=np.array(["SOLARAD"]), units=np.array(["W"]))
np.savez_compressed(f"{opp}/gfssoil_2025-01.npz", ids=us["ids"], values=rng.normal(5, 2, (len(runs), 10, len(us["ids"]), 2)),
                    runs=runs, steps=np.arange(24, 241, 24), vars=np.array(["a", "b"]), units=np.array(["u", "u"]))
st = json.load(open(os.path.join(tmp, "stations.json")))
np.savez_compressed(f"{nwp}/ifs/ifs_202501.npz", values=rng.normal(15, 5, (len(runs), 57, len(st), 6)).astype(np.float16),
                    runs=runs, steps=np.array(list(range(0, 145, 3)) + list(range(150, 169, 6))))
out = os.path.join(tmp, "score")
S.main(argparse.Namespace(ckpt=os.path.join(T.OUT, "earth10m_best.pt"), opp=opp, nwp=nwp, out=out, cells=2e5))
r = json.load(open(os.path.join(out, "results.json")))
print("families x opponents:", len(r["results"]), "| opponents seen:", sorted({x["opponent"] for x in r["results"]}))
print("not tested:", r["not_tested"])
print(open(os.path.join(out, "RESULTS.md")).read()[:1500])
print("SCORE SELFTEST OK")
