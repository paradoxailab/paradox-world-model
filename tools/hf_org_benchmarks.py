"""Put the all-benchmarks table (from BENCHMARKS.md) on the Hugging Face organization page (Space PARADOXAIlabs/README).

Only the text between the two benchmark markers is written (inserted before the links block, or appended, if absent);
everything else on the page is kept. Relative links become GitHub links. Token from HF_TOKEN, never printed.
  python3 tools/hf_org_benchmarks.py [--dry-run]
"""
import argparse, os, re, sys, tempfile

SPACE = "PARADOXAIlabs/README"
A, B = "<!-- paradoxailab-benchmarks:start -->", "<!-- paradoxailab-benchmarks:end -->"
LINKS_A = "<!-- paradoxailab-links:start -->"
GH = "https://github.com/paradoxailab/paradox-world-model/blob/main/"


def block():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    md = open(os.path.join(here, "BENCHMARKS.md")).read()
    table = md[md.index("| Benchmark |"):md.index("## GIFT-Eval")].strip()
    table = re.sub(r"\]\((?!https?://|#)([^)]+)\)", lambda m: f"]({GH}{m.group(1)})", table)
    table = table.replace("](#gift-eval)", f"]({GH}BENCHMARKS.md#gift-eval)")
    return f"""{A}
### All benchmarks: wins and losses side by side

{table}

Pre-registered tests were fixed before they ran; live boards score every forecast from its first issue. No result is a
claim of "best". Full page: [BENCHMARKS.md]({GH}BENCHMARKS.md).
{B}"""


def main(a):
    from huggingface_hub import HfApi, hf_hub_download
    tok = os.environ.get("HF_TOKEN")
    cur = open(hf_hub_download(SPACE, "README.md", repo_type="space", token=tok)).read()
    blk = block()
    if A in cur and B in cur:
        new = cur[:cur.index(A)] + blk + cur[cur.index(B) + len(B):]
    elif LINKS_A in cur:
        i = cur.index(LINKS_A); new = cur[:i] + blk + "\n\n" + cur[i:]
    else:
        new = cur.rstrip("\n") + "\n\n" + blk + "\n"
    print(blk[:600]); print("...", len(new), "chars")
    if a.dry_run or new == cur:
        print("no change" if new == cur else "DRY RUN"); return
    if not tok:
        sys.exit("HF_TOKEN is not set")
    p = os.path.join(tempfile.mkdtemp(), "README.md"); open(p, "w").write(new)
    HfApi(token=tok).upload_file(path_or_fileobj=p, path_in_repo="README.md", repo_id=SPACE, repo_type="space",
                                 commit_message="Org card: all benchmarks, wins and losses")
    print("UPDATED https://huggingface.co/PARADOXAIlabs")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--dry-run", action="store_true"); main(ap.parse_args())
