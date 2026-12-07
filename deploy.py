"""One-command deploy: builds the site, creates the GitHub repo if needed,
pushes the files and enables GitHub Pages.

Usage:  python deploy.py
Needs:  GITHUB_TOKEN in .env (this folder or the parent folder).
The repo is ONLY a mirror of this folder - never edit files on GitHub itself,
always edit config.json/avatar here and re-run deploy.py (push is --force).
"""
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build import build  # noqa: E402


def find_token():
    for path in (os.path.join(HERE, ".env"), os.path.join(HERE, "..", ".env")):
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                for line in f:
                    if line.strip().startswith("GITHUB_TOKEN="):
                        return line.strip().split("=", 1)[1].strip()
    return None


def api(token, method, path, body=None):
    req = urllib.request.Request(
        f"https://api.github.com{path}",
        data=json.dumps(body).encode() if body is not None else None,
        method=method,
        headers={"Authorization": f"Bearer {token}",
                 "Accept": "application/vnd.github+json",
                 "User-Agent": "hub-deploy",
                 "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read()
            return r.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read() or b"{}")
        except Exception:
            return e.code, {}


def run(cmd, **kw):
    r = subprocess.run(cmd, cwd=HERE, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        raise RuntimeError(f"{' '.join(cmd)}\n{r.stdout}\n{r.stderr}")
    return r.stdout.strip()


def main():
    cfg = build()
    token = find_token()
    if not token:
        print("ERROR: GITHUB_TOKEN not found in .env (this folder or parent)")
        return 2

    st, user = api(token, "GET", "/user")
    if st != 200:
        print(f"ERROR: GitHub auth failed (HTTP {st}) - check GITHUB_TOKEN")
        return 2
    username = user["login"]
    print(f"github user: {username}")

    repo = cfg.get("repo") or (
        f"{username}.github.io" if cfg["nick"].lower() == username.lower() else cfg["nick"])
    print(f"repo: {repo}")

    st, d = api(token, "POST", "/user/repos", {
        "name": repo, "private": False,
        "has_issues": False, "has_wiki": False, "has_projects": False})
    if st == 201:
        print("repo created")
    elif st == 422:
        print("repo exists - reusing")
    else:
        print(f"ERROR creating repo: HTTP {st} {str(d)[:200]}")
        return 2

    # .gitignore must exist before add so .env is never committed
    with open(os.path.join(HERE, ".gitignore"), "w") as f:
        f.write(".env\n")

    if not os.path.exists(os.path.join(HERE, ".git")):
        run(["git", "init", "-q"])
    run(["git", "add", "-A"])
    run(["git", "-c", f"user.name={username}",
         "-c", f"user.email={username}@users.noreply.github.com",
         "commit", "-q", "-m", "update hub", "--allow-empty"])
    push_url = f"https://x-access-token:{token}@github.com/{username}/{repo}.git"
    run(["git", "push", "-q", "--force", push_url, "HEAD:main"])
    # keep a clean remote without the token for transparency
    subprocess.run(["git", "remote", "remove", "origin"], cwd=HERE, capture_output=True)
    run(["git", "remote", "add", "origin", f"https://github.com/{username}/{repo}.git"])
    print("pushed")

    st, d = api(token, "POST", f"/repos/{username}/{repo}/pages",
                {"source": {"branch": "main", "path": "/"}})
    if st in (201, 204):
        print("pages enabled")
    elif st == 409:
        print("pages already enabled")
    else:
        print(f"pages enable: HTTP {st} {str(d)[:200]} (may need manual enable in repo settings)")

    url = (f"https://{username}.github.io/" if repo.lower() == f"{username.lower()}.github.io"
           else f"https://{username}.github.io/{repo}/")
    print(f"\nDONE -> {url}\nsite goes live within ~1-2 minutes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
