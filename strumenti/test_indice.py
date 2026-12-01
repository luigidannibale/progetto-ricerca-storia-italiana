import json, tempfile, unittest
from pathlib import Path
from indice import genera

F = 'casi-di-studio/persone/a.md'

def caso(sigla='AA', **k):
    return {'sigla': sigla, 'titolo': sigla + ', Uno', 'verificatoIl': '2026-12-01',
            'file': [{'percorso': F, 'titolo': 'A', 'pubblicatoIl': '2026-12-01'}],
            'tag': {'persone': ['Comune, X']}, 'fili': [], **k}

def filo(**k):
    return {'id': 'f1', 'a': 'caso:BB', 'certezza': 'ipotesi', 'motivo': 'm', 'file': F, **k}

class Indice(unittest.TestCase):
    def radice(self, *casi, crea=True):
        d = Path(tempfile.mkdtemp())
        (d / 'casi').mkdir()
        if crea:
            (d / F).parent.mkdir(parents=True)
            (d / F).write_text('x')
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

if __name__ == '__main__':
    unittest.main()
