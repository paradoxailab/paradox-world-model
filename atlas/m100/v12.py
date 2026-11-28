"""Atlas-100M v1.2 as one resumable queue (rules: atlas/m100/PREREG.md, addendum V, fixed before training).

v1.2 = the released v1.0 weights (Hugging Face PARADOXAIlabs/atlas-100m, atlas100m_best.pt, SHA-256 checked), trained
100,000 more steps on the same three domains, with 75% of the weather batches drawn from the GHCNh history of the
frozen 8,791 stations, 1995-2021 (atlas/PREREG_WX.md data; never 2022 or later). Validation, selection and every test
are v1.0's, unchanged; scoring adds paired comparisons of v1.2 against v1.0 itself.

  python atlas/m100/v12.py --store /content/drive/MyDrive/PWM-100M-v12 --w10 /content/drive/MyDrive/PWM-10M \\
         --gh-drive /content/drive/MyDrive/PWM-WX/isd [--old-store <v1.0 store, for AQ and traffic scoring>]
Stages (--stage, comma-separated, default all): data, weights, gh, train, weather, aq, traffic.
Every job writes a done-marker in the store; run it again after a disconnect and it continues (training resumes
mid-run from its last checkpoint).
"""
import argparse, hashlib, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from m100.pipeline import Store, job, sh, DELHI, REPO, PY, W5K_OPP, V06   # v1.0's helpers, unchanged

