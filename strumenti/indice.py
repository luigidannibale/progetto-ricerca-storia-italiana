"""Genera indice.json e cronologia.json dai file casi/*.json. Si ferma se trova errori."""
import json, re, sys
from pathlib import Path
from urllib.parse import urlparse

CERTEZZE = ('accertato', 'ipotesi', 'tematico')


def dominio(url):
    # shortcut: i ritagli di messinaantiusura.it contano per testata (sigla nel nome del PDF: repa, gdsb, sica-1 -> rep, gds, sic)
    host = (urlparse(url).hostname or '').removeprefix('www.')
    m = re.search(r'/\d{8}([a-z]{2,4}?)[a-z]?(?:-\d+)?\.pdf$', url)
    return f'{host}/{m[1]}' if host == 'messinaantiusura.it' and m else host

def vuoto(v):
    return not str(v or '').strip()

def celle(r):
    return [x.strip().replace('\\|', '|') for x in re.split(r'(?<!\\)\|', r.strip().strip('|'))]

def tabelle(testo: str):
    """Righe di dati delle tabelle: (sezione in minuscolo, intestazione in minuscolo, celle)."""
    sezione, testa = '', None
    for r in testo.splitlines():
        if r.startswith('## '):
            sezione = r[3:].strip().lower()
        if not r.startswith('|'):
            testa = None
            continue
        c = celle(r)
        if testa is None:
            testa = [x.lower() for x in c]
        elif not all(set(x) <= set('-: ') for x in c):
            yield sezione, testa, c

def eventi(testo: str):
    """Righe delle tabelle "data | evento | stato [| fonti]" nelle sezioni Cronologia. Rende (eventi, righe saltate)."""
    trovati, saltate = [], []
    for sezione, testa, c in tabelle(testo):
        if 'cronologia' not in sezione:
            continue
        i = testa.index('stato') if 'stato' in testa else len(c) - 1
        stato = c[i] if i < len(c) else ''
        anno = re.search(r'(?:19|20)\d\d', c[0])
        decennio = re.search(r"anni ['’](\d)0", c[0])
        if len(c) < 3 or not stato or not (anno or decennio):
            saltate.append(' | '.join(x for x in c[:2]))
            continue
        trovati.append({
            'anno': int(anno[0]) if anno else 1900 + int(decennio[1]) * 10,
            'circa': not anno,
            'data': c[0],
            'testo': re.sub(r'\s*→\s*`.*', '', c[1]).replace('**', ''),
            'stato': stato,
        })
    return trovati, saltate

SEZIONI = {'Profilo', 'Cronologia', 'Processi', 'Governi', 'Fonti', 'Note', 'Bibliografia'}
STATI = {'✅', '⚖', '✅ ⚖'}
VIETATE = re.compile(r'scheda-persona|\bnod[oi]\b|\bmapp[ae]\b|non nasce da un video|non consultat[ao]|versione pubblica'
                     r'|\blegend[ae]\b|stato di lavorazione|visto – da esaminare|esaminato – da approfondire'
                     r'|aperto – in corso|archiviato – tracciato', re.I)

def sezioni(testo):
    blocchi, nome = {}, ''
    for r in testo.splitlines():
        if r.startswith('## '):
            nome = r[3:].strip()
            blocchi.setdefault(nome, [])
        else:
            blocchi.setdefault(nome, []).append(r)
    return blocchi

