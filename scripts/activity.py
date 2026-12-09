#!/usr/bin/env python3
"""Draws the real GitHub contribution map as a bento tile: assets/bento/activity.svg (+ tech.svg).
Same data as the graph on github.com/chhari07. Needs GITHUB_TOKEN (Actions gives it) or `gh auth token`.
  GITHUB_TOKEN=$(gh auth token) python3 scripts/activity.py"""
import json, os, datetime as dt, urllib.request
from xml.sax.saxutils import escape

LOGIN = 'chhari07'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'bento')
Q = '{user(login:"%s"){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}' % LOGIN
req = urllib.request.Request('https://api.github.com/graphql', json.dumps({'query': Q}).encode(),
                             {'Authorization': 'bearer ' + os.environ['GITHUB_TOKEN'], 'User-Agent': 'profile-activity'})
cal = json.load(urllib.request.urlopen(req))['data']['user']['contributionsCollection']['contributionCalendar']
weeks, total = cal['weeks'], cal['totalContributions']

FONT = "Inter, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
TILE, LINE, INK, MUT = '#141821', '#232a36', '#F1F3F5', '#8B95A3'
LV = {'NONE': '#1F2633', 'FIRST_QUARTILE': '#0e4429', 'SECOND_QUARTILE': '#006d32', 'THIRD_QUARTILE': '#26a641', 'FOURTH_QUARTILE': '#39d353'}
def T(x, y, s, size, fill, w=400, a='start', ls=0):
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{w}" fill="{fill}" '
            f'text-anchor="{a}" letter-spacing="{ls}">{escape(str(s))}</text>')
def tile(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="18" fill="{TILE}" stroke="{LINE}"/>{body}</svg>')

W, CELL, GAP, X0, Y0 = 868, 12, 3, 64, 84
o = [T(28, 40, 'CONTRIBUTIONS · LAST 12 MONTHS', 12, MUT, 700, ls=2),
     T(W - 28, 42, f'{total} contributions in the last year', 15, INK, 700, 'end')]
for d, lab in [(1, 'Mon'), (3, 'Wed'), (5, 'Fri')]:
    o.append(T(X0 - 10, Y0 + d * (CELL + GAP) + 10, lab, 10, MUT, a='end'))
last_month = None
for i, w in enumerate(weeks):
    x = X0 + i * (CELL + GAP)
    m = dt.date.fromisoformat(w['contributionDays'][0]['date']).strftime('%b')
    if m != last_month and i < len(weeks) - 2:
        if last_month is not None or w['contributionDays'][0]['date'][8:] <= '07': o.append(T(x, Y0 - 10, m, 10, MUT))
        last_month = m
    for day in w['contributionDays']:
        wd = (dt.date.fromisoformat(day['date']).weekday() + 1) % 7  # Sun=0
        n = day['contributionCount']
        o.append(f'<rect x="{x}" y="{Y0 + wd * (CELL + GAP)}" width="{CELL}" height="{CELL}" rx="2.5" fill="{LV[day["contributionLevel"]]}">'
                 f'<title>{n} contribution{"s" if n != 1 else ""} on {day["date"]}</title></rect>')
yb = Y0 + 7 * (CELL + GAP) + 26
o.append(T(28, yb, f'Live from github.com/{LOGIN} · updated {dt.date.today():%d %b %Y}', 11, MUT))
lx = W - 28 - 5 * 15 - 34
o.append(T(lx - 8, yb, 'Less', 11, MUT, a='end'))
for i, c in enumerate(LV.values()): o.append(f'<rect x="{lx + i * 15}" y="{yb - 10}" width="11" height="11" rx="2" fill="{c}"/>')
o.append(T(lx + 5 * 15 + 4, yb, 'More', 11, MUT))
H = yb + 24
open(os.path.join(OUT, 'activity.svg'), 'w').write(tile(W, H, ''.join(o)))

STACK = ['TypeScript', 'Next.js', 'React', 'Node', 'Python', 'Supabase', 'Claude API', 'Capacitor', 'Tailwind', 'Figma']
o, x = [T(28, 40, 'STACK', 12, MUT, 700, ls=2)], 28
for s in STACK:
    w = len(s) * 7.2 + 20
    o += [f'<rect x="{x}" y="58" width="{w:.0f}" height="30" rx="15" fill="#1F2633"/>', T(x + w / 2, 78, s, 13, INK, 500, 'middle')]
    x += w + 6
open(os.path.join(OUT, 'tech.svg'), 'w').write(tile(W, 110, ''.join(o)))
print(total, 'contributions,', len(weeks), 'weeks')
