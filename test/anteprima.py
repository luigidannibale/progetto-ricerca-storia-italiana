"""Anteprima: sito di prova in una cartella temporanea, a 390 e 1280 px."""
import json, shutil, sys, tempfile, threading, functools
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from playwright.sync_api import sync_playwright
qui = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(qui / 'strumenti'))
from indice import genera
d = Path(tempfile.mkdtemp()); shutil.copy(qui / 'index.html', d)
(d / 'casi').mkdir(); (d / 'casi-di-studio').mkdir()
(d / 'casi-di-studio/a.md').write_text('# Prova\n\n## Cronologia\n\n| Data | Evento | Stato |\n|---|---|---|\n| 1974 | primo <img src=x onerror="window.PWN=1"> | ✅ |\n| anni \'80 | secondo | ⚖️ |\n' + ''.join(f'| 1990-0{i} | fitto {i} | ✅ |\n' for i in range(1,10)) + '\n\n<img src=x onerror="window.PWN=1"> [x](javascript:window.PWN=1)\n\nvedi `casi-di-studio/b.md`\n\n| a | b |\n|---|---|\n| ✅ | testo |\n')
(d / 'casi-di-studio/b.md').write_text('# Seconda\n')
def caso(s, f, fili=()):
    return dict(sigla=s, titolo=s + ' <img src=x onerror="window.PWN=1">', verificatoIl='2026-12-01',
                file=[dict(percorso=f, titolo=s, pubblicatoIl='2026-12-01')], tag={'luoghi': ['Milano'], 'persone': ['Comune, X'], 'temi': ['mafia']}, fili=list(fili))
for c in [caso('DEL', 'casi-di-studio/a.md', [dict(id='f1', a='caso:PRE', certezza='ipotesi', motivo='Motivo di prova', file='casi-di-studio/a.md')]), caso('PRE', 'casi-di-studio/b.md')]:
    (d / f'casi/{c["sigla"]}.json').write_text(json.dumps(c))
(d / 'indice.json').write_text(json.dumps(genera(d)))
class Muto(SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Muto, directory=d))
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{srv.server_port}/'
errori = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    def pagina(w=1280):
        g = b.new_page(viewport={'width': w, 'height': 800}); g.on('pageerror', lambda e: errori.append(str(e)))
        g.route('https://**', lambda r: r.abort()); return g
    for w in (1280, 390):
        g = pagina(w)
        for nome, h in [('archivio', '#archivio-DEL'), ('lavagna', '#lavagna')]:
            g.goto(url + h); g.wait_for_timeout(600); g.screenshot(path=str(qui / f'.superpowers/{nome}-{w}.png'))
            print(nome, w, 'larghezza', g.evaluate('document.querySelector("main").scrollWidth'))
        if w == 1280:
            g.click('[data-arco="0"]', force=True) if False else g.click('[data-nodo="caso:DEL"]')
            print('pannello:', g.inner_text('#pannello').replace('\n', ' | ')[:200])
            g.goto(url + '#archivio-DEL'); g.wait_for_timeout(400); g.click('#lettore a[href^="#file-"]'); g.wait_for_timeout(400)
            print('rimando:', g.inner_text('#lettore')[:20]); print('PWN:', g.evaluate('window.PWN || null'))
    for w in (1280, 390):
        g = pagina(w); g.goto(url); g.wait_for_timeout(600)
        g.screenshot(path=str(qui / f'.superpowers/scrivania-{w}.png'), full_page=True)
        print('scrivania', w, 'larghezza', g.evaluate('document.querySelector("main").scrollWidth'), '|', g.inner_text('#biglietto').replace('\n', ' ')[:60])
        g.click('[data-ev="0"]'); print('punto:', g.inner_text('#biglietto').replace('\n', ' ')[:60])
        g.click('[data-anno="1990"]'); print('anno:', g.locator('#biglietto li').count())
        g.focus('[data-ev="1"]'); g.keyboard.press('Enter'); print('tastiera:', g.inner_text('#biglietto').replace('\n', ' ')[:40])
        g.click('#temi a >> nth=0') if g.locator('#temi a').count() else g.click('#nomi a >> nth=0'); g.wait_for_timeout(400)
        print('nodo:', g.inner_text('#pannello').replace('\n', ' | ')[:80]); print('PWN:', g.evaluate('window.PWN || null'))
        g.goto(url + '#lavagna-%E0%A4'); g.wait_for_timeout(300)
    (d / 'casi-di-studio/a.md').unlink(); g = pagina(); g.goto(url + '#archivio-DEL'); g.wait_for_timeout(500); print('manca:', g.inner_text('#lettore'))
    for testo in (None, '{', '{"casi":1}'):
        (d / 'indice.json').unlink(missing_ok=True)
        if testo: (d / 'indice.json').write_text(testo)
        g = pagina(); g.goto(url); g.wait_for_timeout(500); print('indice', testo, '->', g.inner_text('#avviso'))
    b.close()
srv.shutdown(); print('errori', errori)
