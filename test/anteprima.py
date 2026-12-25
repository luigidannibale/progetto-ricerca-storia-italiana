"""Anteprima: sito di prova in una cartella temporanea, a 390 e 1280 px."""
import json, os, shutil, sys, tempfile, threading, functools
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from playwright.sync_api import sync_playwright
qui = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(qui / 'strumenti'))
from indice import genera, dividi
d = Path(tempfile.mkdtemp()); shutil.copy(qui / 'index.html', d); shutil.copy(qui / 'favicon.svg', d)
(d / 'casi').mkdir(); (d / 'casi-di-studio').mkdir(); shutil.copy(qui / 'casi/rimandi.json', d / 'casi')
FONTI = '\n## Fonti\n1. Senato della Repubblica, "Atto", 2001 — https://www.senato.it/x (istituzionale)\n2. Il Post, "Articolo", 2001 — https://www.ilpost.it/x\n3. Corriere della Sera, "Articolo con un titolo molto lungo per provare lo spazio", 2001 — https://www.corriere.it/un/indirizzo/molto/lungo/senza/spazi/per/provare/lo/scorrimento/orizzontale\n'
(d / 'casi-di-studio/a.md').write_text('# Prova\n\n**Ultima verifica:** 2026-12-01\n\n## Profilo\n- Frase di prova <img src=x onerror="window.PWN=1">. [1]\n- Collegata a [[PRE]] e a [[MOR]]. [2] [3]\n\n## Cronologia\n| Data | Evento | Stato | Fonti |\n|---|---|---|---|\n| 1974 | primo <img src=x onerror="window.PWN=1"> | ✅ | [1] |\n| anni \'80 | secondo | ⚖️ | [2] [3] |\n' + ''.join(f'| 1990-0{i} | fitto {i} | ✅ ⚖️ | [1] |\n' for i in range(1,10)) + '\n## Note\n<img src=x onerror="window.PWN=1"> [x](javascript:window.PWN=1)\n' + FONTI, encoding='utf-8')
(d / 'casi-di-studio/b.md').write_text('# Seconda\n\n## Profilo\n- Fatto. [1]\n' + FONTI, encoding='utf-8')
def caso(s, f, fili=()):
    return dict(sigla=s, titolo=s + ' <img src=x onerror="window.PWN=1">', verificatoIl='2026-12-01',
                file=[dict(percorso=f, titolo=s, pubblicatoIl='2026-12-01')], tag={'luoghi': ['Milano'], 'persone': ['Comune, X'], 'temi': ['mafia']}, fili=list(fili))
for c in [caso('DEL', 'casi-di-studio/a.md', [dict(id='f1', a='caso:PRE', certezza='ipotesi', motivo='Motivo di prova', file='casi-di-studio/a.md')]), caso('PRE', 'casi-di-studio/b.md')]:
    (d / f'casi/{c["sigla"]}.json').write_text(json.dumps(c))
