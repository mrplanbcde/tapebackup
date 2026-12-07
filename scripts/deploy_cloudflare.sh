#!/usr/bin/env bash
# Publish the site to Cloudflare Pages (project "tapebackup", serves tapebackup.org).
# Needs CLOUDFLARE_API_TOKEN and CLOUDFLARE_ACCOUNT_ID. Run from anywhere; used by
# .github/workflows/deploy-cloudflare.yml on every push to main.
#
# Vercel served dir/index.html at /dir (cleanUrls, no trailing slash). Pages would serve it at
# /dir/ instead, so the stage renames every dir/index.html to dir.html: Pages then serves /dir
# and redirects /dir/ and /dir.html to /dir, the same URLs as before.
# Redirects and headers from vercel.json live in cloudflare/_redirects and cloudflare/_headers.
# www.tapebackup.org is a second Pages project ("tapebackup-www") that only redirects to the apex.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT
cd "$ROOT"
git ls-files -z | grep -zv -E '^(api/|scripts/|docs/|functions/|cloudflare/|\.github/|middleware\.js$|vercel\.json$|package(-lock)?\.json$|README\.md$|\.gitignore$)' \
  | rsync -a --from0 --files-from=- "$ROOT/" "$STAGE/"
cp cloudflare/_redirects cloudflare/_headers "$STAGE/"
python3 - "$STAGE" <<'PY'
import pathlib, sys
stage = pathlib.Path(sys.argv[1])
n = 0
for f in sorted(stage.rglob("index.html"), key=lambda p: -len(p.parts)):
    if f.parent == stage:
        continue
    target = f.parent.with_suffix(".html") if f.parent.suffix == "" else f.parent.parent / (f.parent.name + ".html")
    assert not target.exists(), f"both {f} and {target} exist"
    f.rename(target); n += 1
files = sum(1 for p in stage.rglob("*") if p.is_file())
print(f"renamed {n} dir/index.html -> dir.html; {files} files staged")
assert files < 20000, "over the Pages 20,000 file limit"
PY
big="$(find "$STAGE" -type f -size +24M | head -5)"
if [ -n "$big" ]; then echo "Files over the Cloudflare Pages 25 MiB limit:"; echo "$big"; exit 1; fi
# functions/ (the /api/chat port) is picked up from the current directory.
npx --yes wrangler@4.143.1 pages deploy "$STAGE" --project-name "${CF_PAGES_PROJECT:-tapebackup}" --branch "${CF_PAGES_BRANCH:-main}" --commit-dirty=true