def controlla(testo: str, rimandi: dict):
    """Errori di formato di una scheda pubblica (.superpowers/formato-scheda.md)."""
    errori, blocchi = [], sezioni(testo)
    errori += [f'sezione non ammessa: {n}' for n in blocchi if n and n not in SEZIONI]
    fonti, numeri = {}, []
    for r in blocchi.get('Fonti', []):
        m = re.match(r'(\d+)\.\s+(.*)', r)
        if not m:
            continue
        n = int(m[1]); numeri.append(n)
        url = re.search(r'https://[^\s)>]+', m[2])
        if not url:
            errori.append(f'fonte {n} senza URL https')
        fonti[n] = ('(istituzionale)' in m[2], dominio(url[0]) if url else '')
    if not numeri:
        errori.append('manca la sezione "## Fonti" con elenco numerato')
    elif numeri != list(range(1, len(numeri) + 1)):
        errori.append(f'numerazione delle Fonti con buchi o fuori ordine: {numeri}')
    fuori = '\n'.join(r for n, b in blocchi.items() if n != 'Fonti' for r in b)
    errori += [f'[{n}] senza voce nelle Fonti' for n in sorted({int(x) for x in re.findall(r'\[(\d+)\](?!\()', fuori)} - set(fonti))]

    def soglia(rif, dove):
        voci = [fonti[int(n)] for n in rif if int(n) in fonti]
        if not any(ist for ist, _ in voci) and len({d for _, d in voci if d}) < 2:
            errori.append(f'{dove}: soglia B non raggiunta (serve una fonte istituzionale o due testate di dominio diverso)')

    for sezione, testa, c in tabelle(testo):
        dove = f'{sezione}, riga "{c[0]}"'
        if 'stato' in testa:
            i = testa.index('stato')
            if (c[i] if i < len(c) else '').replace('\ufe0f', '') not in STATI:
                errori.append(f'{dove}: cella Stato ammessa solo ✅, ⚖️ o "✅ ⚖️"')
        if 'fonti' in testa:
            i = testa.index('fonti')
            v = c[i] if i < len(c) else ''
            if not v:
                errori.append(f'{dove}: colonna Fonti vuota')
            elif not re.fullmatch(r'(\[\d+\]\s*)+', v):
                errori.append(f'{dove}: colonna Fonti con solo rimandi [n]')
            else:
                soglia(re.findall(r'\d+', v), dove)
    for r in blocchi.get('Profilo', []):
        r = re.sub(r'^\s*[-*]\s+', '', r).strip()
        # shortcut: una frase finisce con .!? dopo 3 caratteri di parola e prima di una maiuscola; abbreviazioni lunghe ("Sen. X") danno falsi allarmi
        for frase in filter(None, re.split(r'(?<=\w\w\w[.!?])\s+(?=[A-ZÀ-Ý])', r)):
            m = re.search(r'(?:\[\d+\]\s*)+$', frase)
            if not m:
                errori.append(f'frase del Profilo senza [n]: {frase[:60]}')
            else:
                soglia(re.findall(r'\d+', m[0]), f'profilo, "{frase[:40]}"')
    if 'wikipedia.org' in testo.lower():
        errori.append('URL di Wikipedia (vietato)')
    if 'casi-di-studio/' in testo:
        errori.append('percorso casi-di-studio/ nel testo (usa [[SIGLA]])')
    errori += [f'[[{x}]] non presente in casi/rimandi.json' for x in re.findall(r'\[\[([^\]]*)\]\]', testo) if x not in rimandi]
    errori += [f'espressione vietata: "{x}"' for x in sorted({m[0] for m in VIETATE.finditer(testo)})]
    return errori

