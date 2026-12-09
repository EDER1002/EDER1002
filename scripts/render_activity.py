#!/usr/bin/env python3
"""Render a contribution calendar from GitHub GraphQL JSON. No external dependencies."""
import datetime as dt
import html
import json
import pathlib
import sys

PALETTE = ('#2a2728', '#48252a', '#782a33', '#a52c39', '#db5963')
LEVELS = ('NONE', 'FIRST_QUARTILE', 'SECOND_QUARTILE', 'THIRD_QUARTILE', 'FOURTH_QUARTILE')

def render(payload):
    if payload.get('errors'):
        raise ValueError('GitHub returned GraphQL errors')
    cal = payload['data']['user']['contributionsCollection']['contributionCalendar']
    weeks = cal['weeks']
    if not 1 <= len(weeks) <= 55:
        raise ValueError('Unexpected calendar size')
    total = cal['totalContributions']
    if not isinstance(total, int) or total < 0:
        raise ValueError('Invalid contribution total')
    dates = set()
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="245" viewBox="0 0 1100 245" role="img" aria-labelledby="title desc">',
             '<title id="title">GitHub contribution activity</title>',
             f'<desc id="desc">{total} contributions in the calendar returned by GitHub.</desc>',
             '<rect width="1100" height="245" rx="0" fill="#0e0e0f"/><rect x="1" y="1" width="1098" height="243" rx="0" fill="none" stroke="#554448"/>',
             '<g font-family="monospace"><text x="36" y="37" fill="#c94550" font-size="16" letter-spacing="1">CONTRIBUTION ACTIVITY</text>',
             f'<text x="1064" y="37" fill="#ddd7ce" font-size="15" text-anchor="end">{total:,} contributions</text>']
    month = None
    for col, week in enumerate(weeks):
        days = week['contributionDays']
        if not 1 <= len(days) <= 7:
            raise ValueError('Invalid week')
        x = 64 + col * 18
        first = dt.date.fromisoformat(days[0]['date'])
        if first.month != month and (col == 0 or first.day <= 7):
            month = first.month
            parts.append(f'<text x="{x}" y="63" fill="#b7aaa5" font-size="11">{first:%b}</text>')
        for day in days:
            date = dt.date.fromisoformat(day['date'])
            row = day['weekday']
            count = day['contributionCount']
            if date in dates or not isinstance(row, int) or row not in range(7) or row != (date.weekday()+1)%7 or not isinstance(count, int) or count < 0:
                raise ValueError('Invalid or duplicate calendar entry')
            dates.add(date)
            level = LEVELS.index(day['contributionLevel'])
            label = html.escape(f'{date.isoformat()}: {count} contributions')
            parts.append(f'<rect x="{x}" y="{75 + row*18}" width="14" height="14" rx="2" fill="{PALETTE[level]}"><title>{label}</title></rect>')
    for row, name in ((1,'Mon'),(3,'Wed'),(5,'Fri')):
        parts.append(f'<text x="28" y="{86+row*18}" fill="#b7aaa5" font-size="10">{name}</text>')
    parts.append('<text x="36" y="222" fill="#b7aaa5" font-size="12">GitHub calendar · '+min(dates).isoformat()+' to '+max(dates).isoformat()+'</text>')
    parts.append('<text x="866" y="222" fill="#b7aaa5" font-size="11">Less</text>')
    for i, color in enumerate(PALETTE):
        parts.append(f'<rect x="{904+i*18}" y="210" width="14" height="14" rx="2" fill="{color}"/>')
    parts.append('<text x="1001" y="222" fill="#b7aaa5" font-size="11">More</text></g></svg>')
    return '\n'.join(parts)+'\n'

if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('Usage: render_activity.py input.json output.svg')
    result = render(json.loads(pathlib.Path(sys.argv[1]).read_text()))
    pathlib.Path(sys.argv[2]).write_text(result, encoding='utf-8')
