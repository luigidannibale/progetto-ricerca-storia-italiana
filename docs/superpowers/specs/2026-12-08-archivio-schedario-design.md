# Archivio come schedario a cassetti — design breve

## Perché
L'elenco a sinistra della pagina Archivio è una lista di link: funziona, ma non ha il carattere del resto del sito (panno, cartelline, fogli). L'utente vuole una "libreria" che regga anche centinaia di casi.

## Approcci considerati
- **A. Scaffale di faldoni** (dorsi verticali su mensole): il più scenografico, ma i titoli in verticale si leggono male e oltre 40–50 casi diventa un muro.
- **B. Schedario a cassetti** (scelto dall'utente dopo la prova a confronto): regge centinaia di casi, titoli leggibili, funziona come fisarmonica su telefono.
- Ibrido (cassetti con faldoni dentro): rimandato, si valuta dopo B.

## Cosa cambia
Solo la colonna sinistra di `#archivio` in `index.html`. A destra (taccuino, scheda, puntina, filo, lettore) nulla cambia.

- Ricerca "Cerca per nome o sigla" in alto, come oggi.
- Sotto, un mobile con 7 cassetti fissi per iniziale del titolo (cognome): A–C, D–F, G–L, M–O, P–R, S–U, V–Z. Le lettere accentate contano come la lettera base.
- Ogni cassetto: targhetta con l'intervallo, maniglia, numero dei casi. Cassetti vuoti visibili ma attenuati (si vede che l'archivio crescerà).
- Un cassetto aperto alla volta; dentro, le cartelline dei casi in ordine di titolo, con la linguetta che porta la sigla.
- Il cassetto aperto è quello del caso scelto; senza caso scelto, il primo non vuoto.
- Con la ricerca attiva si aprono tutti i cassetti che hanno risultati e mostrano solo quelli; nessun risultato: "Nessun caso corrisponde. Cambia la ricerca." (testo di oggi).
- Su telefono il mobile sta sopra il fascicolo; il limite di altezza di oggi (`#elenco` 230px con scorrimento) si toglie, perché i cassetti chiusi sono già compatti.

## Vincoli
- Le cartelline restano link `#archivio-SIGLA`: router, cronologia del browser e link condivisibili non cambiano.
- Accessibilità: cassetti come `<button aria-expanded>`, caso scelto con `aria-current`, focus visibile come nel resto del sito.
- Colori e font del tema esistente; nessuna dipendenza nuova.

## Lasciato al costruttore
- Il raggruppamento va in `Logica` (funzione pura) con un test in `test/logica.test.js`; aggiornare `test/anteprima.py` che usa `#elenco`.
- Dettagli grafici (sfumature del metallo, posizione delle linguette) come nella prova `.superpowers/brainstorm/.../archivio-libreria.html`, variante B.

## Non obiettivi
- Raggruppare per decennio o per tema (possibile dopo, cambiando solo le etichette dei cassetti).
- Lo scaffale di faldoni e l'ibrido.
