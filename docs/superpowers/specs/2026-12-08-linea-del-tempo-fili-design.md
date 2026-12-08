# Linea del tempo a fili — design breve

## Perché
Il progetto studia fatti di casi diversi che si incrociano lungo tutto il periodo (circa 1950–2010). La linea del tempo di oggi (un pallino per evento, al più 8 per anno più "+N") non regge: con 3 casi gli eventi sono già 284, con 50 casi un anno come il 1994 ne avrà centinaia. Serve una vista che resti leggibile e che faccia vedere gli incroci.

## Approcci considerati
- **Istogramma per anno + registro**: scala bene ma mostra quantità, non fatti; scartato dall'utente perché toglie forza allo studio degli incroci.
- **Un filo per caso** (scelto, provato con i dati veri e 47 casi finti): una riga per caso, gli eventi come tacche, un anno scelto attraversa tutti i fili e mostra "nello stesso anno".
- **Zoom decenni/anni/mesi**: troppo codice, scomodo da telefono; scartato.
- Tutti i fili insieme con il filtro (scelto) contro pochi fili scelti a mano: si parte da tutti, perché lo scopo è trovare incroci inattesi.

## Cosa cambia (sezione "Linea del tempo" della scrivania, `index.html`)
- **Fili**: una riga per caso, ordinate per inizio del periodo (campo `periodo`, es. `1936–2023`; aperto `1941–` = fino a oggi; mancante = dal primo all'ultimo evento). Sigla a sinistra nella tinta del caso. Fascia chiara per il periodo; una tacca per evento, spostata nel mese se la data ha il mese; tratteggiata se `circa`. Righe alte con al più 10 casi, basse (16 px) oltre.
- **Anno scelto**: clic in qualunque punto della colonna di un anno; linea rossa verticale; frecce ← → spostano di un anno quando la vista ha il focus. All'apertura: l'anno dell'evento più recente.
- **Registro "nello stesso anno"** sotto i fili: fatti di quell'anno divisi per caso (sezioni apribili, aperte), ordinati per data, con stato e "Apri la scheda" (come oggi).
- **Filtra i casi** (testo su sigla e titolo): sostituisce il menu "Caso" di oggi.
- **Cerca un fatto** (testo sugli eventi): tacche trovate in rosso, le altre sbiadite; nel registro le righe trovate segnate.
- **Striscia "periodo"** sotto i fili: trascinando si sceglie l'intervallo mostrato (almeno 3 anni); "Tutto il periodo" torna all'insieme. Funziona con mouse e dito.
- Su telefono la vista scorre in orizzontale come oggi (larghezza minima).
- Tinte: le 6 di oggi a rotazione per caso (oggi oltre 6 casi diventano tutte uguali).

## Peso dei dati
Gli eventi escono da `indice.json` e vanno in `cronologia.json` (`{versione, eventi: {SIGLA: [...]}}`), scritto da `strumenti/indice.py` e scaricato solo quando si apre la scrivania. `indice.json` resta per archivio e casi.

## Vincoli
- Testi a schermo neutri, in italiano; nessun giudizio.
- Accessibilità: vista con focus e frecce, registro `aria-live`, link reali per "Apri la scheda".
- Nessuna dipendenza nuova.

## Non obiettivi
- Eventi "chiave" e doppioni tra casi: rimandati.
- Lavagna: resta in cantiere.

## Lasciato al costruttore
- Funzioni pure in `Logica` con test (periodo di un caso, limiti del periodo, eventi di un anno per caso); il resto come nella prova `.superpowers/brainstorm/.../linea-fili.html`.
