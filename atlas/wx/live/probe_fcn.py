"""Development probe (publishes nothing): can a free GitHub runner (4 CPU cores, 16 GB RAM) run NVIDIA FourCastNet v2
(SFNO, 73 channels, 0.25 deg) through earth2studio from a GFS start, and how long does one 6 h step take on CPU?"""
import subprocess, sys, time, resource

t = time.time()
r = subprocess.run([sys.executable, "-m", "pip", "install", "-q", "earth2studio[sfno]==1.0.0", "pytz", "makani @ git+https://github.com/NVIDIA/modulus-makani.git"], capture_output=True, text=True)
print("pip earth2studio[sfno]:", r.returncode, f"{time.time() - t:.0f}s", r.stderr[-1500:], flush=True)

import numpy as np, torch
from earth2studio.models.px import SFNO
from earth2studio.data import GFS
from earth2studio.io import ZarrBackend
import earth2studio.run as run

torch.set_num_threads(4)
t = time.time(); pkg = SFNO.load_default_package(); model = SFNO.load_model(pkg)
print("model loaded", f"{time.time() - t:.0f}s", "params", sum(p.numel() for p in model.parameters()), flush=True)
start = np.datetime64("today", "D") - np.timedelta64(2, "D")
for n in (1, 4):
    t = time.time(); io = ZarrBackend()
    io = run.deterministic([str(start)], n, model, GFS(), io)
    print(f"{n} steps (6 h each) from GFS {start}: {time.time() - t:.0f}s; peak RSS "
          f"{resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6:.1f} GB; arrays {list(io.root.array_keys())[:8]}", flush=True)
    t2m = np.asarray(io["t2m"]) if "t2m" in io.root.array_keys() else None
    if t2m is not None:
        print("   t2m shape", t2m.shape, "mean K", float(np.nanmean(t2m[:, -1])), flush=True)
