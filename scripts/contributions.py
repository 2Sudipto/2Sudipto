"""Draw assets/contributions.svg: the last year of GitHub contributions as a
calendar in the profile's black / baby-blue theme, plus streak stats.

Reads the public contribution calendar, so it needs no token.
"""
import datetime as dt
import os
import re
import urllib.request

USER = "2Sudipto"
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "contributions.svg")

LEVELS = ["#16191e", "#1d3a5c", "#2f6aa8", "#5aa5ec", "#8ecbff"]
MONO = "JetBrains Mono, SFMono-Regular, Consolas, Menlo, monospace"
SANS = "Segoe UI, Inter, Helvetica Neue, Arial, sans-serif"


def fetch():
    req = urllib.request.Request(
        f"https://github.com/users/{USER}/contributions",
        headers={"User-Agent": "profile-readme", "X-Requested-With": "XMLHttpRequest"},
    )
    with urllib.request.urlopen(req) as resp:
        html = resp.read().decode("utf-8")

    cells = {}  # id -> (date, level)
    for m in re.finditer(r"<td[^>]*?data-date=\"([\d-]+)\"[^>]*?>", html):
        tag = m.group(0)
        cid = re.search(r'id="([^"]+)"', tag)
        lvl = re.search(r'data-level="(\d)"', tag)
        if cid and lvl:
            cells[cid.group(1)] = (dt.date.fromisoformat(m.group(1)), int(lvl.group(1)))

    counts = {}
    for m in re.finditer(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', html):
        if m.group(1) in cells:
            n = re.match(r"\s*([\d,]+) contribution", m.group(2))
            counts[m.group(1)] = int(n.group(1).replace(",", "")) if n else 0

    days = {}
    for cid, (date, lvl) in cells.items():
        days[date] = (counts.get(cid, 1 if lvl else 0), lvl)
    return dict(sorted(days.items()))


def streaks(days):
    dates = list(days)
    longest = run = 0
    for d in dates:
        run = run + 1 if days[d][0] else 0
        longest = max(longest, run)
    current = 0
    i = len(dates) - 1
    if i >= 0 and days[dates[i]][0] == 0:  # today not counted yet
        i -= 1
    while i >= 0 and days[dates[i]][0]:
        current += 1
        i -= 1
    return current, longest


def render(days):
    dates = list(days)
    first = dates[0] - dt.timedelta(days=(dates[0].weekday() + 1) % 7)  # back to Sunday
    weeks = (dates[-1] - first).days // 7 + 1
    x0, y0, step, size = 62, 92, 15, 11

    total = sum(c for c, _ in days.values())
    active = sum(1 for c, _ in days.values() if c)
    current, longest = streaks(days)

    out = []
    a = out.append
    a(f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="290" viewBox="0 0 900 290" role="img" '
      f'aria-label="GitHub activity: {total} contributions in the last year, {active} active days, '
      f'current streak {current} day{"s" if current != 1 else ""}, longest streak {longest} day{"s" if longest != 1 else ""}.">')
    a('<rect width="900" height="290" rx="14" fill="#0a0b0d"/>')
    a('<rect x="0.5" y="0.5" width="899" height="289" rx="14" fill="none" stroke="#1e2228"/>')
    a(f'<text x="30" y="36" font-family="{MONO}" font-size="12" fill="#8b929b">~$ <tspan fill="#8ecbff">git</tspan> log --since=1.year</text>')
    a(f'<text x="870" y="36" font-family="{MONO}" font-size="10" letter-spacing="1" fill="#5c636c" text-anchor="end">'
      f'UPDATED {dates[-1].strftime("%b %d, %Y").upper()}</text>')
    a('<rect x="30" y="50" width="840" height="1" fill="#1e2228"/>')

    # month labels
    a(f'<g font-family="{MONO}" font-size="10" fill="#8b929b">')
    last_month = None
    for w in range(weeks):
        d = first + dt.timedelta(weeks=w)
        if d.month != last_month and w < weeks - 2:
            if last_month is not None or d.day <= 7:
                a(f'<text x="{x0 + w * step}" y="{y0 - 10}">{d.strftime("%b")}</text>')
            last_month = d.month
    a("</g>")
    a(f'<g font-family="{MONO}" font-size="9.5" fill="#5c636c">')
    for row, label in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        a(f'<text x="30" y="{y0 + row * step + 9}">{label}</text>')
    a("</g>")

    # cells
    a("<g>")
    for date, (count, lvl) in days.items():
        w = (date - first).days // 7
        r = (date.weekday() + 1) % 7
        title = f"{count} contribution{'s' if count != 1 else ''} on {date.isoformat()}"
        a(f'<rect x="{x0 + w * step}" y="{y0 + r * step}" width="{size}" height="{size}" rx="2.5" '
          f'fill="{LEVELS[lvl]}"><title>{title}</title></rect>')
    a("</g>")

    # stats
    ys = y0 + 7 * step + 22
    a(f'<rect x="30" y="{ys}" width="840" height="1" fill="#1e2228"/>')
    stats = [(f"{total}", "CONTRIBUTIONS"), (f"{active}", "ACTIVE DAYS"),
             (f"{current}d", "CURRENT STREAK"), (f"{longest}d", "LONGEST STREAK")]
    for i, (num, label) in enumerate(stats):
        x = 30 + i * 150
        a(f'<text x="{x}" y="{ys + 36}" font-family="{SANS}" font-size="22" font-weight="600" fill="#f5f7fa">{num}</text>')
        a(f'<text x="{x}" y="{ys + 54}" font-family="{MONO}" font-size="9.5" letter-spacing="1.2" fill="#8b929b">{label}</text>')
    lx = 870 - 5 * 15 - 34
    a(f'<text x="{lx - 8}" y="{ys + 45}" font-family="{MONO}" font-size="9.5" fill="#5c636c" text-anchor="end">Less</text>')
    for i, c in enumerate(LEVELS):
        a(f'<rect x="{lx + i * 15}" y="{ys + 36}" width="11" height="11" rx="2.5" fill="{c}"/>')
    a(f'<text x="870" y="{ys + 45}" font-family="{MONO}" font-size="9.5" fill="#5c636c" text-anchor="end">More</text>')
    a("</svg>")
    return "\n".join(out) + "\n"


def main():
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(render(fetch()))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
