import json, tempfile, unittest
from pathlib import Path
from indice import genera, eventi, dividi

F = 'casi-di-studio/persone/a.md'
VALIDA = '''# Alfa, Uno

**Ultima verifica:** 2026-12-01

## Profilo
- Nato a Roma nel 1940. [1]
- Deputato dal 1994, poi senatore. [2] [3]

## Cronologia
| Data | Evento | Stato | Fonti |
|---|---|---|---|
| anni '70 | Primo fatto | ✅ | [1] |
| 1990-05 | Secondo, vedi [[BB]] | ⚖️ | [2] [3] |
| 1991 | Terzo | ✅ ⚖️ | [1] |

## Fonti
1. Senato della Repubblica, "T", 2001-01-01 — https://www.senato.it/x (istituzionale)
2. Il Post, "T", 2001 — https://www.ilpost.it/x
3. Corriere della Sera, "T", 2001 — https://corriere.it/x
'''
RIMANDI = {'AA': 'Alfa, Uno', 'BB': 'Beta, Due'}

def caso(sigla='AA', **k):
    return {'sigla': sigla, 'titolo': sigla + ', Uno', 'verificatoIl': '2026-12-01',
            'file': [{'percorso': F, 'titolo': 'A', 'pubblicatoIl': '2026-12-01'}],
            'tag': {'persone': ['Comune, X']}, 'fili': [], **k}

def filo(**k):
    return {'id': 'f1', 'a': 'caso:BB', 'certezza': 'ipotesi', 'motivo': 'm', 'file': F, **k}

class Indice(unittest.TestCase):
    def radice(self, *casi, crea=True, testo=VALIDA, rimandi=RIMANDI):
        d = Path(tempfile.mkdtemp())
        (d / 'casi').mkdir()
        if rimandi is not None:
            (d / 'casi/rimandi.json').write_text(json.dumps(rimandi))
        if crea:
            (d / F).parent.mkdir(parents=True)
            (d / F).write_text(testo, encoding='utf-8')
        for i, c in enumerate(casi):
            (d / 'casi' / f'{i}.json').write_text(json.dumps(c))
        return d

    def errore(self, parola, *casi, **k):
        with self.assertRaisesRegex(ValueError, parola):
            genera(self.radice(*casi, **k))

    def test_file_mancante(self):
        self.errore('a.md', caso(), crea=False)

    def test_campi_obbligatori(self):
        for campo in ['sigla', 'titolo', 'verificatoIl']:
            self.errore(campo, caso(**{campo: ' '}))

    def test_percorso_fuori(self):
        self.errore('percorso', caso(file=[{'percorso': 'casi-di-studio/../../x.md', 'titolo': 'x'}]))

    def test_foto(self):
        self.errore('foto mancante', caso(foto='casi-di-studio/x.jpg', fotoCredito='c'))
        self.errore('foto non ammessa', caso(foto='casi-di-studio/../x.jpg', fotoCredito='c'))
        self.errore('foto non ammessa', caso(foto='https://x.it/a.jpg', fotoCredito='c'))
        d = self.radice(caso(foto='casi-di-studio/a.jpg'))
        (d / 'casi-di-studio/a.jpg').write_bytes(b'x')
        with self.assertRaisesRegex(ValueError, 'fotoCredito'):
            genera(d)
        (d / 'casi/0.json').write_text(json.dumps(caso(foto='casi-di-studio/a.jpg', fotoCredito='c')))
        self.assertEqual(genera(d)['casi'][0]['foto'], 'casi-di-studio/a.jpg')

    def test_filo_non_valido(self):
        self.errore('certezza', caso(fili=[filo(certezza='forse')]))
        self.errore('motivo', caso(fili=[filo(motivo='')]))

    def test_sigla_doppia_e_json_rotto(self):
        self.errore('doppia', caso(), caso())
        d = self.radice(caso())
        (d / 'casi' / 'z.json').write_text('{')
        with self.assertRaisesRegex(ValueError, 'z.json'):
            genera(d)

    def test_filo_verso_non_pubblicato(self):
        d = self.radice(caso(fili=[filo(), filo(id='f2', a='nodo:persona.x')]))
        self.assertEqual([f['id'] for f in genera(d)['fili']], ['f2'])
        self.assertEqual(len(json.loads((d / 'casi/0.json').read_text())['fili']), 2)

    def test_stesso_file_e_risultato_stabile(self):
        d = self.radice(caso('BB'), caso('AA', fili=[filo()]))
        i = genera(d)
        self.assertEqual([c['sigla'] for c in i['casi']], ['AA', 'BB'])
        self.assertEqual(i['fili'][0]['da'], 'caso:AA')
        self.assertEqual(i['tag']['AA']['persone'], ['Comune, X'])
        self.assertNotIn('fili', i['casi'][0])
        self.assertEqual(i, genera(d))

