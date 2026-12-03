import random, re
from html import escape
from datetime import datetime, timezone

def random_owned(gs):
    owned=[g for g in gs if g.get('owned')]
    return random.choice(owned) if owned else None
from urllib.parse import urlencode, quote
from collections import Counter
import json
DONE = {"Completed"}
DEVICES = ()
import hashlib as _hashlib
from pathlib import Path as _Path
CSS_VERSION=_hashlib.sha1((_Path(__file__).with_name('style.css')).read_bytes()).hexdigest()[:10]

def e(x): return escape(str(x if x is not None else ''),quote=True)
def a(h,t,cls=''): return f'<a class="{cls}" href="{e(h)}">{e(t)}</a>'
def tag(t): return f'<span class="chip">{e(t)}</span>'
ICONS={'Overview':'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z','My Library':'M4 4h4v16H4z M10 4h4v16h-4z M16 4l4-1 3 16-4 1z','Discover':'M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20 M15 9l-2 4-4 2 2-4z','Universes':'M12 2l10 5v10l-10 5-10-5V7z M2 7l10 5 10-5 M12 12v10','Gaming History':'M3 12a9 9 0 1 1 3 7 M3 5v7h7 M12 7v5l3 2','Wishlist':'M12 21 4 13C-2 7 6 1 12 7c6-6 14 0 8 6z','Settings':'M12 2v4m0 12v4M2 12h4m12 0h4M5 5l3 3m8 8 3 3m0-14-3 3M8 16l-3 3 M12 7a5 5 0 1 0 0 10 5 5 0 0 0 0-10'}
def icon(name): return f'<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="{ICONS[name]}"/></svg>'
NAV={"Overview":"/","My Library":"/library","Discover":"/discover"}

def navlinks(active):
    return ''.join(f'<a href="{url}" {"aria-current=page" if active==url else ""}>{icon(name)}<span>{name}</span></a>' for name,url in NAV.items())

def layout(title,body,active,theme=''):
    current=next((n for n,u in NAV.items() if u==active),'Overview')
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{e(title)} · RetroVault</title><link rel="stylesheet" href="/style.css?v={CSS_VERSION}"></head>'
            f'<body class="{e(theme)}"><a class="skip" href="#main">Skip to content</a>'
            f'<aside class="sidebar"><a class="logo" href="/"><span class="mark" aria-hidden="true">◇</span><span>Retro<span>Vault</span><small>Personal game archive</small></span></a>'
            f'<nav class="nav-desktop" aria-label="Main navigation">{navlinks(active)}</nav>'
            f'<details class="mnav"><summary><span class="menulines" aria-hidden="true"></span>{e(current)}<span class="menumore">All pages</span></summary>'
            f'<nav aria-label="All pages">{navlinks(active)}</nav></details>'
            f'<div class="sidebar-foot"><span class="dot"></span> Synthetic demo</div></aside>'
            f'<main id="main"><div class="topline"><span>The game archive</span><span>Vol. 01 / portable era</span></div>{body}'
            f'<footer>RetroVault / personal game archive</footer></main></body></html>')

def heading(k,title,sub,cls=''): return f'<header class="pagehead {cls}"><div class="eyebrow">{e(k)}</div><h1>{e(title)}</h1><p>{e(sub)}</p></header>'
def href(g): return '/game/'+g['id']

STATE={'Playing':'now','On Hold':'hold','Dropped':'off'}

def state(g):
    s=g['status'] or 'Not Started'
    kind='done' if s in DONE else STATE.get(s,'idle')
    return f'<span class="gstate {kind}"><span class="dot" aria-hidden="true"></span>{e(s)}</span>'

def platform_line(g):
    year=g['edition'] or g['year']
    return e(g['platform'])+' · '+(e(year) if year else 'Year unknown')

def ago(stamp):
    if not stamp: return 'never'
    try: then=datetime.fromisoformat(str(stamp).replace('Z','+00:00'))
    except ValueError: return str(stamp)[:10]
    if then.tzinfo is None: then=then.replace(tzinfo=timezone.utc)
    secs=(datetime.now(timezone.utc)-then).total_seconds()
    if secs<0: secs=0
    if secs<120: return 'just now'
    if secs<3600: return f'{int(secs//60)} min ago'
    if secs<86400: return f'{int(secs//3600)} h ago'
    if secs<86400*2: return 'yesterday'
    if secs<86400*14: return f'{int(secs//86400)} days ago'
    return f'{then.day} {then:%b}'

def art(g,eager=False):
    if g['art']:
        load='fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
        return f'<img src="/art/{e(g["art"])}" alt="" width="300" height="375" {load}>'
    return f'<span class="ph" aria-hidden="true"><i>{e(g["platform"])}</i><b>{e(g["title"])}</b><small>{e(g["edition"] or g["year"] or "Unlabelled")}</small></span>'

def presence(g):
    own='Installed' if g['devices'] else 'Seed ownership' if g['owned'] else 'Missing'
    saved=tag(f"{g['saves']} save" + ('s' if g.get('saves',0)!=1 else '')) if g.get('saves') else ''
    return '<small class="presence">'+tag(own)+''.join(tag(d) for d in DEVICES if d in g['devices'])+saved+'</small>'

def card(g,ownership=False,eager=False):
    own='<span class="gown">Not in library</span>' if ownership and not g['owned'] else ''
    return ('<a class="gcard" href="'+href(g)+'"><span class="gcover">'+art(g,eager)+'</span>'
            '<span class="gtitle">'+e(g['title'])+'</span>'
            '<span class="gmeta"><span>'+platform_line(g)+'</span>'+state(g)+own+'</span></a>')

def grid(gs,list_mode=False,ownership=False,empty='',eager=False,eager_first=0):
    if not gs: return empty or '<p class="empty">No games match this view.</p>'
    return '<div class="grid'+(' list' if list_mode else '')+'">'+''.join(card(g,ownership,eager or i<eager_first) for i,g in enumerate(gs))+'</div>'
def section(title,content,link='',label='View all'): return f'<section class="section"><div class="sectionhead"><h2>{e(title)}</h2>{a(link,label) if link else ""}</div>{content}</section>'