def genera(radice: Path, avvisi=None) -> dict:
    radice = Path(radice).resolve()
    errori, casi, testi = [], {}, {}
    try:
        f = radice / 'casi' / 'rimandi.json'
        rimandi = json.loads(f.read_text(encoding='utf-8')) if f.is_file() else {}
        if not isinstance(rimandi, dict):
            raise ValueError('non è un oggetto')
    except ValueError as e:
        errori.append(f'rimandi.json: non leggibile ({e})')
        rimandi = {}
    for p in sorted((radice / 'casi').glob('*.json')):
        if p.name == 'rimandi.json':
            continue
        try:
            c = json.loads(p.read_text(encoding='utf-8'))
            manca = [k for k in ('sigla', 'titolo', 'verificatoIl') if vuoto(c.get(k))]
            if manca:
                errori.append(f'{p.name}: campo obbligatorio vuoto: {", ".join(manca)}')
                continue
            if c['sigla'] in casi:
                errori.append(f'{p.name}: sigla doppia {c["sigla"]}')
            casi[c['sigla']] = c
            if not c.get('file'):
                errori.append(f'{p.name}: nessun file elencato')
            for f in c.get('file', []):
                percorso = str(f.get('percorso', ''))
                intero = (radice / percorso).resolve()
                if not percorso.startswith('casi-di-studio/') or radice / 'casi-di-studio' not in intero.parents:
                    errori.append(f'{p.name}: percorso non ammesso: {percorso}')
                elif not intero.is_file():
                    errori.append(f'{p.name}: file mancante: {percorso}')
                elif percorso not in testi:
                    testi[percorso] = intero.read_text(encoding='utf-8')
                    errori += [f'{percorso}: {e}' for e in controlla(testi[percorso], rimandi)]
            if c.get('foto'):
                foto = str(c['foto'])
                if not re.fullmatch(r'casi-di-studio/[^?#:\\]+\.(jpg|jpeg|png|webp)', foto) or radice / 'casi-di-studio' not in (radice / foto).resolve().parents:
                    errori.append(f'{p.name}: foto non ammessa: {foto}')
                elif not (radice / foto).is_file():
                    errori.append(f'{p.name}: foto mancante: {foto}')
                if vuoto(c.get('fotoCredito')):
                    errori.append(f'{p.name}: foto senza fotoCredito (autore e licenza)')
            for f in c.get('fili', []):
                nome = f'{p.name}, filo {f.get("id")}'
                if f.get('certezza') not in CERTEZZE:
                    errori.append(f'{nome}: certezza sconosciuta')
                for k in ('id', 'a', 'motivo'):
                    if vuoto(f.get(k)):
                        errori.append(f'{nome}: {k} vuoto')
        except (ValueError, TypeError, AttributeError) as e:
            errori.append(f'{p.name}: non leggibile ({e})')
    if errori:
        raise ValueError('\n'.join(errori))
    ordinati = [casi[s] for s in sorted(casi)]
    cronologie = {}
    for c in ordinati:
        cronologie[c['sigla']] = lista = []
        for f in c['file']:
            percorso = f['percorso']
            trovati, saltate = eventi(testi[percorso])
            lista += [{**e, 'percorso': percorso} for e in trovati]
            if avvisi is not None:
                avvisi += [f'{percorso}: riga fuori dalla linea del tempo: {r}' for r in saltate]
                avvisi += [f'{percorso}: [[{x}]] in attesa (caso non pubblicato)'
                           for x in dict.fromkeys(re.findall(r'\[\[([^\]]*)\]\]', testi[percorso])) if x not in casi]
    fili = [
        {**f, 'da': 'caso:' + c['sigla'], 'origine': 'scheda'}
        for c in ordinati for f in c.get('fili', [])
        if not f['a'].startswith('caso:') or f['a'][5:] in casi
    ]
    return {
        'versione': 1,
        'casi': [{**{k: v for k, v in c.items() if k not in ('tag', 'fili')}, 'eventi': cronologie[c['sigla']]} for c in ordinati],
        'tag': {c['sigla']: c.get('tag', {}) for c in ordinati},
        'fili': fili,
    }

def dividi(indice: dict):
    """Toglie gli eventi dall'indice: vanno in cronologia.json, che scarica solo la scrivania."""
    senza = {**indice, 'casi': [{k: v for k, v in c.items() if k != 'eventi'} for c in indice['casi']]}
    return senza, {'versione': 1, 'eventi': {c['sigla']: c['eventi'] for c in indice['casi']}}

if __name__ == '__main__':
    radice = Path(__file__).resolve().parent.parent
    avvisi = []
    try:
        indice = genera(radice, avvisi)
    except ValueError as e:
        sys.exit(f'Indice non generato:\n{e}')
    for nome, dati in zip(('indice.json', 'cronologia.json'), dividi(indice)):
        (radice / nome).write_text(json.dumps(dati, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    for a in avvisi:
        print('Avviso:', a)
    print(f'indice.json: {len(indice["casi"])} casi, {len(indice["fili"])} fili; cronologia.json: {sum(len(c["eventi"]) for c in indice["casi"])} eventi')
