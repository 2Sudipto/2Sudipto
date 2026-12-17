"""Rebuild the CCNA lab table in README.md from the files in 2Sudipto/networking-labs.

Every "Day NN - Title.md" file in that repo becomes one row, so a new lab
shows up on the profile without editing the README by hand.
"""
import json
import os
import re
import urllib.parse
import urllib.request

REPO = "2Sudipto/networking-labs"
README = os.path.join(os.path.dirname(__file__), "..", "README.md")
START, END = "<!-- LABS:START -->", "<!-- LABS:END -->"


def fetch_tree():
    req = urllib.request.Request(
        f"https://api.github.com/repos/{REPO}/git/trees/HEAD?recursive=1",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-readme"},
    )
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req) as resp:
        return json.load(resp)["tree"]


def build_table(tree):
    rows = []
    for item in tree:
        path = item["path"]
        name = os.path.basename(path)
        m = re.match(r"Day\s*(\d+)\s*[-–—]\s*(.+)\.md$", name, re.I)
        if item["type"] != "blob" or not m:
            continue
        url = f"https://github.com/{REPO}/blob/main/{urllib.parse.quote(path)}"
        rows.append((int(m.group(1)), m.group(2).strip(), url))
    rows.sort()
    lines = ["| Lab | Write-up |", "|:---:|:---|"]
    lines += [f"| `{n:02d}` | [{title}]({url}) |" for n, title, url in rows]
    return "\n".join(lines)


def main():
    with open(README, encoding="utf-8") as f:
        text = f.read()
    table = build_table(fetch_tree())
    new = re.sub(
        re.escape(START) + r".*?" + re.escape(END),
        f"{START}\n{table}\n{END}",
        text,
        flags=re.S,
    )
    if new != text:
        with open(README, "w", encoding="utf-8", newline="\n") as f:
            f.write(new)
        print("README updated")
    else:
        print("No change")


if __name__ == "__main__":
    main()