for nome, x in zip(('indice.json', 'cronologia.json'), dividi(genera(d))): (d / nome).write_text(json.dumps(x))
class Muto(SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Muto, directory=d))
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{srv.server_port}/'
errori, falliti = [], []
def verifica(nome, ok):
    print('ok ' if ok else 'NO ', nome)
    if not ok: falliti.append(nome)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=next(filter(os.path.exists, ['/usr/bin/google-chrome']), None))
    def pagina(w=1280):
        g = b.new_page(viewport={'width': w, 'height': 800}); g.on('pageerror', lambda e: errori.append(str(e)))
        g.route('https://**', lambda r: r.abort()); return g
    for w in (1280, 390):
        g = pagina(w)
        for nome, h in [('archivio', '#archivio-DEL'), ('lavagna', '#lavagna')]:
            g.goto(url + h); g.wait_for_timeout(600); g.screenshot(path=str(qui / f'.superpowers/{nome}-{w}.png'))
            print(nome, w, 'larghezza', g.evaluate('document.querySelector("main").scrollWidth'))
        verifica(f'lavagna in cantiere {w}', g.locator('.cantiere').is_visible() and g.locator('#tela').is_hidden() and 'Lavori in corso' in g.inner_text('#lavagna'))
        g.goto(url + '#archivio-DEL'); g.wait_for_timeout(500)
        ic = g.locator('#lettore .icona').first; ic.focus()
        verifica(f'icone {w}', ic.get_attribute('tabindex') == '0' and ic.get_attribute('title') == ic.get_attribute('aria-label') == 'Confermato da fonti verificate'
                 and g.evaluate('getComputedStyle(document.activeElement, "::after").content').strip('"') == 'Confermato da fonti verificate'
                 and g.locator('#lettore .icona[aria-label="Esito giudiziario"]').count() > 0 and 'stato' in g.locator('#lettore td.stato').first.get_attribute('class'))
        g.screenshot(path=str(qui / f'.superpowers/agenti/A1-scheda-{w}.png'))
        g.click('#lettore td a[data-fonte="3"]'); g.wait_for_timeout(500)
        verifica(f'clic [3] {w}', g.evaluate('location.hash') == '#archivio-DEL' and g.evaluate('document.activeElement.id') == 'fonte-3'
                 and g.locator('#fonte-3').is_visible() and not g.locator('#archivio').is_hidden() and g.evaluate('(r=>r.top>=0&&r.bottom<=innerHeight)(document.getElementById("fonte-3").getBoundingClientRect())'))
        g.screenshot(path=str(qui / f'.superpowers/agenti/A1-fonte-{w}.png'))
        verifica(f'schedario {w}', g.locator('#elenco [aria-expanded="true"]').all_inner_texts() == [g.locator('[data-cassetto="D–F"]').inner_text()]
                 and g.locator('#elenco .scheda[aria-current]').get_attribute('href') == '#archivio-DEL' and g.locator('#elenco .cassetto').count() == 7)
        verifica(f'non pubblicata {w}', 'Moro, Aldo (non ancora pubblicata)' in g.inner_text('#lettore'))
        verifica(f'larghezza {w}', g.evaluate('document.documentElement.scrollWidth<=innerWidth && document.querySelector("main").scrollWidth<=document.querySelector("main").clientWidth'))
        verifica(f'legenda tolta {w}', 'Legenda' not in g.inner_text('body') and g.locator('#comandi').inner_text().count('tematico') >= 2)
        g.click('#lettore a[href="#archivio-PRE"]'); g.wait_for_timeout(500)
        verifica(f'pubblicata {w}', g.evaluate('location.hash') == '#archivio-PRE' and 'Seconda' in g.inner_text('#lettore'))
        g.click('#fascicolo .graffetta'); g.wait_for_timeout(300)
        verifica(f'chiudi fascicolo {w}', g.evaluate('location.hash') == '#archivio' and g.locator('#lettore').is_hidden() and g.locator('#elenco .scheda[aria-current]').count() == 0)
        verifica(f'favicon {w}', g.evaluate('fetch(document.querySelector("link[rel=icon]").href).then(r=>r.ok)'))
        verifica(f'PWN {w}', g.evaluate('window.PWN || null') is None)
    for w in (1280, 390):
        g = pagina(w); g.goto(url); g.wait_for_timeout(600)
        g.screenshot(path=str(qui / f'.superpowers/scrivania-{w}.png'), full_page=True)
        print('scrivania', w, 'larghezza', g.evaluate('document.querySelector("main").scrollWidth'), '|', g.inner_text('#registro').replace('\n', ' ')[:60])
        g.click('[data-anno="1990"]', force=True); verifica(f'anno 1990 {w}', g.inner_text('#registro h3').startswith('1990') and g.locator('#registro li').count() == 9)
        g.focus('#tav'); g.keyboard.press('ArrowRight'); verifica(f'tastiera {w}', g.inner_text('#registro h3').startswith('1991'))
        g.fill('#fFatti', 'fitto'); verifica(f'cerca un fatto {w}', 'in 9 fatti' in g.inner_text('#legendaTempo')); g.fill('#fFatti', '')
        g.fill('#fCasi', 'zzz'); verifica(f'filtro vuoto {w}', g.locator('#linea').is_hidden() and 'Nessun caso corrisponde' in g.inner_text('#registro')); g.fill('#fCasi', '')
        verifica(f'niente mini lavagna {w}', g.locator('#mini').count() == 0 and g.locator('#nomi a, #temi a').count() == 0); print('PWN:', g.evaluate('window.PWN || null'))
        g.goto(url + '#lavagna-%E0%A4'); g.wait_for_timeout(300)
    (d / 'casi/rimandi.json').unlink(); g = pagina(); g.goto(url + '#archivio-DEL'); g.wait_for_timeout(500)
    verifica('senza rimandi.json', 'MOR (non ancora pubblicata)' in g.inner_text('#lettore') and g.inner_text('#lettore a[href="#archivio-PRE"]') == 'PRE')
    (d / 'casi-di-studio/a.md').unlink(); g = pagina(); g.goto(url + '#archivio-DEL'); g.wait_for_timeout(500); print('manca:', g.inner_text('#lettore'))
    for testo in (None, '{', '{"casi":1}'):
        (d / 'indice.json').unlink(missing_ok=True)
        if testo: (d / 'indice.json').write_text(testo)
        g = pagina(); g.goto(url); g.wait_for_timeout(500); print('indice', testo, '->', g.inner_text('#avviso'))
    b.close()
srv.shutdown(); print('errori', errori)
sys.exit(1 if errori or falliti else 0)
