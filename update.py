import json, os, re, datetime, urllib.request
from html import escape

U = "macmucks"
LANGS = [("Kotlin", "#A97BFF"), ("Python", "#3572A5"), ("Shell", "#89e051")]


def get(url, api=False):
    h = {"User-Agent": "hub-updater"}
    tok = os.environ.get("GH_TOKEN")
    if api and tok:
        h["Authorization"] = "Bearer " + tok
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30) as r:
        return r.read().decode("utf-8")


user = json.loads(get("https://api.github.com/users/" + U, True))
repos = json.loads(get("https://api.github.com/users/%s/repos?per_page=100" % U, True))
stars = sum(r.get("stargazers_count", 0) for r in repos)
created = datetime.datetime.fromisoformat(user["created_at"].replace("Z", "+00:00"))
days_active = max(1, (datetime.datetime.now(datetime.timezone.utc) - created).days)

page = get("https://github.com/users/%s/contributions" % U)
cells = []
for tag in re.findall(r"<td [^>]*ContributionCalendar-day[^>]*>", page):
    d = re.search(r'data-date="([^"]+)"', tag)
    l = re.search(r'data-level="(\d)"', tag)
    if d:
        cells.append((d.group(1), int(l.group(1)) if l else 0))
cells.sort()
m = re.search(r"([\d,]+)\s+contributions\s+in\s+the\s+last\s+year", page)
total = m.group(1) if m else "0"

W = 900
FONT = "Segoe UI, Helvetica, Arial, sans-serif"


def text(x, y, size, fill, weight, s, anchor="start", extra=""):
    return '<text x="%s" y="%s" font-size="%s" fill="%s" font-weight="%s" text-anchor="%s" %s>%s</text>' % (
        x, y, size, fill, weight, anchor, extra, escape(str(s)))


def box(x, y, w, h):
    return '<rect x="%s" y="%s" width="%s" height="%s" rx="12" fill="#0d1117" stroke="#30363d"/>' % (x, y, w, h)


out = []
# header card
out.append(box(0.5, 0.5, W - 1, 92))
out.append(text(28, 42, 26, "#ffffff", 700, "Welcome to %s's Hub" % U))
out.append(text(28, 70, 15, "#9da5b0", 400, "Explore my open source contributions and projects"))

# stat tiles
tiles = [(user.get("public_repos", 0), "TOTAL REPOS"), (stars, "ALL STARS"),
         (user.get("followers", 0), "FOLLOWERS"), (days_active, "DAYS ACTIVE")]
tw = (W - 3 * 16) / 4
for i, (n, label) in enumerate(tiles):
    x = i * (tw + 16)
    out.append(box(x + 0.5, 112.5, tw - 1, 104))
    out.append(text(x + tw / 2, 168, 38, "#ffffff", 700, n, "middle"))
    out.append(text(x + tw / 2, 196, 12, "#9da5b0", 400, label, "middle", 'letter-spacing="1.5"'))

# contributions
out.append(text(0, 262, 22, "#ffffff", 700, "Contributions"))
out.append(text(W, 262, 15, "#ffffff", 400, "%s in the last year" % total, "end"))
out.append(box(0.5, 280.5, W - 1, 190))
S, OX, OY = 15, 44, 332
COL = ["#161b22", "#196c2e", "#26a641", "#39d353", "#56e56b"]
last = None
for i, (d, lvl) in enumerate(cells):
    c, r = divmod(i, 7)
    out.append('<rect x="%d" y="%d" width="12" height="12" rx="3" fill="%s"/>' % (OX + c * S, OY + r * S, COL[min(lvl, 4)]))
    if r == 0:
        mon = int(d[5:7])
        if mon != last:
            name = datetime.date(2000, mon, 1).strftime("%b")
            out.append(text(OX + c * S, 318, 12, "#9da5b0", 400, name))
            last = mon
for r, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
    out.append(text(OX - 10, OY + r * S + 10, 12, "#9da5b0", 400, name, "end"))
out.append(text(28, 456, 14, "#9da5b0", 400, "Last 52 weeks of activity"))

# tech stack
out.append(text(0, 512, 22, "#ffffff", 700, "Tech Stack & Languages"))
out.append(box(0.5, 530.5, W - 1, 74))
x = 28
for name, color in LANGS:
    w = 44 + len(name) * 8.5
    out.append('<rect x="%s" y="552" width="%s" height="32" rx="16" fill="#161b22" stroke="%s" stroke-opacity="0.6"/>' % (x, w, color))
    out.append('<circle cx="%s" cy="568" r="5" fill="%s"/>' % (x + 18, color))
    out.append(text(x + 32, 573, 14, "#e6edf3", 400, name))
    x += w + 12

H = 604
svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="-1 -1 %d %d" font-family="%s">'
       '<rect x="-1" y="-1" width="%d" height="%d" fill="#010409"/>%s</svg>') % (
    W + 2, H + 2, W + 2, H + 2, FONT, W + 2, H + 2, "".join(out))
with open("hub.svg", "w", encoding="utf-8") as f:
    f.write(svg)
print("ok", total, len(cells), user.get("public_repos"), stars, days_active)
