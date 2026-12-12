"""Add or refresh the ParadoxAI Lab links block on the Hugging Face organization page (Space PARADOXAIlabs/README).

Keeps everything already on the page; only the text between the two markers is written (appended once if absent).
Token from the HF_TOKEN environment variable, never printed.  python tools/hf_org_links.py [--dry-run]
"""
import argparse, os, sys, tempfile

ORG, SPACE = "PARADOXAIlabs", "PARADOXAIlabs/README"
A, B = "<!-- paradoxailab-links:start -->", "<!-- paradoxailab-links:end -->"
LINKS = f"""{A}
### Atlas-Earth (December 2026)

**New, 12 Dec 2026: [Atlas-Earth-10M-A (v3)](https://huggingface.co/PARADOXAIlabs/atlas-earth-10m-a)**, trained and
published *before* its test (weights frozen, SHA-256 public). It corrects each forecast by its own recent bias at each
station. On Sep–Nov 2026 validation at 112 Indian stations its day-1 temperature error is 0.869 °C (v2 1.166, a
control trained the old way 0.888). The pre-registered test (Dec 2026 – Feb 2027) is scored once in March.

[**Atlas-Earth-10M-H**](https://huggingface.co/PARADOXAIlabs/atlas-earth-10m-h): one 9.94M model of the Earth elements
(weather, air quality, ocean, sea level, sunlight and soil, rivers) reading issued NWP forecasts. 2026 test:
**160 WIN, 16 TIE, 24 LOSS**. Its predecessor [Atlas-Earth-10M](https://huggingface.co/PARADOXAIlabs/atlas-earth-10m)
reads no forecast. Control: [weather-only](https://huggingface.co/PARADOXAIlabs/atlas-earth-10m-weather-only).
Data: [atlas-earth-data](https://huggingface.co/datasets/PARADOXAIlabs/atlas-earth-data) (the exact training and
scoring files). Every model, losses included:
[MODELS_ALL.md](https://github.com/paradoxailab/paradox-world-model/blob/main/MODELS_ALL.md).

{open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "follow_table.md")).read()}{B}"""


def main(a):
    from huggingface_hub import HfApi, hf_hub_download
    api = HfApi(token=os.environ.get("HF_TOKEN"))
    try:
        cur = open(hf_hub_download(SPACE, "README.md", repo_type="space", token=os.environ.get("HF_TOKEN"))).read()
    except Exception as e:                                   # no org card yet
        print("no existing org card:", type(e).__name__)
        cur = "---\ntitle: README\nemoji: 🌍\ncolorFrom: gray\ncolorTo: blue\nsdk: static\npinned: false\n---\n\n"
    import re
    orig = cur
    extra = (" · 💼 [LinkedIn — Anupam Singh](https://www.linkedin.com/in/anupam16singh/)"
             " · 📰 [Substack](https://paradoxailab.substack.com) · ▶️ [YouTube](https://www.youtube.com/@paradoxailab)"
             " · 𝕏 [X](https://x.com/paradoxailab) · 🏢 [LinkedIn — ParadoxAI Lab](https://www.linkedin.com/company/paradoxai-lab/)"
             " · 📷 [Instagram](https://www.instagram.com/paradoxailab/)")
    if "x.com/paradoxailab" in cur and "paradoxailab.substack.com" in cur.split(A)[0]:
        extra = ""
    elif re.search(r"\[LinkedIn[^\]]*Anupam Singh\]", cur):                      # first pass done: add the rest
        extra = extra.split(" · ▶️ [YouTube](https://www.youtube.com/@paradoxailab)")[1]
        m = re.search(r"\[YouTube\]\(https://www.youtube.com/@paradoxailab\)", cur)
        cur = cur[:m.end()] + extra + cur[m.end():] if m else cur
        extra = ""
    if extra and not re.search(r"\[LinkedIn[^\]]*Anupam Singh\]", cur):
        m = re.search(r"\[LinkedIn[^\]]*Aditya Kumar\]\([^)]+\)", cur)
        if m:
            cur_links = cur[:m.end()] + extra + cur[m.end():]
        else:
            cur_links = cur
            print("Links line with the Aditya Kumar LinkedIn link not found; links block only")
    else:
        cur_links = cur
    base = cur_links
    new = base[:base.index(A)] + LINKS + base[base.index(B) + len(B):] if A in base and B in base else base.rstrip("\n") + "\n\n" + LINKS + "\n"
    # model count in the org card text: always the live total from MODELS_ALL.md
    allmd = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "MODELS_ALL.md")).read()
    m = re.search(r"\*\*(\d+) models\*\* in (\d+) families", allmd)
    if m:
        new = re.sub(r"\b\d+ models with version", f"{m.group(1)} models in {m.group(2)} families with version", new)
        new = re.sub(r"\b\d+ models in \d+ families in \d+ families", f"{m.group(1)} models in {m.group(2)} families", new)
    print(new[-2500:])
    if a.dry_run or new == orig:
        print("no change" if new == orig else "DRY RUN"); return
    if not os.environ.get("HF_TOKEN"):
        sys.exit("HF_TOKEN is not set")
    api.create_repo(SPACE, repo_type="space", space_sdk="static", exist_ok=True)
    p = os.path.join(tempfile.mkdtemp(), "README.md"); open(p, "w").write(new)
    api.upload_file(path_or_fileobj=p, path_in_repo="README.md", repo_id=SPACE, repo_type="space",
                    commit_message=os.environ.get("HF_MSG", "Org card: links and Atlas-Earth section"))
    print(f"UPDATED https://huggingface.co/{ORG}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--dry-run", action="store_true"); main(ap.parse_args())
