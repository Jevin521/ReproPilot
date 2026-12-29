"""Read public GitHub source through the GitHub API without executing it."""
import base64
import json
import os
import urllib.error
import re
import urllib.request
from .core import digest, evidence


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise ValueError("Unexpected GitHub redirect")


def fetch_repo(url):
    match = re.fullmatch(r"https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?/?", url)
    if not match or any(x in {".", ".."} for x in match.groups()):
        raise ValueError("Expected a public https://github.com/owner/repo URL")
    owner, repo = match.groups()
    opener = urllib.request.build_opener(NoRedirect)

    def get(route):
        headers = {"Accept":"application/vnd.github+json","User-Agent":"ReproPilot/0.1"}
        token = os.environ.get("REPROPILOT_GITHUB_TOKEN")
        if token:
            headers["Authorization"] = "Bearer " + token
        req = urllib.request.Request("https://api.github.com/repos/" + owner + "/" + repo + route,
                                     headers=headers)
        try:
            with opener.open(req, timeout=15) as response:
                raw = response.read(4_000_001)
        except urllib.error.HTTPError as exc:
            if exc.code in (403, 429) and (exc.headers.get("X-RateLimit-Remaining") == "0" or exc.code == 429):
                raise ValueError("GitHub API rate limit reached. Retry later or configure REPROPILOT_GITHUB_TOKEN.") from None
            raise ValueError(f"GitHub API returned HTTP {exc.code}") from None
        if len(raw)>4_000_000:
            raise ValueError("GitHub response too large")
        return json.loads(raw)

    meta = get("")
    if meta.get("private"):
        raise ValueError("Only public repositories are supported")
    commit = get("/commits/" + meta["default_branch"])["sha"]
    tree = get("/git/trees/" + commit + "?recursive=1")
    if tree.get("truncated"):
        raise ValueError("GitHub tree truncated")
    candidates = [x for x in tree["tree"] if x["type"]=="blob" and x.get("mode") in ("100644","100755")
                  and x.get("size", 0)<100_000 and
                  (x["path"].lower().endswith((".py",".toml",".md")) or x["path"].endswith("requirements.txt"))]
    candidates.sort(key=lambda x: (0 if x["path"].lower() in ("readme.md","requirements.txt","pyproject.toml") else 1,x["path"]))
    records = []
    for item in candidates[:20]:
        blob = get("/git/blobs/" + item["sha"])
        raw = base64.b64decode(blob["content"])
        txt = raw.decode(errors="replace")
        records.append(evidence("repository",url=url,commit=commit,path=item["path"],
                                sha256=digest(raw),start_line=1,end_line=min(60,max(1,len(txt.splitlines()))),
                                excerpt="\n".join(txt.splitlines()[:60])[:4000]))
    return {"url":url,"commit":commit,"files":records,"sampled":len(candidates)>20}
