"""Release prepared site updates to main one at a time.

Usage (run inside a checkout of main, full history):
    python3 <queue>/publish_queue.py status
    python3 <queue>/publish_queue.py release [--id NN] [--force] [--dry-run]
    python3 <queue>/publish_queue.py check-all      # apply and build every waiting item, publish nothing
    python3 <queue>/publish_queue.py live --id NN   # check the live pages, then tell IndexNow

queue.json lists the items in order. An item is released when main has a commit with its
"Queue-Id:" line, so nothing else has to be stored. "paused": true stops the scheduled releases.
"""
import argparse, datetime, glob, html, json, os, re, subprocess, sys, time, urllib.error, urllib.request

QUEUE = os.path.dirname(os.path.abspath(__file__))
SITE = "https://tapebackup.org"
LANGS = ["de", "fr", "it", "es", "nl", "pl", "ja", "zh"]
INDEXNOW_KEY = "a0ed351786eb61e63fa37794b1135e32"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36"


class Stop(Exception):
    pass


def sh(*cmd, check=True):
    p = subprocess.run(cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if check and p.returncode:
        raise Stop(f"`{' '.join(cmd[:4])}` failed:\n{p.stdout[-3000:]}")
    return p.stdout.strip()


def config():
    with open(os.path.join(QUEUE, "queue.json"), encoding="utf-8") as f:
        return json.load(f)


def released(ref="HEAD"):
    """{id: release date} read from the Queue-Id lines on main."""
    out = {}
    for line in sh("git", "log", ref, "--format=%cs|%(trailers:key=Queue-Id,valueonly,separator=%x2C)").splitlines():
        day, _, ids = line.partition("|")
        for i in filter(None, (x.strip() for x in ids.split(","))):
            out.setdefault(i, day)
    return out


def summary(text):
    print(text, flush=True)
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a", encoding="utf-8") as f:
            f.write(text + "\n\n")


def output(key, value):
    path = os.environ.get("GITHUB_OUTPUT")
    if path:
        with open(path, "a", encoding="utf-8") as f:
            f.write(f"{key}={value}\n")


def plain(s):
    s = re.sub(r"<(script|style)\b.*?</\1>", " ", s, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()


def has(source, text):
    want = re.sub(r"\s+", " ", text).strip()
    squeeze = lambda x: re.sub(r"\s+", "", x)
    spaced = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", source)))
    return want in plain(source) or want in spaced or squeeze(want) in squeeze(plain(source)) or want in source


def local_file(url):
    path = url.replace(SITE, "").split("#")[0].strip("/")
    if path in ("_redirects", "cloudflare/_redirects"):
        return "cloudflare/_redirects"
    return path if re.search(r"\.\w{2,5}$", path) else os.path.join(path, "index.html")


def untranslated():
    """{language: {sentence: details}} for everything the last build could not translate."""
    out = {}
    for lang in LANGS:
        with open(f"data/i18n/segments/{lang}.json", encoding="utf-8") as f:
            out[lang] = {r["key"]: r for r in json.load(f)}
    return out


def pages():
    return len([f for f in sh("git", "ls-files", "-co", "--exclude-standard", "*index.html").splitlines() if os.path.exists(f)])


def faults():
    """Dead internal links, broken structured data and English titles used twice, over the whole site."""
    files = [f for f in sh("git", "ls-files", "-co", "--exclude-standard", "*index.html").splitlines() if os.path.exists(f)]
    known = {"/" + os.path.dirname(f) for f in files}
    with open("cloudflare/_redirects", encoding="utf-8") as r:
        known |= {l.split()[0].rstrip("/") or "/" for l in r if l.strip() and not l.startswith("#")}
    out, titles = set(), {}
    for f in files:
        with open(f, encoding="utf-8") as page:
            s = page.read()
        for h in set(re.findall(r'href="(/[^"#?]*)', s)):
            p = h.rstrip("/") or "/"
            if p not in known and not os.path.exists(p.lstrip("/")):
                out.add(f"dead link on {f}: {h}")
        for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
            try:
                json.loads(block)
            except ValueError as e:
                out.add(f"broken structured data on {f}: {e}")
        t = re.search(r"<title>(.*?)</title>", s, re.S)
        if t and f.split("/")[0] not in LANGS:
            if t.group(1) in titles:
                out.add(f"same title on {f} and {titles[t.group(1)]}")
            titles[t.group(1)] = f
    return out


def body_only(source):
    """The page without its shared header and footer."""
    source = re.sub(r'<header class="(?:site-header|topbar)".*?</header>|<footer\b.*?</footer>', "", source, flags=re.S)
    return re.sub(r"\s+", " ", source)


def shell_only(files):
    """Changed pages where only the shared header or footer is different. They get their own commit, so their date stays as it was."""
    out = []
    for f in files:
        old = subprocess.run(["git", "show", f"HEAD~1:{f}"], text=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        if old.returncode == 0 and os.path.exists(f) and body_only(old.stdout) == body_only(open(f, encoding="utf-8").read()):
            out.append(f)
    return out


def fix_sitemap():
    """Dates in the sitemap come from the last commit of each page, so write it again after the commit."""
    sh(sys.executable, "-c", "import sys; sys.path.insert(0, 'scripts'); import build_site as b; b.build_sitemap(b.build_prices.CURRENT_ISO)")


def apply(item, untranslated_ok=False):
    """Apply one item on the current commit, rebuild the whole site, check it, and commit it.
    With untranslated_ok, new sentences without a translation are listed instead of stopping the item."""
    before_seg, before_pages, before_faults = untranslated(), pages(), faults()
    patch = os.path.join(QUEUE, item["patch"])
    p = subprocess.run(["git", "am", "--3way", "--keep-cr", patch], text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if p.returncode:
        files = sh("git", "diff", "--name-only", "--diff-filter=U", check=False)
        sh("git", "am", "--abort", check=False)
        raise Stop(f"the prepared change no longer fits the current site. Files in conflict:\n{files or p.stdout[-1500:]}")
    log = sh(sys.executable, "scripts/build_site.py")
    problems = []
    after_seg = untranslated()
    new = {l: [r for k, r in after_seg[l].items() if k not in before_seg[l]] for l in LANGS}
    new = {l: rows for l, rows in new.items() if rows}
    for l, rows in new.items():
        for r in rows:
            print("UNTRANSLATED", item["id"], l, json.dumps(r, ensure_ascii=False))
    if new and not untranslated_ok:
        problems.append(f"sentences without a translation: { {l: len(rows) for l, rows in new.items()} }")
    if pages() < before_pages:
        problems.append(f"page count fell from {before_pages} to {pages()}")
    problems += sorted(faults() - before_faults)[:20]
    for pr in item["proof"]:
        f = local_file(pr["url"])
        if not os.path.exists(f):
            problems.append(f"missing file: {f}")
        elif not has(open(f, encoding="utf-8").read(), pr["text"]):
            problems.append(f"text not on {f}: {pr['text'][:90]}")
    for url in item["urls"]:
        f = local_file(url)
        if f.endswith(".html") and os.path.exists(f):
            t = re.search(r"<title>(.*?)</title>", open(f, encoding="utf-8").read(), re.S)
            if t and len(html.unescape(t.group(1))) > 65:
                problems.append(f"title too long on {f}")
    if problems:
        raise Stop("the rebuilt site failed its checks:\n- " + "\n- ".join(problems) + f"\n\nBuild log:\n{log[-1200:]}")
    message = re.sub(r"^\[queue \d+\]\s*", "", sh("git", "log", "-1", "--format=%B"))
    message = message.rstrip() + ("\n" if re.search(r"\n[\w-]+: .+$", message.rstrip()) else "\n\n") + f"Queue-Id: {item['id']}\n"
    sh("git", "add", "-A")
    changed = [f for f in sh("git", "diff", "--cached", "--name-only", "HEAD~1").splitlines() if f.endswith("index.html")]
    shell = shell_only(changed)
    if shell:
        for i in range(0, len(shell), 200):
            sh("git", "reset", "-q", "HEAD~1", "--", *shell[i:i + 200])
    sh("git", "commit", "-q", "--amend", "-m", message)
    if shell:
        sh("git", "add", "-A")
        sh("git", "commit", "-q", "-m", "[sitewide] Header and footer text")
    fix_sitemap()
    sh("git", "add", "sitemap.xml")
    sh("git", "commit", "-q", "--amend", "--no-edit", "--allow-empty")
    return [f for f in changed if f not in shell], len(shell), new


def pick(cfg, done, args):
    waiting = [i for i in cfg["items"] if i["id"] not in done and not i.get("skip")]
    if args.id:
        match = [i for i in waiting if i["id"] == args.id]
        if not match:
            raise Stop(f"item {args.id} is not waiting (already released, skipped or unknown)")
        return match[0], ""
    if cfg.get("paused") and not args.force:
        return None, "The queue is paused."
    if not waiting:
        return None, "Everything in the queue is published."
    today = datetime.date.today()
    if done and not args.force:
        last = max(datetime.date.fromisoformat(d) for d in done.values())
        if (today - last).days < cfg.get("min_days_between", 2):
            return None, f"Last release was on {last}; next one waits for its day."
    item = waiting[0]
    if datetime.date.fromisoformat(item["not_before"]) > today and not args.force:
        return None, f"Next: {item['id']} {item['title']}, planned for {item['not_before']}."
    return item, ""


def release(args):
    cfg = config()
    done = released()
    item, why = pick(cfg, done, args)
    if not item:
        today = [i for i in cfg["items"] if done.get(i["id"]) == datetime.date.today().isoformat()]
        if today and not cfg.get("paused") and not args.dry_run and not on_live(today[-1]):
            summary(f"{why} Item {today[-1]['id']} is on main but not on the live site: deploying again.")
            output("released", today[-1]["id"])
            return
        summary(why)
        return
    changed, shell, _ = apply(item)
    summary(f"**{item['id']} {item['title']}**: {len(changed)} pages rebuilt" + (f", {shell} more with a new header or footer." if shell else "."))
    if args.dry_run:
        sh("git", "push", "--dry-run", "origin", "HEAD:main")  # shows that the job is allowed to push
        summary("Dry run: nothing was pushed.")
        return
    sh("git", "push", "origin", "HEAD:main")
    output("released", item["id"])


def check_all(args):
    done, bad = released(), []
    for item in config()["items"]:
        if item["id"] in done or item.get("skip"):
            continue
        start = time.time()
        try:
            changed, shell, new = apply(item, untranslated_ok=True)
            if new:
                bad.append(item["id"])
            summary(f"- {'NEEDS TRANSLATION' if new else 'OK'} {item['id']} ({item['not_before']}) {item['title']}: {len(changed)} pages" + (f" and {shell} with a new header or footer" if shell else "") + f", {time.time() - start:.0f} s" + (f"; sentences without a translation: { {l: len(r) for l, r in new.items()} }" if new else ""))
            print("  " + " ".join(changed[:60]))
        except Stop as e:
            bad.append(item["id"])
            summary(f"- FAILED {item['id']} {item['title']}: {e}")
            break  # later items build on this one
    print("Page checks for all languages after the last item:\n" + sh(sys.executable, "scripts/i18n_qa.py", "pages", check=False)[-6000:])
    if bad:
        raise Stop(f"items that need work: {', '.join(bad)}")
    summary("All waiting items apply in order, build and pass their checks. Nothing was published.")


def fetch(url):
    req = urllib.request.Request(url + ("&" if "?" in url else "?") + f"q={int(time.time())}", headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def on_live(item):
    """False only if a page could be read and does not show the item yet."""
    for pr in item["proof"]:
        if local_file(pr["url"]).startswith("cloudflare/"):
            continue
        try:
            if not has(fetch(pr["url"]), pr["text"]):
                return False
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return False
        except OSError:
            pass
    return True


def live(args):
    item = next(i for i in config()["items"] if i["id"] == args.id)
    missing, blocked = [], []
    for attempt in range(6):
        missing, blocked = [], []
        for pr in item["proof"]:
            if local_file(pr["url"]).startswith("cloudflare/"):
                continue
            try:
                if not has(fetch(pr["url"]), pr["text"]):
                    missing.append(pr["url"])
            except urllib.error.HTTPError as e:
                (blocked if e.code in (403, 429, 503) else missing).append(f"{pr['url']} ({e.code})")
            except OSError as e:
                missing.append(f"{pr['url']} ({e})")
        if not missing:
            break
        time.sleep(20)
    if missing:
        raise Stop("published, but the new text is not on the live page yet:\n- " + "\n- ".join(missing))
    summary("Live check passed." if not blocked else "Live check could not read: " + ", ".join(blocked))
    urls = sorted({u for u in item["urls"] if u.startswith(SITE) and local_file(u).endswith(".html")})
    urls += [f"{SITE}/{l}{u[len(SITE):]}" for u in urls for l in LANGS if os.path.exists(os.path.join(l, local_file(u)))]
    body = json.dumps({"host": "tapebackup.org", "key": INDEXNOW_KEY, "urlList": urls}).encode()
    try:
        req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body, headers={"Content-Type": "application/json; charset=utf-8"})
        with urllib.request.urlopen(req, timeout=30) as r:
            summary(f"IndexNow: {len(urls)} URLs, status {r.status}")
    except OSError as e:
        summary(f"IndexNow did not accept the list: {e}")


def status(args):
    done = released()
    for i in config()["items"]:
        state = f"published {done[i['id']]}" if i["id"] in done else "skipped" if i.get("skip") else f"planned {i['not_before']}"
        print(f"{i['id']}  {state:22} {i['title']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["status", "release", "check-all", "live"])
    ap.add_argument("--id")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    try:
        {"status": status, "release": release, "check-all": check_all, "live": live}[args.command](args)
    except Stop as e:
        summary(f"STOPPED: {e}")
        with open(os.environ.get("QUEUE_ERROR_FILE", os.devnull), "w", encoding="utf-8") as f:
            f.write(str(e))
        sys.exit(1)


if __name__ == "__main__":
    main()
