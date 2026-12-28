# P1 – Segmentazione clienti di un e-commerce (produzione, Feature Store + multi-model endpoint)

**Scenario**: quando un operatore apre la scheda di un cliente, o quando parte una campagna, il CRM chiama un'API con il solo **ID del cliente** e riceve subito il segmento, il suo nome e l'azione consigliata. Le feature dei clienti vengono aggiornate ogni giorno dalle nuove transazioni; i modelli di segmentazione (uno per mercato) vengono riallenati una volta al mese. Il marketing vuole un report mensile di come si spostano i clienti tra i segmenti.

> La sezione 02 produce `segmenter.joblib` e `metrics.json`. Nomi e azioni dei segmenti (`segments.json`) e l'eventuale divisione per mercato vanno preparati qui.

## Requisiti

**Simulazione delle transazioni nel tempo**
- Il dataset copre dicembre 2009 – dicembre 2011. Il primo training usa le transazioni fino a una data di partenza (es. 30/06/2011, documentarla); i mesi successivi simulano l'arrivo di dati nuovi.
- `scripts/replay.py --from YYYY-MM-DD --days N` carica le transazioni giorno per giorno in `s3://<raw>/transactions/date=YYYY-MM-DD/` e avvia l'ingestione per ciascun giorno (o per l'ultimo, con un'opzione per accelerare).

**Feature Store**
- Un **feature group** `customer-features` definito in Terraform (`aws_sagemaker_feature_group`): identificativo del record `customer_id`, data dell'evento `as_of`, feature e tipi dallo schema della sezione 02, più `market`.
- **Online store** abilitato (livello standard) e **offline store** su S3 con catalogo Glue. Scegliere il formato della tabella (Glue o Iceberg) e motivare la scelta.
- **Ingestione**: Processing job (container scikit-learn 1.4) che legge le transazioni fino alla data, applica `data.py` e `features.py` della sezione 02 con `as_of` = data del giorno e scrive un record per cliente con `PutRecord` (boto3, `sagemaker-featurestore-runtime`) o con l'SDK (`FeatureGroup.ingest`, se disponibile nel container). Lanciato ogni giorno da EventBridge Scheduler in `prod`, a mano in `dev`.
- Idempotente: rieseguire lo stesso giorno non crea record diversi da quelli già presenti.
- **Time travel / point-in-time**: `scripts/training_set.py --as-of YYYY-MM-DD` costruisce con Athena, dall'offline store, il training set come era a quella data (per ogni cliente l'ultimo record con `as_of` ≤ data). Test: il risultato coincide con le feature ricalcolate da zero dalle transazioni con `build_customer_features(transactions, as_of)`.
- L'offline store si aggiorna con qualche minuto di ritardo rispetto all'online store: tenerne conto nell'ordine degli step e documentarlo.

**Training (SageMaker Pipeline)**
- Processing: training set point-in-time dall'offline store alla data del training → un training job per mercato (container scikit-learn 1.4, script mode, `train.py` che importa la **stessa** `pipeline.py` della sezione 02) → valutazione → condizione → registrazione.
- **Allineamento con la versione precedente**: gli id dei cluster del nuovo modello vanno accoppiati a quelli del modello in produzione dello stesso mercato, così che "campioni" resti "campioni". Scegliere il metodo, documentarlo, e segnalare quando un segmento nuovo non corrisponde a nessuno dei vecchi (il nome va deciso da una persona).
- Valutazione senza etichette, in `evaluation.json`: silhouette, dimensione di ogni segmento, stabilità rispetto alla versione precedente (adjusted Rand index sugli stessi clienti), spostamento dei centroidi.
- Condizione: il modello si registra solo se nessun segmento è sotto una dimensione minima (es. 2% dei clienti) e la silhouette non peggiora oltre una soglia rispetto alla versione in produzione.
- Model Registry: un model package group per mercato. Approvazione **manuale** in `prod`: un cambio di segmentazione cambia le campagne del marketing.
- L'artefatto contiene `segmenter.joblib` e `segments.json` (nomi, descrizioni, azioni).
- Lanciata una volta al mese da EventBridge Scheduler, dopo l'ingestione dell'ultimo giorno del mese.

