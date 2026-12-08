# Linea del tempo a fili — piano

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** sostituire i pallini della linea del tempo con un filo per caso, anno scelto, registro "nello stesso anno", filtri e finestra sul periodo; spostare gli eventi in `cronologia.json`.

**Architecture:** funzioni pure in `Logica` (testate con node); disegno SVG in `tempo()` di `index.html` sul modello della prova `linea-fili.html`; `strumenti/indice.py` scrive due file.

**Tech Stack:** HTML/CSS/JS in `index.html`, Python 3 per `strumenti/`, `node --test`, `unittest`.

**Spec:** `docs/superpowers/specs/2026-12-08-linea-del-tempo-fili-design.md`

## Global Constraints
- Periodo: `1936–2023` chiuso, `1941–` aperto fino all'anno corrente, assente = primo/ultimo evento.
- Righe alte con ≤ 10 casi, 16 px oltre. Finestra minima 3 anni.
- Testi a schermo: "nello stesso anno", "Filtra i casi", "Cerca un fatto", "Tutto il periodo", "Apri la scheda", "Nessun fatto registrato in questo anno.".

## Review Focus
- Caso senza eventi e senza periodo: niente filo, niente errore.
- Filtro che esclude tutti i casi: messaggio al posto della vista, niente eccezioni.
- `cronologia.json` mancante o rotto: la scrivania dice che la linea del tempo non è disponibile, archivio intatto.
- Anno scelto fuori dalla finestra dopo un trascinamento: torna dentro la finestra.
- Testo degli eventi con `<`/`&`: sempre scappato (prova PWN dell'anteprima).

---

### Task 1: funzioni pure
**Files:** `index.html` (script `logica`), `test/logica.test.js`
**Produces:** `periodoCaso(c, ora) -> [da, a] | null`, `limiti(eventi) -> [decennioInizio, decennioFine]`, `stessoAnno(casi, anno) -> [{caso, eventi}]` (solo casi con eventi quell'anno, eventi per data). Via `pile` (non più usata) e il suo test.
- [ ] Test: `periodoCaso({periodo:'1936–2023'})` → `[1936,2023]`; `'1941–'` con ora 2026 → `[1941,2026]`; senza periodo con eventi 1950/1990 → `[1950,1990]`; senza nulla → `null`. `limiti` di anni 1936 e 2023 → `[1930,2030]`. `stessoAnno` su due casi → solo quello con eventi nell'anno, ordinati per `data`.
- [ ] FAIL, implementa, PASS.

### Task 2: vista a fili
**Files:** `index.html` (markup sezione `.tempo`, CSS, `tempo()` e gestori, `tinta`), `test/anteprima.py`
- [ ] Markup: comandi (Filtra i casi, Cerca un fatto, Tutto il periodo, contatore), `svg#tav` (focus, frecce), `svg#pan`, `#registro` `aria-live`. Via `#filtroCaso`, pallini, `biglietto`.
- [ ] `tinta`: TINTE a rotazione per indice di sigla ordinata.
- [ ] Anteprima: clic `[data-anno="1990"]` → registro con "1990"; focus su `#tav` + ArrowRight → "1991"; filtro che esclude tutto → messaggio.

### Task 3: `cronologia.json`
**Files:** `strumenti/indice.py`, `strumenti/test_indice.py`, `index.html`, `test/anteprima.py`
**Produces:** `dividi(indice) -> (indice_senza_eventi, {'versione':1,'eventi':{SIGLA:[...]}})`.
- [ ] Test `dividi`: nessun caso conserva `eventi`; `eventi['AA']` uguale a quelli di prima.
- [ ] `__main__` scrive i due file; la scrivania scarica `cronologia.json` alla prima apertura e attacca gli eventi ai casi.
- [ ] Controlli di CLAUDE.md, commit su `develop`.
