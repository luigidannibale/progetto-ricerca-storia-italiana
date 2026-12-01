"""Genera indice.json dai file casi/*.json. Si ferma se trova errori."""
import json, re, sys
from pathlib import Path

CERTEZZE = ('accertato', 'ipotesi', 'tematico')

def vuoto(v):
    return not str(v or '').strip()

def eventi(testo: str):
    """Righe delle tabelle "data | evento | stato" nelle sezioni Cronologia. Rende (eventi, righe saltate)."""
    trovati, saltate, dentro, tabella = [], [], False, False
    for r in testo.splitlines():
        if r.startswith('## '):
            dentro = 'cronologia' in r.lower()
        if not dentro or not r.startswith('|'):
            tabella = False
            continue
        if not tabella:  # intestazione
            tabella = True
            continue
        c = [x.strip().replace('\\|', '|') for x in re.split(r'(?<!\\)\|', r.strip().strip('|'))]
        if all(set(x) <= set('-: ') for x in c):
            continue
        anno = re.search(r'(?:19|20)\d\d', c[0])
        decennio = re.search(r"anni ['’](\d)0", c[0])
        if len(c) < 3 or not c[-1] or not (anno or decennio):
            saltate.append(' | '.join(x for x in c[:2]))
            continue
        trovati.append({
            'anno': int(anno[0]) if anno else 1900 + int(decennio[1]) * 10,
            'circa': not anno,
            'data': c[0],
            'testo': re.sub(r'\s*→\s*`.*', '', c[1]).replace('**', ''),
            'stato': c[-1],
        })
    return trovati, saltate

def genera(radice: Path, avvisi=None) -> dict:
    radice = Path(radice).resolve()
    errori, casi = [], {}
    for p in sorted((radice / 'casi').glob('*.json')):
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
            trovati, saltate = eventi((radice / percorso).read_text(encoding='utf-8'))
            lista += [{**e, 'percorso': percorso} for e in trovati]
            if avvisi is not None:
                avvisi += [f'{percorso}: riga fuori dalla linea del tempo: {r}' for r in saltate]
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

if __name__ == '__main__':
    radice = Path(__file__).resolve().parent.parent
    avvisi = []
    try:
        indice = genera(radice, avvisi)
    except ValueError as e:
        sys.exit(f'Indice non generato:\n{e}')
    (radice / 'indice.json').write_text(json.dumps(indice, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    for a in avvisi:
        print('Avviso:', a)
    print(f'indice.json: {len(indice["casi"])} casi, {len(indice["fili"])} fili')
