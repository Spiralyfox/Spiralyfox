"""Génère les cartes de stats du profil (SVG clair + sombre) depuis l'API GitHub.

Lancé chaque jour par .github/workflows/stats.yml ; en local : GITHUB_TOKEN=... python scripts/stats.py
"""
import datetime as dt
import json
import os
import urllib.request
from html import escape

USER = os.environ.get("GH_USER", "Spiralyfox")
TOKEN = os.environ["GITHUB_TOKEN"]
OUT = os.path.join(os.path.dirname(__file__), "..", "assets")

THEMES = {
    "dark": dict(bg="#0d1117", border="#30363d", text="#e6edf3", muted="#8b949e", grid="#21262d", empty="#161b22"),
    "light": dict(bg="#ffffff", border="#d0d7de", text="#1f2328", muted="#656d76", grid="#eaeef2", empty="#ebedf0"),
}
A1, A2 = "#4568dc", "#b06ab3"  # même dégradé que le header capsule-render
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
LANG_COLORS = {
    "Python": "#3572A5", "Go": "#00ADD8", "HTML": "#e34c26", "PHP": "#4F5D95", "Java": "#b07219",
    "Shell": "#89e051", "C#": "#178600", "CSS": "#663399", "JavaScript": "#f1e05a", "TypeScript": "#3178c6",
    "Batchfile": "#C1F12E", "Kotlin": "#A97BFF", "SQL": "#e38c00", "Vue": "#41b883", "PowerShell": "#012456",
}
MONTHS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]


def api(url, body=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None,
                                 headers={"Authorization": f"Bearer {TOKEN}", "User-Agent": USER})
    with urllib.request.urlopen(req) as r:
        return json.load(r)


def streaks(counts):
    """counts : contributions par jour, du plus ancien à aujourd'hui. Renvoie (série actuelle, meilleure série)."""
    best = run = 0
    for c in counts:
        run = run + 1 if c else 0
        best = max(best, run)
    cur = 0
    # aujourd'hui sans contribution ne casse pas encore la série
    for c in reversed(counts[:-1] if counts and not counts[-1] else counts):
        if not c:
            break
        cur += 1
    return cur, best


assert streaks([1, 0, 1, 1, 0]) == (2, 2)
assert streaks([1, 1, 1]) == (3, 3)
assert streaks([0, 0]) == (0, 0)


def fetch():
    q = """query($l:String!){user(login:$l){followers{totalCount}
      repositories(ownerAffiliations:OWNER,isFork:false,first:100,privacy:PUBLIC){totalCount
        nodes{stargazerCount languages(first:20){edges{size node{name}}}}}
      contributionsCollection{totalCommitContributions totalPullRequestContributions totalIssueContributions
        contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""
    u = api("https://api.github.com/graphql", {"query": q, "variables": {"l": USER}})["data"]["user"]
    langs = {}
    for repo in u["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    cc = u["contributionsCollection"]
    days = [d for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    return dict(
        repos=u["repositories"]["totalCount"],
        stars=sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
        followers=u["followers"]["totalCount"],
        commits=cc["totalCommitContributions"],
        prs=cc["totalPullRequestContributions"],
        total=cc["contributionCalendar"]["totalContributions"],
        langs=langs,
        weeks=[(w["contributionDays"][0]["date"], sum(d["contributionCount"] for d in w["contributionDays"]))
               for w in cc["contributionCalendar"]["weeks"]],
        streak=streaks([d["contributionCount"] for d in days]),
    )


def card(w, h, t, body, title):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">
<title>{escape(title)}</title>
<defs><linearGradient id="g" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="{A1}"/><stop offset="1" stop-color="{A2}"/></linearGradient>
<linearGradient id="gv" x1="0" x2="0" y1="1" y2="0"><stop offset="0" stop-color="{A1}"/><stop offset="1" stop-color="{A2}"/></linearGradient></defs>
<style>
text{{font-family:{FONT};fill:{t['text']}}} .m{{fill:{t['muted']};font-size:12px}} .h{{font-size:15px;font-weight:600}}
.n{{font-size:26px;font-weight:700}} .f{{opacity:0;animation:f .6s ease-out forwards}}
@keyframes f{{to{{opacity:1}}}} @keyframes up{{from{{transform:scaleY(0)}}}} @keyframes x{{from{{transform:scaleX(0)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important;opacity:1!important}}}}
</style>
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="10" fill="{t['bg']}" stroke="{t['border']}"/>
<rect x="24" y="22" width="3" height="16" rx="1.5" fill="url(#g)"/>
<text x="36" y="35" class="h">{escape(title)}</text>
{body}
</svg>"""


