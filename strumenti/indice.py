"""Genera indice.json dai file casi/*.json. Si ferma se trova errori."""
import json, sys
from pathlib import Path

CERTEZZE = ('accertato', 'ipotesi', 'tematico')

def vuoto(v):
    return not str(v or '').strip()

def genera(radice: Path) -> dict:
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
    fili = [
        {**f, 'da': 'caso:' + c['sigla'], 'origine': 'scheda'}
        for c in ordinati for f in c.get('fili', [])
        if not f['a'].startswith('caso:') or f['a'][5:] in casi
    ]
    return {
        'versione': 1,
        'casi': [{k: v for k, v in c.items() if k not in ('tag', 'fili')} for c in ordinati],
        'tag': {c['sigla']: c.get('tag', {}) for c in ordinati},
        'fili': fili,
    }

if __name__ == '__main__':
    radice = Path(__file__).resolve().parent.parent
    try:
        indice = genera(radice)
    except ValueError as e:
        sys.exit(f'Indice non generato:\n{e}')
    (radice / 'indice.json').write_text(json.dumps(indice, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'indice.json: {len(indice["casi"])} casi, {len(indice["fili"])} fili')