class Eventi(unittest.TestCase):
    MD = """## 1. Profilo\r
| Data | Evento | Stato |\r
|---|---|---|\r
| 1950 | fuori sezione | ✅ |\r
## 2. Cronologia essenziale\r
| Data | Evento | Stato |\r
|---|---|---|\r
| anni '70 | **Primo** fatto → `casi-di-studio/x.md`, sezione 4 | ✅ |\r
| 1990–1991 | Secondo | ⚖️ (CEDU) |\r
| — | Senza anno | ✅ |\r
## 3. Altro\r
| 1999 | no | ✅ |\r
"""

    def test_estrazione(self):
        l, saltate = eventi(self.MD)
        self.assertEqual(l, [
            {'anno': 1970, 'circa': True, 'data': "anni '70", 'testo': 'Primo fatto', 'stato': '✅'},
            {'anno': 1990, 'circa': False, 'data': '1990–1991', 'testo': 'Secondo', 'stato': '⚖️ (CEDU)'}])
        self.assertEqual(saltate, ['— | Senza anno'])

    def test_senza_cronologia_e_senza_stato(self):
        self.assertEqual(eventi('# x'), ([], []))
        l, saltate = eventi('## Cronologia\n| Data | Evento | Stato |\n|---|---|---|\n| 2001 | x |  |\n')
        self.assertEqual((l, saltate), ([], ['2001 | x']))

    def test_nell_indice(self):
        avvisi = []
        e = genera(Indice.radice(self, caso()), avvisi)['casi'][0]['eventi']
        self.assertEqual([(x['anno'], x['stato'], x['percorso']) for x in e], [(1970, '✅', F), (1990, '⚖️', F), (1991, '✅ ⚖️', F)])
        self.assertEqual(avvisi, [F + ': [[BB]] in attesa (caso non pubblicato)'])
        avvisi = []
        genera(Indice.radice(self, caso(), caso('BB')), avvisi)
        self.assertEqual(avvisi, [])

    def test_dividi(self):
        i = genera(Indice.radice(self, caso()))
        senza, cron = dividi(i)
        self.assertTrue(all('eventi' not in c for c in senza['casi']))
        self.assertEqual(cron, {'versione': 1, 'eventi': {'AA': i['casi'][0]['eventi']}})
        self.assertEqual(senza['tag'], i['tag'])

    def test_quattro_colonne(self):
        l, _ = eventi('## Cronologia\n| Data | Evento | Stato | Fonti |\n|---|---|---|---|\n| 2001 | x | ⚖️ | [1] |\n')
        self.assertEqual(l[0]['stato'], '⚖️')

class Controlli(unittest.TestCase):
    def errore(self, parola, vecchio, nuovo, rimandi=RIMANDI):
        testo = VALIDA.replace(vecchio, nuovo)
        self.assertNotEqual(testo, VALIDA)
        with self.assertRaisesRegex(ValueError, parola):
            genera(Indice.radice(self, caso(), testo=testo, rimandi=rimandi))

    def test_valida_e_rimandi_json_non_e_un_caso(self):
        self.assertEqual(len(genera(Indice.radice(self, caso()))['casi']), 1)

    def test_fonti_vuota_o_non_rimandi(self):
        self.errore('Fonti vuota', "| ✅ | [1] |\n| 1990", "| ✅ |  |\n| 1990")
        self.errore('solo rimandi', "| ✅ | [1] |\n| 1990", "| ✅ | Senato |\n| 1990")

    def test_profilo(self):
        self.errore('Profilo senza', 'nel 1940. [1]', 'nel 1940.')
        self.errore('Profilo senza', 'nel 1940. [1]', 'nel 1940. Poi Milano. [1]')

    def test_rimando_senza_fonte_e_buchi(self):
        self.errore(r'\[4\]', '[2] [3] |', '[2] [4] |')
        self.errore('buchi', '3. Corriere', '4. Corriere')
        self.errore('Fonti', '## Fonti', '## Fonte')

    def test_soglia_b(self):
        self.errore('soglia', '[2] [3] |', '[2] |')
        self.errore('soglia', 'https://corriere.it/x', 'https://ilpost.it/y')

    def test_soglia_ritagli_per_testata(self):
        r = 'https://www.messinaantiusura.it/wp-content/uploads/sites/2/2022/07/'
        stessa = VALIDA.replace('https://www.ilpost.it/x', r + '20120705repa.pdf').replace('https://corriere.it/x', r + '20120706repb.pdf')
        with self.assertRaisesRegex(ValueError, 'soglia'):
            genera(Indice.radice(self, caso(), testo=stessa, rimandi=RIMANDI))
        diverse = stessa.replace('20120706repb', '20120705gdsa')
        genera(Indice.radice(self, caso(), testo=diverse, rimandi=RIMANDI))

    def test_vietati(self):
        self.errore('Wikipedia', 'https://corriere.it/x', 'https://it.wikipedia.org/x')
        self.errore('casi-di-studio/', 'Terzo', 'Terzo `casi-di-studio/a.md`')
        self.errore(r'\[\[ZZ\]\]', 'Terzo', 'Terzo [[ZZ]]')
        self.errore(r'\[\[BB\]\]', 'Terzo', 'Terzo [[BB]]', rimandi=None)
        self.errore('vietat', 'Terzo', 'Terzo nodo')
        self.errore('vietat', 'Terzo', 'scheda-persona')
        self.errore('sezione', '## Fonti', '## Tag\n- x\n\n## Fonti')

    def test_stato(self):
        self.errore('Stato', '| ✅ | [1] |\n| 1990', '| ✅ (Il Giorno) | [1] |\n| 1990')
        self.errore('Stato', '| ✅ | [1] |\n| 1990', '| ok | [1] |\n| 1990')

    def test_rimandi_del_repository(self):
        r = json.loads((Path(__file__).parent.parent / 'casi/rimandi.json').read_text(encoding='utf-8'))
        self.assertEqual(sorted(r), sorted('BER AND CRA RIN MMD DEL PRE TRA IMS GEL MOR LIM CAS OLI BLG SIN AMB'.split()))

if __name__ == '__main__':
    unittest.main()
