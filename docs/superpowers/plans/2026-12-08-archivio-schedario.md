# Archivio come schedario a cassetti — piano

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** sostituire l'elenco a sinistra di `#archivio` con uno schedario a 7 cassetti per iniziale del titolo.

**Architecture:** una funzione pura `Logica.cassetti(casi)` raggruppa; `elenco()` in `index.html` disegna i cassetti; le cartelline restano link `#archivio-SIGLA`, quindi il router non cambia.

**Tech Stack:** HTML/CSS/JS in un solo file (`index.html`), test con `node --test`.

**Spec:** `docs/superpowers/specs/2026-12-08-archivio-schedario-design.md`

## Global Constraints
- Etichette esatte: `A–C`, `D–F`, `G–L`, `M–O`, `P–R`, `S–U`, `V–Z` (trattino lungo `–`).
- Testi esistenti invariati: "Nessun caso corrisponde. Cambia la ricerca.", "Nessun caso pubblicato.".
- Solo colori e font del tema; nessuna dipendenza.

## Review Focus
- Titolo con iniziale accentata (`Ž`, `É`): va nel cassetto della lettera base.
- Titolo che non inizia con una lettera (o mancante): non deve sparire; va nell'ultimo cassetto.
- Ricerca senza risultati: messaggio, nessun cassetto aperto.
- Clic su un cassetto: il focus resta sul suo pulsante (tastiera).
- Apertura da link `#archivio-SIGLA`: si apre il cassetto di quel caso, anche se prima ne era aperto un altro.

---

### Task 1: raggruppamento

**Files:** Modify `index.html` (script `logica`), Test `test/logica.test.js`

**Interfaces:** Produces `Logica.cassetti(casi) -> [{etichetta:string, casi:caso[]}]`, sempre 7 voci nell'ordine sopra, casi ordinati per titolo.

- [ ] Test `cassetti`: con `Abate, Uno`, `Berlusconi, Silvio`, `Dell'Utri, Marcello`, `Žižek, Ana`, `123`:
  etichette = le 7; `A–C` = `AA,BER`; `D–F` = `DEL`; `V–Z` = `N,ZZ`; somma dei casi = 5.
- [ ] `node --test test/logica.test.js` → FAIL (`cassetti` non definita).
- [ ] Implementa con `normalizza(titolo)[0]`; fuori da ogni intervallo → ultimo cassetto.
- [ ] Test → PASS.

### Task 2: disegno e interazione

**Files:** Modify `index.html` (CSS, markup `#elenco`, `elenco()`, `disegna()`), `test/anteprima.py`

**Interfaces:** Consumes `Logica.cassetti`.

- [ ] `#elenco` da `<ul>` a `<div>`; CSS cassetto/targa/maniglia/conta/dentro/scheda come nella prova B; via `#elenco{max-height:230px}` su telefono.
- [ ] `elenco()`: cassetto aperto = scelto a mano (`aperto`), altrimenti quello del caso corrente, altrimenti il primo non vuoto; con ricerca attiva, aperti tutti quelli con risultati. Cassetti vuoti con classe `vuoto`. Pulsante `aria-expanded`; cartellina `aria-current` sul caso scelto.
- [ ] Clic su cassetto: apre/chiude, ridisegna, rimette il focus sul pulsante. `disegna()` azzera `aperto` quando arriva `#archivio-SIGLA`.
- [ ] `anteprima.py`: verifica che su `#archivio-DEL` il cassetto `D–F` sia aperto e la cartellina DEL abbia `aria-current`.
- [ ] Controlli di CLAUDE.md; commit su `develop`.
