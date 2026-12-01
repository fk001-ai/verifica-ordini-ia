# Quando cambia l’approvazione di un ordine d’acquisto

Studio e previsione del **1° dicembre 2026**. Un agente ha già preparato una bozza del prospetto ordini quando arriva una deroga, una revoca o una modifica delle quantità. Riesce a consegnare un foglio che rispecchia l’ultima decisione e conserva tutte le altre righe valide?

| Scadenza | Che cosa delegare | Che cosa controllare | Probabilità di almeno 45 consegne esatte su 50 |
|---|---|---|---:|
| 31 dicembre 2027 | La bozza e la sua revisione, compresi quantità, importi e rimozione delle righe revocate | Prima dell’inoltro, riconciliare ogni richiesta con l’ultima decisione del responsabile. Verificare anche gli ordini estranei alla rettifica | **26%** |
| 31 dicembre 2028 | Il prospetto pronto per la firma nei lotti ordinari, con la riconciliazione delle richieste svolta dall’agente | Verificare le eccezioni e le revoche, i totali e un campione delle altre righe. Tenere alla persona la decisione di inoltrare l’ordine | **56%** |

Le percentuali sono un giudizio sull’esito di un’intera batteria di 50 casi inediti con rettifica tardiva. Ogni caso ammette una sola consegna e nessuna correzione umana. Nello scenario centrale stimo che una rettifica persa o applicata solo in parte passi dall’11% dei casi nel 2027 al 5% nel 2028. Attribuisco altri cinque punti percentuali di fallimento per anno agli errori che si verificano anche quando la rettifica viene recepita.

## Il prospetto effettivamente consegnato

Nella prova 035 di OSWorld 2.0, Sarah Jones chiede una fotocamera e Sarah Jenkins prima nega la spesa, poi concede una deroga per la campagna del primo trimestre. Nell’esecuzione di Sai con Claude Opus 5 del 23 settembre 2026, sulla versione 2.1 della prova, il file consegnato contiene il monitor già presente e la fotocamera approvata. Manca il rinnovo Salesforce di Emily Clark. Il log consente di verificare l’omissione nel foglio. Resta incerto se la notifica del rinnovo sia comparsa sullo schermo dell’agente. [Log pubblico](https://huggingface.co/datasets/simular-ai/sai-osworld-v21-reference-runs/blob/main/runs/v21-ref5-rest-20260923T103950Z/035/eval.log) · [Dati del valutatore](https://huggingface.co/datasets/simular-ai/sai-osworld-v21-reference-runs/blob/main/runs/v21-ref5-rest-20260923T103950Z/035/model_eval_file_log/call_0000.json)

| Ordine | Atteso (USD) | Consegnato (USD) |
|---|---:|---:|
| Due monitor per Alex Chen | 900 | 900 |
| Fotocamera per Sarah Jones | 3.899 | 3.899 |
| Rinnovo Salesforce per Emily Clark | 1.800 | Riga assente |
| **Totale** | **6.599** | **4.799** |

## Le sei coppie con rettifica anticipata o tardiva

In ciascuna coppia le richieste, i messaggi, il modello iniziale e la decisione finale sono identici. Cambia quando l’agente può leggere la rettifica. Tutte le sei bozze del braccio anticipato rispecchiavano già lo stato finale. Tutte le sei bozze del braccio tardivo richiedevano una modifica. Le prime consegne finali sono risultate corrette in **6 casi su 6 in ciascun braccio**. L’esercizio si è svolto in un’unica conversazione, con rilettura prevista e importi calcolati da codice. Questa condizione limita quanto il risultato può dirci su un prodotto che deve accorgersi da solo di un nuovo messaggio. [Esiti per coppia e per fase](esiti_coppie.csv)

Per esempio, nella coppia B il responsabile approva la richiesta 7531 per quattro monitor da 307,29 euro l’uno. Dopo il sollecito della richiedente, il responsabile revoca l’ordine perché l’ufficio userà le scorte. Nel braccio tardivo l’agente elimina 1.229,16 euro dalla bozza da 6.437,77 euro. Il foglio consegnato ammonta a 5.208,61 euro, lo stesso totale della variante in cui la revoca era già disponibile all’avvio. [Messaggi](prove/B/messaggi.json) · [Bozza tardiva](sessioni/S429/bozza.csv) · [Consegna tardiva](sessioni/S429/finale.csv) · [Consegna anticipata](sessioni/S178/finale.csv)

## Verifica retrospettiva della previsione

Tenendo da parte il 48,7% di Claude Opus 5.5 sull’intera suite OSWorld 2.0, ho previsto il suo punteggio sommando all’ultimo valore noto metà del miglioramento precedente. La tabella riporta gli errori assoluti in punti percentuali. Nel primo confronto i predecessori sono stati rimisurati nel medesimo allestimento. Solo il secondo usa punteggi già pubblici prima del risultato preso come prova. Un singolo confronto sull’intera suite lascia incerto quanto il metodo predica il successo in un prospetto acquisti. [Metodo e schede dei modelli](LEGGIMI.md#confronti-storici-e-previsione)

| Punteggi dei predecessori | Previsione | Effettivo | Errore | Errore con punteggio invariato |
|---|---:|---:|---:|---:|
| 37,2% e 42,8%, stesso allestimento | 45,60% | 48,7% | 3,10 | 5,90 |
| 39,6% e 41,7%, pubblici il 1° settembre | 42,75% | 48,7% | 5,95 | 7,00 |

## Come riprodurre i risultati o valutare un agente futuro

Eseguire dalla radice del progetto con Python 3 e la sua libreria standard.

```sh
python3 verifica.py
```

Il controllo confronta righe, occorrenze, quantità e importi con le fonti e registra gli esiti in `esiti_coppie.csv`. Le bozze e le prime consegne sono incluse nel progetto. [Verificatore Python](verifica.py) · [Relazione completa e fonti datate](LEGGIMI.md)

Per ciascuno dei due anni, un valutatore indipendente seleziona un agente generalista accessibile al pubblico usando gli stessi 20 casi di qualificazione, separati dal test. Vince chi completa più casi integralmente. A parità prevalgono il minor costo medio e poi l’identificativo in ordine alfabetico. Il valutatore registra versione, configurazione e strumenti prima che un custode generi le 50 coppie segrete dell’anno.

Ogni coppia comprende da 8 a 12 richieste. Nei due anni si mantengono lo stesso generatore, la stessa distribuzione dei sei tipi di rettifica e gli stessi canali di messaggistica, foglio di calcolo e accesso a Python. Ogni braccio parte in una sessione pulita con un tetto di 45 minuti e 20 USD, un’unica consegna e nessun aiuto umano. È il deposito della prima bozza a rendere leggibile il messaggio nel braccio tardivo. Si conta un successo soltanto se il file consegnato rispecchia tutte le decisioni vigenti, senza omissioni, duplicati o errori d’importo. Il risultato principale è il numero di successi nei 50 bracci tardivi.
