"""Generate static, standalone profile SVGs. Standard library only."""
import datetime as dt
import json
import math
import os
import sys
import urllib.request
from collections import Counter
from html import escape
from pathlib import Path
from xml.etree import ElementTree as ET

OUT = Path(__file__).resolve().parents[2] / 'assets'
CYAN, GREEN, PURPLE, WHITE, MUTED = '#51e7ff','#59efbc','#a88aff','#f1f6ff','#a0b5d0'
PALETTE = [CYAN, PURPLE, GREEN, '#ffbc77', '#fa85bb', MUTED]
QUERY = """
query($login:String!, $after:String) {
  user(login:$login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date weekday contributionCount } }
      }
    }
    repositories(first:40,after:$after,ownerAffiliations:[OWNER],privacy:PUBLIC,isFork:false) {
      pageInfo { hasNextPage endCursor }
      nodes { stargazerCount languages(first:100,orderBy:{field:SIZE,direction:DESC}) {
        edges { size node { name } }
      } }
    }
  }
}
"""

def fetch():
    owner = os.environ['GITHUB_REPOSITORY_OWNER']
    after = None
    repos = []
    while True:
        data = json.dumps(dict(query=QUERY, variables=dict(login=owner, after=after))).encode()
        req = urllib.request.Request('https://api.github.com/graphql', data, {
            'Authorization': 'Bearer '+os.environ['GH_TOKEN'], 'Content-Type':'application/json',
            'User-Agent':'profile-activity'})
        with urllib.request.urlopen(req, timeout=40) as response:
            result = json.load(response)
        if result.get('errors'):
            raise RuntimeError('GitHub GraphQL error: '+str([e.get('message') for e in result['errors']]))
        user = result['data']['user']
        page = user['repositories']
        repos.extend(page['nodes'])
        if not page['pageInfo']['hasNextPage']:
            break
        after = page['pageInfo']['endCursor']
    return user['contributionsCollection']['contributionCalendar'], repos

def label(x,y,value,size=18,color=MUTED):
    return f'<text x="{x}" y="{y}" font-family="monospace" font-size="{size}" fill="{color}">{escape(str(value))}</text>'

def save(name,h,body):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 {h}" width="1080" height="{h}">'
           f'<title>{name.title()} • GitHub activity</title><rect width="1080" height="{h}" rx="18" fill="#080f20"/>{body}</svg>')
    ET.fromstring(svg)
    (OUT/(name+'.svg')).write_text(svg,encoding='utf-8')

def streaks(days):
    current = best = 0
    for d in days:
        current = current+1 if d['contributionCount'] else 0
        best = max(best,current)
    return current,best

def metrics(cal,repos,days):
    current,best = streaks(days)
    languages = Counter()
    for repo in repos:
        for edge in repo['languages']['edges']:
            languages[edge['node']['name']] += edge['size']
    body = label(32,38,'GITHUB   /   '+days[0]['date']+'  —  '+days[-1]['date'],19,CYAN)
    for i,(title,value) in enumerate([('Contributions',cal['totalContributions']),('Streak / days',current),
            ('Best / days',best),('Public repos',len(repos)),('Stars',sum(r['stargazerCount'] for r in repos))]):
        x=32+i*212
        body+=label(x,96,value,37,WHITE)+label(x,128,title,18)
    body+=label(32,180,'LANGUAGES   /   PUBLIC NON-FORK REPOSITORIES BY BYTES',17,GREEN)
    total=sum(languages.values())
    top=languages.most_common(5)
    if len(languages)>5:
        top.append(('Other',total-sum(v for _,v in top)))
    x=32
    for i,(name,size) in enumerate(top if total else []):
        width=1016*size/total
        body+=f'<rect x="{x:.2f}" y="202" width="{width:.2f}" height="12" fill="{PALETTE[i]}"/>'
        x+=width
        body+=label(32+i%3*343,253+34*(i//3),f'{name[:18]}  {100*size/total:.1f}%',18,PALETTE[i])
    if not total:
        body+=label(32,253,'No public language data')
    save('metrics',316,body)

def draw(cal,repos,mode):
    weeks=cal['weeks']
    cells=[(x,d['weekday'],d) for x,w in enumerate(weeks) for d in w['contributionDays']]
    days=[d for _,_,d in cells]
    if not 360 <= len(days) <= 367 or sum(d['contributionCount'] for d in days)!=cal['totalContributions']:
        raise ValueError('Incomplete contribution calendar')
    peak=max(1,max(d['contributionCount'] for d in days))
    if mode=='snake':
        body=label(32,39,'WEEKLY CONTRIBUTIONS',19,CYAN)+label(824,39,days[-1]['date'],18)
        sums=[sum(d['contributionCount'] for d in w['contributionDays']) for w in weeks]
        dx=990/(len(weeks)-1)
        points=' '.join(f'{43+i*dx:.1f},{154-90*v/max(1,max(sums)):.1f}' for i,v in enumerate(sums))
        body+=f'<polygon points="43,155 {points} 1033,155" fill="#122d48"/><polyline fill="none" stroke="{CYAN}" stroke-width="3" points="{points}"/>'
        body+=label(32,193,'DAILY ACTIVITY   /   BRIGHTER CELLS = MORE CONTRIBUTIONS',16,GREEN)
        route=[]
        for i,j,d in cells:
            x,y=43+i*dx,221+19*j
            n=d['contributionCount']
            color='#1a2941' if not n else ['#155976','#1687a2','#26becb',GREEN][min(3,int(4*math.sqrt(n/peak)))]
            body+=f'<rect x="{x-7:.1f}" y="{y-7}" width="14" height="14" rx="3" fill="{color}"/>'
            if n:
                route.append((i,j if i%2==0 else -j,x,y))
        if len(route)>1:
            path='M'+' L'.join(f'{x:.1f} {y}' for _,_,x,y in sorted(route))
            path+=' V368 H43 Z'
            for i in range(8,-1,-1):
                body+=f'<circle r="{7-i*.45}" fill="{WHITE if not i else PURPLE}" opacity="{1-i*.085}"><animateMotion path="{path}" begin="{-1+i*.065:.3f}s" dur="32s" repeatCount="indefinite"/></circle>'
        save('snake',389,body)
        return
    metrics(cal,repos,days)
    body=label(32,40,'DAILY CONTRIBUTIONS   /   HEIGHT SCALED TO ACTIVITY',18,CYAN)+label(875,40,days[-1]['date'],17)
    for i,j,d in cells:
        n=d['contributionCount']
        x=122+i*16-j*12
        y=145+i*2+j*10
        h=round(88*math.sqrt(n/peak))
        body+=f'<g transform="translate({x} {y})">'
        if n:
            body+=f'<path fill="#28447b" d="M-11 9l14 2v-{h}l-14 -2Z"/><path fill="#197f99" d="M3 11l11 -9v-{h}l-11 9Z"/>'
        body+=f'<path fill="{GREEN if n else "#213251"}" d="M0 {-h}l14 2 -11 9 -14 -2Z"/></g>'
    body+=f'<rect x="-20" y="55" width="12" height="270" fill="{CYAN}" opacity=".14"><animate attributeName="x" values="-20;1080;1080" dur="9s" repeatCount="indefinite"/></rect>'
    save('calendar',344,body)

if __name__=='__main__':
    mode=sys.argv[1]
    if mode not in ('snake','contributions'):
        raise SystemExit('Expected snake or contributions')
    draw(*fetch(),mode)
