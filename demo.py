"""Read-only RetroVault shelf with fictional records and original cover art."""
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from views import grid, heading, layout, art, platform_line, state

ROOT = Path(__file__).resolve().parent
GAMES = tuple(dict(id=key, title=title, platform=platform, year=year,
                   edition=None, status=status, owned=owned, art=key+'.svg', color=color)
              for key, title, platform, year, status, owned, color in (
                  ('signal', 'Signal Orchard', 'Pocket Circuit', 1996, 'Playing', True, '#70dfb1'),
                  ('moth', 'Midnight Mothline', 'Pocket Circuit', 1998, 'Not Started', True, '#a9a0ff'),
                  ('relay', 'Amber Relay 77', 'Vector Station', 1994, 'Not Started', True, '#ffad83'),
                  ('tide', 'Glass Tide Atlas', 'Vector Station', 2001, 'Completed', True, '#85c7ff'),
                  ('drift', 'Static Drift Club', 'Vector Station', 1999, 'Not Started', False, '#ff8eae'),
                  ('garden', 'Mooncoil Garden', 'Pocket Circuit', 2002, 'Not Started', False, '#e6dc90')))


def cover(game):
    title, color = escape(game['title']), game['color']
    offset = game['year'] % 11
    lines = ''.join(f'<path d="M0 {y}H300" stroke="#fff" opacity=".1"/>' for y in range(0, 375, 12))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="300" height="375" viewBox="0 0 300 375">'
            f'<rect width="300" height="375" fill="#171525"/>{lines}'
            f'<circle cx="{94+offset*10}" cy="139" r="66" fill="{color}"/>'
            f'<path d="M0 242l70-78 52 58 54-98 124 118v55H0z" fill="#302952"/>'
            f'<path d="M0 267h300M0 283h300M40 302l64-70m156 70-64-70" stroke="{color}" opacity=".6"/>'
            f'<text x="20" y="46" fill="{color}" font-family="monospace" font-size="15">FICTIONAL RELEASE</text>'
            f'<text x="20" y="340" fill="white" font-family="monospace" font-size="20">{title}</text></svg>')


def page(path, query):
    if path in ('/library', '/discover'):
        owned = path == '/library'
        title = 'My Library' if owned else 'Discover'
        term = query.get('q', [''])[0]
        entries = [g for g in GAMES if g['owned'] == owned and term.casefold() in g['title'].casefold()]
        search = f'<form class="filter" action="{path}"><label>Search titles <input type="search" name="q" value="{escape(term)}"></label> <button class="primary">Search</button></form>'
        return layout(title, heading('02 / CATALOG', title, 'Fictional editions from the demo collection.') + search + grid(entries, eager=True), path)
    if path == '/':
        g = GAMES[0]
        hero = ('<section class="spotlight"><div class="spot-body"><p class="kicker">Continue playing · Synthetic demo</p>'
                f'<h1>{escape(g["title"])}</h1><p class="spot-meta">{platform_line(g)} · {state(g)}</p>'
                f'<div class="actions"><a class="button primary" href="/game/{g["id"]}">Open game</a></div></div>'
                f'<div class="spot-plate">{art(g, eager=True)}</div></section>')
        shelves = ''.join(f'<section class="shelf"><div class="shelf-head"><h2>{label}</h2></div>{grid(entries, eager=True)}</section>'
                          for label, entries in (('Next on your shelf', GAMES[1:3]), ('Worth tracking down', GAMES[4:])))
        return layout('Overview', hero + shelves, path)
    for g in GAMES:
        if path == '/game/' + g['id']:
            body = (f'<div class="detail-head"><div class="gcover">{art(g, eager=True)}</div><div>'
                    f'{heading("ARCHIVE ENTRY", g["title"], "A fictional release for the RetroVault demo.")}'
                    f'<p>{platform_line(g)} · {state(g)}</p><a href="/library">Back to the library</a></div></div>')
            return layout(g['title'], body, '/library')
    return None


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        target = urlsplit(self.path)
        path = target.path
        status = 200
        if path == '/style.css':
            data, mime = (ROOT / 'style.css').read_bytes(), 'text/css; charset=utf-8'
        elif artwork := next((g for g in GAMES if path == '/art/' + g['art']), None):
            data, mime = cover(artwork).encode(), 'image/svg+xml'
        else:
            body = page(path, parse_qs(target.query))
            if body is None:
                status, body = 404, 'Not found'
            data, mime = body.encode(), 'text/html; charset=utf-8' if status == 200 else 'text/plain; charset=utf-8'
        self.send_response(status)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Content-Security-Policy', "default-src 'none'; style-src 'self'; img-src 'self'; form-action 'self'; frame-ancestors 'none'")
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.end_headers()
        self.wfile.write(data)


def make_server(port=8765):
    return ThreadingHTTPServer(('127.0.0.1', port), Handler)


if __name__ == '__main__':
    with make_server() as server:
        print('RetroVault demo: http://127.0.0.1:8765', flush=True)
        server.serve_forever()
