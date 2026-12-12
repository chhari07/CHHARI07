#!/usr/bin/env python3
"""Draws the real GitHub contribution map: assets/profile/activity-dark.svg + activity-light.svg.
Same data as the graph on github.com/chhari07. Needs GITHUB_TOKEN (Actions gives it) or `gh auth token`.
  GITHUB_TOKEN=$(gh auth token) python3 scripts/activity.py"""
import json, os, datetime as dt, urllib.request

LOGIN = 'chhari07'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'profile')
Q = '{user(login:"%s"){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}' % LOGIN
req = urllib.request.Request('https://api.github.com/graphql', json.dumps({'query': Q}).encode(),
                             {'Authorization': 'bearer ' + os.environ['GITHUB_TOKEN'], 'User-Agent': 'profile-activity'})
cal = json.load(urllib.request.urlopen(req))['data']['user']['contributionsCollection']['contributionCalendar']
weeks, total = cal['weeks'], cal['totalContributions']

THEMES = {'dark': ['#161B22', '#0E4429', '#006D32', '#26A641', '#39D353'], 'light': ['#EBEDF0', '#9BE9A8', '#40C463', '#30A14E', '#216E39']}
LEVELS = ['NONE', 'FIRST_QUARTILE', 'SECOND_QUARTILE', 'THIRD_QUARTILE', 'FOURTH_QUARTILE']
W = 856; STEP = W / len(weeks); CELL = STEP * .82; H = STEP * 7
for theme, colours in THEMES.items():
    o = []
    for i, w in enumerate(weeks):
        for day in w['contributionDays']:
            wd = (dt.date.fromisoformat(day['date']).weekday() + 1) % 7  # Sunday = 0
            n = day['contributionCount']
            o.append(f'<rect x="{i * STEP:.2f}" y="{wd * STEP:.2f}" width="{CELL:.2f}" height="{CELL:.2f}" rx="2.5" fill="{colours[LEVELS.index(day["contributionLevel"])]}">'
                     f'<title>{n} contribution{"s" if n != 1 else ""} on {day["date"]}</title></rect>')
    open(os.path.join(OUT, f'activity-{theme}.svg'), 'w').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H:.0f}" viewBox="0 0 {W} {H:.1f}">{"".join(o)}</svg>')
print(total, 'contributions,', len(weeks), 'weeks')
