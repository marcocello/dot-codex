# Research, technical documentation and assessments

All examples are fictional. Use the relevant section only. The page numbers refer to the profile, not to the underlying papers.

## Scientific papers and proposals

Profile pp. 2–4 and 10. Identify the question being answered by this part of the paper. In an introduction, show the smallest situation in which the problem arises and give the definition when the reader needs it. In a methods section, make clear what stays fixed, what changes and which ambiguity that choice removes. In results, bound the comparison by the conditions tested. If an effect is absent, give a mechanism only if the experiment supports it. In a proposal, distinguish what is known from what the proposed experiment could establish.

For quantitative claims, preserve the unit, statistic, measured event, baseline and time window. A percentile alone does not identify what was timed. If the source says only “p95”, keep that label and flag the missing definition separately when material. Never silently turn it into end-to-end response time.

In a proof, keep necessary and sufficient conditions distinct. Say which assumption permits reuse of the argument in another case. Do not generalize an example into a theorem. Follow the venue’s conventions for voice and notation. Academic phrases common across coauthors have little value as markers of Marco’s voice.

### IT · Introduzione di un modello

> Si considerino due richieste che arrivano allo stesso nodo a pochi istanti di distanza. Accettando la seconda, il nodo deve continuare a garantire il tempo di risposta previsto per la prima. Chiameremo ammissibili le configurazioni per le quali il vincolo è rispettato per entrambe le richieste.

Il lettore incontra il vincolo prima del termine che lo definisce.

### EN · Risultati di un esperimento

> With two replicas, the service handled 160 concurrent requests at the same median response time observed with 100 requests on a single replica. The experiment lasted five minutes. Whether the service can sustain this load over a full working day remains open.

Il confronto mantiene ferma la metrica e circoscrive il risultato alla durata della prova.

### IT · Limite del metodo

> Per alcuni valori iniziali l’algoritmo converge a soluzioni diverse. Abbiamo quindi ripetuto l’ottimizzazione a partire da ciascuno dei punti indicati in figura. Il valore riportato in tabella è il minimo ottenuto nelle prove eseguite.

La difficoltà spiega la scelta sperimentale. Il minimo osservato resta distinto dall’ottimo globale.

### EN · Proposta di ricerca

> How much of the delay comes from waiting for the next transmission window? We propose to replay the same traffic trace with progressively shorter intervals between windows. If the delay changes very little, we will examine how long packets spend in the local queue.

La domanda suggerisce sia la variabile da modificare sia il significato di un risultato inatteso.

## Technical explanations

Profile pp. 1–3 and 5. Follow one action through the system. Separate who does the work, where it runs and when the result becomes visible. Use the reader’s last observable action to decide where the explanation ends. For an expert, preserve exact component names. For a general reader, translate the mechanism into something they can observe.

When a design has a clear benefit, let the reader see why it works before showing the condition that limits it. A reversal can help if the mechanism really changes direction. For a procedure, provide the steps and an observable check. Avoid detours into architecture when the request is simply how to complete the task.

### IT · Dalla misura all’esperienza

> L’importazione delle 12.000 righe ha richiesto 18 secondi. A quel punto i dati erano nel database. Per trovarli dalla schermata di ricerca occorre però che siano anche nell’indice. Nella prova abbiamo fermato il cronometro alla scrittura dell’ultima riga.

La frase riprende ciò che è già avvenuto e mostra perché chi usa il prodotto potrebbe dover aspettare ancora.

### EN · Responsabilità e posizione fisica

> The controller decides which station should receive the update. The file itself stays on the site server. When the station reconnects, it downloads the file from that server, so the transfer can finish even if the link to headquarters drops after the decision.

Seguire un singolo file chiarisce dove avviene il trasferimento e quale collegamento serve.

### IT · La stessa azione in direzione inversa

> Prima era il gestionale a chiedere al magazzino, ogni dieci minuti, se fosse arrivato un ordine. Ora è il magazzino ad avvisare il gestionale appena lo riceve. Per capire dove si è fermato un ordine conviene quindi partire dall’avviso che il magazzino ha inviato.

I due soggetti si scambiano di posto. La conseguenza per chi deve cercare l’errore rende utile il confronto.

### EN · Istruzione per chi usa il prodotto

> Open the exported file and search for the last order you entered yesterday. If you see the order number but the amount is blank, check whether you exported the order before the invoice was issued.

Il controllo riproduce un gesto reale. La causa resta da verificare.

## Assessments and reviews

Profile pp. 3, 5–7. Put the finding first when it governs a decision. A log entry can establish that a component received a request. It cannot certify what a user saw unless that event was measured. Use the logs or tests as the subject of a formal assessment. In a personal review, distinguish a recommendation from an established result. Name the smallest missing observation likely to change the decision.

If the source contains an expected behavior, an actual outcome and a guess about the cause, preserve all three at their original confidence levels. A credible diagnosis can remain open. Avoid reporting an untested alternative as a failure.

### IT · Verbale di collaudo

> La prova documenta il caricamento di 12.000 righe in 18 secondi. Manca l’istante in cui la ricerca restituisce l’ultimo record. Con i dati disponibili non è quindi possibile verificare il requisito sui tempi di consultazione.

Il giudizio riguarda la copertura della prova. Rimane aperto l’esito sul requisito.

### EN · Revisione di un’anomalia

> I expected the draft to remain visible after I closed the dialog. Pressing Escape takes me back to the editor with an empty text box. I’d reopen the same draft in a second session before concluding that the text was deleted.

L’effetto visibile è certo. La perdita del dato è ancora un’ipotesi.

### IT · Nota per chi decide il rilascio

> Le prove coprono il primo accesso e il rinnovo della sessione. Rimane da verificare cosa succede a chi sta compilando il modulo nel momento in cui la sessione scade. Prima del rilascio proverei a salvare una bozza proprio in quel passaggio.

L’incertezza è legata a un istante preciso e a una prova che può risolverla.

### EN · Un confronto che sembra conclusivo

> The new version completed the run in half the time. It also processed half as many records. Both runs averaged 200 records per second, so the shorter run tells us very little about the effect of the change.

Il secondo dato ridimensiona il primo senza ricorrere a una cautela generica.