TAG = "atlas100m_v12"
HF_REPO, HF_FILE = "PARADOXAIlabs/atlas-100m", "atlas100m_best.pt"
GH_SHA = "dd1da8fc8a755c46fb5af043af5d021639293a5809895097f984a83fb7123ab1"   # frozen station list (PREREG_WX)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def main(a):
    st = Store(a.store)
    RAW, LIVE, OUT = a.raw, a.live, os.path.join(st.p, "out")
    env = dict(PW_RAW=RAW, ATLAS_OUT=OUT)
    stages = a.stage.split(",")
    on = lambda s: "all" in stages or s in stages
    view = lambda d, tag=TAG: os.path.join(OUT, f"{tag}_{d}_view.pt")
    trained = lambda: os.path.exists(os.path.join(OUT, f"{TAG}_summary.json"))
    v10 = os.path.join(st.p, "data", HF_FILE)

    if on("data"):                                   # WEATHER-5K copy, live data, all-India PM2.5, traffic: v1.0's own step
        il = os.path.join(a.old_store or "/nonexistent", "data", "INDIA_LONG.npz")
        if os.path.exists(il) and not os.path.exists(os.path.join(st.p, "data", "INDIA_LONG.npz")):
            shutil.copy(il, os.path.join(st.p, "data"))          # v1.0's PM2.5 table, if its store is reachable
        sh([PY, "-u", os.path.join(HERE, "pipeline.py"), "--store", st.p, "--w10", a.w10, "--raw", RAW, "--live", LIVE,
            "--stage", "data"], os.path.join(st.p, "logs", "data.txt"))

    if on("weights") and not os.path.exists(v10):    # v1.0 from Hugging Face, checked against the repo's SHA256SUMS
        from huggingface_hub import hf_hub_download
        p = hf_hub_download(HF_REPO, HF_FILE, local_dir=os.path.join(st.p, "data"))
        sums = open(hf_hub_download(HF_REPO, "SHA256SUMS", local_dir=os.path.join(st.p, "data"))).read()
        want = [l.split()[0] for l in sums.splitlines() if l.strip().endswith(HF_FILE)]
        got = sha256(p)
        assert want and got == want[0], f"atlas100m_best.pt SHA-256 {got} does not match SHA256SUMS {want}"
        print(f"v1.0 weights: {HF_FILE} SHA-256 {got} (matches SHA256SUMS)", flush=True)

    if on("gh"):                                     # GHCNh 1995-2021 from Drive to the local disk (about 21 GB loaded)
        if not os.path.exists(os.path.join(a.gh, "wx_2021.npz")):
            os.makedirs(a.gh, exist_ok=True)
            files = ["stations.json", "summary.json"] + [f"wx_{y}.npz" for y in range(1995, 2022)]
            for f in files:
                shutil.copy(os.path.join(a.gh_drive, f), a.gh)
        got = json.load(open(os.path.join(a.gh, "summary.json"))).get("sha256")
        assert got == GH_SHA, f"GHCNh station list SHA-256 {got} is not the frozen one: record a deviation first"

    if on("train"):
        rec = json.load(open(os.path.join(HERE, "results", "atlas100m_summary.json")))["best_val"]   # v1.0, as recorded
        if not trained():                            # sh, not job: a paused run must not be marked done
            sh([PY, "-u", os.path.join(HERE, "train.py"), "--init", a.init, "--out", OUT, "--tag", TAG,
                          "--from-multi", v10, "--expect-val", json.dumps(rec), "--gh", a.gh, "--gh-share", "0.75",
                          "--steps", "100000", "--every", "2500", "--patience", "8", "--lr", "1e-4", "--lr-new", "1e-4",
                          "--warmup", "0.03", "--seed", "712", "--cap", str(a.cap)], os.path.join(st.p, "logs", "train.txt"), env=env)
        if not trained():
            print("TRAINING NOT FINISHED (paused or stopped): run again to resume.", flush=True); return

    if on("weather") and trained():                  # v1.0's weather jobs with the v1.2 tag, plus v1.2 against v1.0
        H2 = os.path.join(a.w10, "small"); e2 = dict(env, ATLAS_OUT=H2)
        job(st, "w_full", [PY, "-u", "run_atlas_5k.py", "--eval", view("weather"), "--H", "24", "--k", "32",
                           "--tag", f"{TAG}_eval"], cwd=DELHI, env=env)
        for yr, every, extra in (("val", "48", {}), ("test", "48", {}), ("live", "96", dict(PW_RAW=LIVE))):
            job(st, f"w_h2h_{yr}", [PY, "-u", "score_tsfm_w5k.py", "--stations-every", "8", "--year", yr, "--origin-every", every,
                                    "--atlas", f"{TAG}={view('weather')}", "--models", ""], cwd=DELHI, env=dict(e2, **extra))
        for yr in ("test", "live"):
            have = [k for k in W5K_OPP if os.path.exists(os.path.join(H2, "h2h", f"{k}_{yr}.npz"))]
            job(st, f"w_paired_{yr}", [PY, "paired_w5k.py", "--year", yr, "--ours", TAG, "--vs", ",".join(have),
                                       "--suffix", "_v12"], cwd=DELHI, env=e2)
            for ref, suf in (("atlas100m", "_v12vs100m"), ("atlas25m", "_v12vs25m")):
                if os.path.exists(os.path.join(H2, "h2h", f"{ref}_{yr}.npz")):
                    job(st, f"w_paired_{yr}{suf}", [PY, "paired_w5k.py", "--year", yr, "--ours", TAG, "--vs", ref,
                                                    "--suffix", suf], cwd=DELHI, env=e2)

    old = a.old_store
    if on("aq") and trained():
        if old and os.path.isdir(os.path.join(old, "out")):
            for f in os.listdir(os.path.join(old, "out")):           # the opponents' saved forecasts (v1.0 run)
                if f.startswith("india_opp_") and not os.path.exists(os.path.join(OUT, f)):
                    shutil.copy(os.path.join(old, "out", f), OUT)
            v1 = os.path.join(REPO, "models", "series", "40_atlas_india_v1.0.pt")
            AQO = os.path.join(st.p, "aq"); os.makedirs(AQO, exist_ok=True)
            job(st, "aq_score", [PY, "-u", os.path.join(HERE, "score_aq.py"), "--view", view("aq"), "--india-v1", v1,
                                 "--opp-dir", OUT, "--out", AQO], env=env)
        else:
            print("AQ: pass --old-store (the v1.0 store with india_opp_*.npz) to score air quality.", flush=True)

    if on("traffic") and trained():
        if old and os.path.isdir(os.path.join(old, "v06", "submissions")):
            for d in ("submissions", "results/paradoxbench", "models"):
                src = os.path.join(old, "v06", d)
                if os.path.isdir(src):
                    shutil.copytree(src, os.path.join(V06, d), dirs_exist_ok=True)
            for sub in ("pwmdyn",):
                src = os.path.join(old, sub, "submissions")
                if os.path.isdir(src):
                    shutil.copytree(src, os.path.join(V06, "submissions"), dirs_exist_ok=True)
            TO = os.path.join(st.p, "traffic"); os.makedirs(TO, exist_ok=True)
            job(st, "t_score", [PY, "-u", os.path.join(HERE, "score_traffic.py"), "--view", view("traffic"), "--name",
                                "Atlas-100M v1.2", "--summary", os.path.join(OUT, f"{TAG}_summary.json"), "--out", TO], cwd=V06)
        else:
            print("TRAFFIC: pass --old-store (the v1.0 store with v06/submissions) to score traffic.", flush=True)
    print("V1.2 PASS FINISHED", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--store", required=True)
    ap.add_argument("--w10", required=True, help="PWM-10M folder: WEATHER-5K copy, live data, saved opponents")
    ap.add_argument("--gh-drive", dest="gh_drive", default="/content/drive/MyDrive/PWM-WX/isd")
    ap.add_argument("--gh", default="/content/wx_out", help="local copy of the GHCNh 1995-2021 files")
    ap.add_argument("--old-store", dest="old_store", default="", help="the v1.0 store (AQ and traffic opponents)")
    ap.add_argument("--init", default=os.path.join(REPO, "models", "series", "59_atlas-5k-25m_weather5k_adopted.pt"))
    ap.add_argument("--raw", default="/content/raw")
    ap.add_argument("--live", default="/content/live")
    ap.add_argument("--stage", default="all")
    ap.add_argument("--cap", type=float, default=600)
    main(ap.parse_args())
