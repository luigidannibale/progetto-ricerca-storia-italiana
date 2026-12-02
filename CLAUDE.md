# Progetto ricerca storia italiana — istruzioni per Claude Code

Sito statico (GitHub Pages da `main`) con le schede pubbliche dei casi. Si lavora su `develop`; `main` solo dopo l'ok dell'utente.

## Regole
- Formato e soglia di verifica: `docs/formato-scheda.md` (vincolante).
- Sorgenti di ricerca: cartella `sorgenti/` (NON versionata: contiene nodi aperti e ipotesi; non va mai committata).
- Lingua italiana, tono neutro, nessun giudizio. Prescrizione, amnistia, archiviazione ≠ assoluzione. Berlusconi non fu imputato nel processo Dell'Utri.
- Ogni link citato va aperto e letto; conta solo se conferma la voce. Wikipedia mai. Voce sotto soglia: nuova ricerca, poi esclusione.
- Non inventare fonti, numeri o citazioni. Date discordanti: pubblicare solo ciò su cui le fonti concordano (es. solo anno).
- Da confermare con l'utente: testo integrale di sentenze su siti terzi (eius.it, PDF di giornali) contato come istituzionale.

## Procedimento per un file
1. Leggi la sorgente in `sorgenti/` e `docs/formato-scheda.md`.
2. Elenca le affermazioni di fatto; verifica con WebFetch/WebSearch (soglia B).
3. Scrivi la pagina pubblica in `casi-di-studio/<caso>/<file>.md` e aggiungila a `file[]` in `casi/<SIGLA>.json` (percorso, titolo, pubblicatoIl "").
4. Scrivi il rapporto in `sorgenti/rapporti/<file>.md` (non versionato) con voci tenute, link illeggibili, fonti nuove, dubbi. Le voci escluse vanno in `sorgenti/non-verificati/<file>.md`, sezione "## Eventi non verificati": per ognuna motivo, fonti provate, data dell'ultima ricerca. Quando una voce supera la soglia, passa nella pagina pubblica e si toglie da lì. Mai nelle pagine pubbliche (il repo è pubblico).
5. Controlli: `python3 strumenti/indice.py` (deve chiudere senza errori), `node --test test/logica.test.js`, `python3 -m unittest discover -s strumenti`, `python3 test/anteprima.py`.
6. Commit su `develop`, push. L'utente approva prima di `main`.

## Lavoro in corso: caso BER (Silvio Berlusconi)
Fatta: `casi-di-studio/berlusconi/berlusconi-silvio.md` (pagina principale).
Da fare, una pagina per riga (sorgente da scaricare dal Project "Storia Italiana Recente" in `sorgenti/`):

| Pagina pubblica | Sorgente |
|---|---|
| `casi-di-studio/berlusconi/01-giovinezza-1936-1961.md` | `01-giovinezza-1936-1961.md` (molti aneddoti 🗣️: restano fuori se non verificati) |
| `casi-di-studio/berlusconi/02-mattone-1961-1978.md` | `02-mattone-1961-1978.md` |
| `casi-di-studio/berlusconi/03-televisione-1978-1990.md` | `03-televisione-1978-1990.md` |
| `casi-di-studio/berlusconi/04-editoria-mammi-1988-1993.md` | `04-editoria-mammi-1988-1993.md` |
| `casi-di-studio/berlusconi/05-carriera-politica-1994-2023.md` | `05-carriera-politica-1994-2023.md` + `06-video-fonti-verifica.md` (06 corregge 05 per il 2013–2022) |
| `casi-di-studio/berlusconi/governi-e-leggi.md` | `governi-e-leggi.md` (molte leggi senza numero verificato: Normattiva) |

Note: il record di durata del governo II è superato (Il Post, 4/9/2026, governo Meloni). Le 12 divergenze sono elencate in `00-scheda-caso.md` §4c. I file si possono fare in parallelo (un agente per file); `casi/BER.json` lo aggiorna una sola sessione alla fine.

## Aperti
- Rimandi `[[SIGLA]]` verso casi non pubblicati mostrano il nome due volte se scritti come "Nome ([[SIGLA]])": scrivere `[[SIGLA]]` al posto del nome, oppure attendere la sintassi `[[SIGLA|testo]]` (da decidere).