**Multi-model endpoint**
- Un solo endpoint con il container scikit-learn in modalità **multi-model** e tutti i modelli sotto un prefisso S3: `s3://<artifacts>/mme/<market>/<version>.tar.gz`.
- Quando una versione viene approvata nel registry, una regola EventBridge + Lambda copia l'artefatto nel prefisso del multi-model endpoint e aggiorna la **versione corrente** per quel mercato (es. in SSM Parameter Store). Le versioni precedenti restano disponibili: il rollback consiste nel cambiare la versione corrente.
- `inference.py` (`model_fn`, `input_fn`, `predict_fn`, `output_fn`): riceve le feature, restituisce id, nome e azione del segmento letti da `segments.json` dell'artefatto.
- Invocazione con `TargetModel="<market>/<version>.tar.gz"`.
- Misurare la latenza della **prima** invocazione di un modello (caricato da S3) e delle successive; guardare le metriche CloudWatch del multi-model endpoint (`ModelCacheHit`, `ModelLoadingWaitTime`, `LoadedModelCount`).
- Script `scripts/endpoint_costs.py`: costo mensile del multi-model endpoint contro **un endpoint per modello** (mercati × versioni da tenere disponibili) e contro un endpoint serverless per mercato, con i prezzi della regione come parametri.

**API**
- Stesso pattern della linear regression p1: API Gateway + Lambda + API key. Riusare il codice dove possibile.
- La Lambda riceve `customer_id`, legge le feature dall'**online store** (`GetRecord`), sceglie il modello del mercato del cliente e la versione corrente, invoca l'endpoint e restituisce:
  `{"customer_id": str, "segment_id": int, "segment_name": str, "recommended_action": str, "market": str, "model_version": str, "features_as_of": str, "request_id": str}`.
- Cliente non presente nell'online store, o con troppo poche transazioni: risposta con il segmento "nuovo cliente" definito nella sezione 02, senza chiamare l'endpoint.
- Obiettivo di latenza: p95 sotto i 300 ms con modello già caricato. Misurarla con uno script di carico (`scripts/load_test.py`).

**Monitoraggio**
- Job mensile (dopo l'ingestione di fine mese) che pubblica su CloudWatch e salva un report su S3:
  - **matrice di transizione** tra segmenti rispetto al mese precedente (con lo stesso modello) e quota di clienti che hanno cambiato segmento;
  - **dimensione di ogni segmento** e quota del fatturato;
  - **deriva dei centroidi** tra la versione in produzione e quella nuova (dopo l'allineamento), in unità standardizzate;
  - **drift** delle feature rispetto al training: riusare il PSI della linear regression p1.
- Allarmi → SNS quando: un segmento cambia dimensione più di una soglia (es. ±30%), la quota di clienti che cambiano segmento supera una soglia, un centroide si sposta più di una soglia, l'ingestione giornaliera fallisce o non arriva.
- Allarmi su latenza ed errori 5xx dell'API e dell'endpoint.

## Domande a cui rispondere (nel README finale)
- Perché calcolare il segmento a ogni richiesta, invece di salvarlo direttamente nel Feature Store durante l'ingestione giornaliera? In quali casi conviene una soluzione e in quali l'altra?
- Il multi-model endpoint conviene davvero con il numero di modelli di questo progetto? Da quanti modelli in su diventa chiaramente vantaggioso? Che cosa si paga in latenza?
- Che cosa aggiunge il Feature Store rispetto a una tabella DynamoDB per le feature online più file Parquet su S3 per il training?
- Riallenare ogni mese o tenere i centroidi fissi? Che cosa si perde in ciascun caso (segmenti che cambiano significato contro segmenti che non seguono più i clienti)?
- Che cosa ha mostrato il monitoraggio nei mesi simulati (pensare anche alla stagionalità di un negozio di regali)?

## Struttura (indicativa)
```
src/          train.py, inference.py (multi-model), features_ingest.py, align.py, monitoring.py, lambda/ (api, registry_approval)
pipeline/     build_pipeline.py (definizioni SDK) + steps/ (training_set, evaluate, align)
terraform/    feature group, endpoint, API, scheduler, ruoli, allarmi; envs/ = dev/prod
scripts/      replay delle transazioni, training set point-in-time, costi degli endpoint, test di carico, gestione registry
tests/        test locali (nessuna risorsa AWS)
```

A lavoro finito, come per i progetti precedenti: diagramma dell'architettura, comandi di deploy/test/destroy (compresa la pulizia dell'offline store), stima dei costi, **tabella dei costi multi-model endpoint vs un endpoint per modello**, tabella degli scostamenti dai requisiti con il motivo.
