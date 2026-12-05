#!/usr/bin/env python3
"""Set up the private data repo that sits beside this public one.

    python3 build/init_private.py               # sets up ../ticket-stub-pile-private
    python3 build/init_private.py --dir PATH    # somewhere else (then build with --master)

Run it once, after creating an EMPTY PRIVATE repo on GitHub and cloning it beside this
repo. (A plain folder also works; turn it into a git repo and push it later.)

It writes, into that folder:
  README.md, AGENTS.md, CLAUDE.md   from build/private-template/*.tmpl
  stub-pile-data.json               an empty master (no shows) in the right format
and then runs build/build.py --private-only once, which generates the private tracker
(stub-pile.html, stub-pile.jsx, stub-pile-shows.jsx) beside the master without touching
this repo's public/ and docs/.

It never overwrites anything. A file that already exists is left alone and reported,
so running it again on a working private repo is harmless.
"""
import argparse, json, os, re, subprocess, sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TEMPLATES = os.path.join(HERE, "private-template")


def public_repo_slug():
    """owner/name of this repo from its git remote, for links in the private README."""
    try:
        url = subprocess.run(["git", "-C", ROOT, "remote", "get-url", "origin"],
                             capture_output=True, text=True, check=True).stdout.strip()
        m = re.search(r"github\.com[:/]+([^/]+/[^/]+?)(?:\.git)?/?$", url)
        if m:
            return m.group(1)
    except Exception:
        pass
    return "OWNER/" + os.path.basename(ROOT)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default=os.path.join(os.path.dirname(ROOT), "ticket-stub-pile-private"),
                    help="private repo folder (default: ../ticket-stub-pile-private)")
    a = ap.parse_args()
    target = os.path.abspath(a.dir)

    if target == ROOT or target.startswith(ROOT + os.sep):
        sys.exit("The private repo must be a separate folder, not inside this public repo.")
    os.makedirs(target, exist_ok=True)

    slug = public_repo_slug()
    values = {"{{PUBLIC_REPO}}": slug, "{{PUBLIC_NAME}}": slug.split("/")[-1]}

    files = {}
    for name in ("README.md", "AGENTS.md", "CLAUDE.md"):
        text = open(os.path.join(TEMPLATES, name + ".tmpl"), encoding="utf-8").read()
        for k, v in values.items():
            text = text.replace(k, v)
        files[name] = text
    files["stub-pile-data.json"] = json.dumps(
        {"exported": date.today().isoformat(), "count": 0, "items": []}, indent=2) + "\n"

    for name, text in files.items():
        p = os.path.join(target, name)
        if os.path.exists(p):
            print(f"  kept    {name} (already there)")
            continue
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"  wrote   {name}")

    master = os.path.join(target, "stub-pile-data.json")
    print("\nRunning the first build…")
    # --private-only: an empty master must not overwrite this repo's public files.
    r = subprocess.run([sys.executable, os.path.join(HERE, "build.py"), "--master", master, "--private-only"])
    if r.returncode:
        sys.exit(r.returncode)

    default = os.path.join(os.path.dirname(ROOT), "ticket-stub-pile-private")
    print(f"""
Done. Next:
  1. Check the private repo on GitHub is set to PRIVATE.
  2. cd {target}
     git add -A && git commit -m "Private master" && git push
  3. Add shows to stub-pile-data.json (see AGENTS.md and the concert-history skill),
     rebuild with python3 build/build.py{'' if target == default else ' --master ' + master},
     and commit both repos.""")


if __name__ == "__main__":
    main()