def overview(s, t):
    items = [("Contributions", s["total"]), ("Commits", s["commits"]), ("Pull requests", s["prs"]),
             ("Dépôts publics", s["repos"]), ("Série actuelle", f'{s["streak"][0]} j'), ("Meilleure série", f'{s["streak"][1]} j')]
    body = ""
    for i, (label, val) in enumerate(items):
        x, y = 24 + (i % 3) * 132, 86 + (i // 3) * 74
        body += (f'<g class="f" style="animation-delay:{i * 80}ms"><text x="{x}" y="{y}" class="n">{escape(str(val))}</text>'
                 f'<text x="{x}" y="{y + 20}" class="m">{label}</text></g>')
    body += f'<text x="24" y="232" class="m" style="font-size:11px">Sur les 12 derniers mois · {s["stars"]} étoiles · {s["followers"]} abonnés</text>'
    return card(420, 250, t, body, "Activité GitHub")


def languages(s, t):
    top = sorted(s["langs"].items(), key=lambda kv: -kv[1])
    total = sum(v for _, v in top) or 1
    shown = top[:7]
    rest = total - sum(v for _, v in shown)
    if rest:
        shown.append(("Autres", rest))
    body, x = '<clipPath id="c"><rect x="24" y="58" width="372" height="10" rx="5"/></clipPath><g clip-path="url(#c)" style="transform-origin:24px 0;animation:x .9s ease-out">', 24.0
    for name, v in shown:
        w = 372 * v / total
        body += f'<rect x="{x:.2f}" y="58" width="{w + .5:.2f}" height="10" fill="{LANG_COLORS.get(name, t["muted"])}"/>'
        x += w
    body += "</g>"
    for i, (name, v) in enumerate(shown):
        cx, cy = 24 + (i % 2) * 190, 98 + (i // 2) * 34
        body += (f'<g class="f" style="animation-delay:{200 + i * 70}ms"><circle cx="{cx + 5}" cy="{cy - 4}" r="5" fill="{LANG_COLORS.get(name, t["muted"])}"/>'
                 f'<text x="{cx + 18}" y="{cy}" font-size="13">{escape(name)}</text>'
                 f'<text x="{cx + 172}" y="{cy}" class="m" text-anchor="end">{100 * v / total:.1f} %</text></g>')
    body += '<text x="24" y="232" class="m" style="font-size:11px">Volume de code des dépôts publics (hors forks)</text>'
    return card(420, 250, t, body, "Langages")


def activity(s, t):
    weeks = s["weeks"][-53:]
    W, H, x0, y0, ch = 860, 230, 40, 58, 120
    peak = max((c for _, c in weeks), default=0) or 1
    bw = (W - x0 - 24) / len(weeks)
    body = ""
    for k in range(0, 5):
        y = y0 + ch - ch * k / 4
        body += f'<line x1="{x0}" x2="{W - 24}" y1="{y:.1f}" y2="{y:.1f}" stroke="{t["grid"]}"/>'
        body += f'<text x="{x0 - 8}" y="{y + 4:.1f}" class="m" style="font-size:10px" text-anchor="end">{round(peak * k / 4)}</text>'
    last_month = None
    for i, (date, c) in enumerate(weeks):
        x = x0 + i * bw
        h = max(ch * c / peak, 2 if c else 0)
        fill = "url(#gv)" if c else t["empty"]
        body += (f'<rect x="{x + 1.5:.1f}" y="{y0 + ch - max(h, 2):.1f}" width="{bw - 3:.1f}" height="{max(h, 2):.1f}" rx="2" fill="{fill}" '
                 f'style="transform-origin:0 {y0 + ch}px;animation:up .7s ease-out {i * 12}ms backwards"><title>Semaine du {date} : {c}</title></rect>')
        m = int(date[5:7])
        if m != last_month and i < len(weeks) - 2:
            body += f'<text x="{x + 1.5:.1f}" y="{y0 + ch + 20}" class="m" style="font-size:11px">{MONTHS[m - 1]}</text>'
            last_month = m
    body += f'<text x="{W - 24}" y="35" class="m" text-anchor="end">{s["total"]} contributions · pic à {peak} sur une semaine</text>'
    return card(W, H, t, body, "Contributions par semaine")


def main():
    s = fetch()
    os.makedirs(OUT, exist_ok=True)
    for name, fn in (("overview", overview), ("languages", languages), ("activity", activity)):
        for theme, t in THEMES.items():
            with open(os.path.join(OUT, f"{name}-{theme}.svg"), "w", encoding="utf-8") as f:
                f.write(fn(s, t))
    print(f"stats {dt.date.today()} : {s['total']} contributions, {len(s['langs'])} langages")


if __name__ == "__main__":
    main()
