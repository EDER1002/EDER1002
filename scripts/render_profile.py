#!/usr/bin/env python3
"""Render public counts and contribution calendar; never substitute fake data."""
import json
import pathlib
import sys
from render_activity import render

def render_stats(payload):
    if payload.get('errors'):
        raise ValueError('GitHub returned GraphQL errors')
    user = payload['data']['user']
    labels = [('PUBLIC REPOSITORIES', 'repositories'), ('FOLLOWERS','followers'), ('FOLLOWING','following')]
    counts = [user[k]['totalCount'] for _, k in labels]
    if any(type(x) is not int or x < 0 for x in counts):
        raise ValueError('Invalid public counts')
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="155" viewBox="0 0 1200 155" role="img" aria-labelledby="title">', '<title id="title">Public GitHub statistics: '+', '.join(f'{n} {label.lower()}' for (label,_),n in zip(labels,counts))+'</title>', '<rect width="1200" height="155" fill="#0e0e0f"/><g font-family="monospace">', '<rect x="24" y="19" width="10" height="10" fill="#a6242e"/><text x="46" y="30" font-size="17" fill="#ddd7ce">PUBLIC PROFILE / STATISTICS</text>']
    for i,((label,_),n) in enumerate(zip(labels,counts)):
        x=24+i*386
        parts.append(f'<rect x="{x}" y="46" width="372" height="88" fill="none" stroke="#655154"/><text x="{x+15}" y="83" font-size="30" font-weight="bold" fill="#ddd7ce">{n:,}</text><text x="{x+15}" y="115" font-size="14" fill="#b7aaa5">{label}</text>')
    parts.append('</g></svg>')
    return '\n'.join(parts)+'\n'

if __name__ == '__main__':
    if len(sys.argv)!=3: raise SystemExit('Usage: render_profile.py input.json output-directory')
    payload=json.loads(pathlib.Path(sys.argv[1]).read_text())
    out=pathlib.Path(sys.argv[2])
    # Generate both in memory first; failed API response leaves assets unchanged.
    results={'stats.svg':render_stats(payload),'activity.svg':render(payload)}
    for name,svg in results.items():
        tmp=out/(name+'.tmp'); tmp.write_text(svg,encoding='utf-8'); tmp.replace(out/name)
