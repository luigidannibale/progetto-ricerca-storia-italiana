# Formato della scheda pubblica (vincolante per tutti gli agenti)

File: `casi-di-studio/persone/<nome>.md` (persone) o `casi-di-studio/<caso>/<file>.md`. UTF-8, a capo LF.

```
# Cognome, Nome

**Ultima verifica:** AAAA-MM-GG

## Profilo
- Frase di fatto. [1] [4]

## Cronologia
| Data | Evento | Stato | Fonti |
|---|---|---|---|
| 1994-05-10 | Nominato ministro della Difesa | ✅ | [1] |

## Processi
| Procedimento | Esito | Stato | Fonti |
|---|---|---|---|

## Fonti
1. Senato della Repubblica, "Titolo", AAAA-MM-GG — https://… (istituzionale)
2. Il Post, "Titolo", AAAA-MM-GG — https://…
```

Regole
- Colonna Stato: solo `✅`, `⚖️` oppure `✅ ⚖️`. Niente testo nella cella.
- Colonna Fonti e fine di ogni frase del Profilo: rimandi `[n]` separati da spazio; n esiste nella sezione Fonti.
- Fonti: elenco numerato 1..N senza buchi, una per riga, con URL https. "(istituzionale)" solo per Parlamento, ministeri e DIA, testo di sentenze/decreti (anche se ospitato su siti terzi, es. eius.it, Diritto Penale Contemporaneo), corti, Gazzetta Ufficiale, archivi pubblici.
- Soglia B: ogni riga/frase ha almeno una fonte istituzionale oppure due testate giornalistiche diverse (dominio diverso). Wikipedia vietata.
- Rimandi ad altri casi: `[[SIGLA]]` (es. `[[BER]]`). Mai percorsi `casi-di-studio/…` nel testo.
- Vietati: "scheda-persona", "nodo", "mappa", "non nasce da un video", "non consultata", "Versione pubblica", stato di lavorazione, legenda, sezione Tag, bibliografia non letta. Sezioni facoltative oltre a quelle sopra: "## Governi" (tabella con Stato e Fonti come ultime due colonne), "## Note" (fatti con fonti) e "## Bibliografia" (solo opere effettivamente consultate).
- Date: AAAA-MM-GG, AAAA-MM o AAAA; approssimate come "anni '70".

`casi/SIGLA.json` (formato già esistente): sigla, titolo, alias[], periodo, pubblicatoIl, verificatoIl, file[{percorso,titolo,pubblicatoIl}], tag{persone,organizzazioni,luoghi,eventi,temi}, fili[] (solo certezza "accertato").

Sigle note per i rimandi: BER Berlusconi, Silvio · AND Andreotti, Giulio · CRA Craxi, Bettino · RIN Riina, Salvatore · MMD Messina Denaro, Matteo · DEL Dell'Utri, Marcello · PRE Previti, Cesare · TRA Trattativa Stato-mafia · IMS IMI-SIR e SME · GEL Gelli, Licio · MOR Moro, Aldo · LIM Lima, Salvo · CAS Casati Stampa, delitto e eredità · OLI Olivetti, Adriano · BLG Berlinguer, Enrico · SIN Sindona, Michele · AMB Ambrosoli, Giorgio.
