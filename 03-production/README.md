# 03 – Messa in produzione su AWS

Portare in produzione la segmentazione della sezione 02 **come se fosse un task reale**. Valgono gli stessi requisiti comuni di [`linear-regression/03-production`](../../linear-regression/03-production/README.md) (Terraform, state remoto, bucket cifrati, SageMaker Pipelines, Model Registry, IAM least privilege, CloudWatch + SNS, budget, `terraform destroy` verificato). Qui ci sono solo le differenze.

## Cosa c'è di nuovo rispetto agli algoritmi precedenti

| Tema | Algoritmi precedenti | K-means |
|---|---|---|
| Feature in inferenza | inviate dal chiamante nella richiesta (real-time) o presenti nel file (batch) | il chiamante manda solo l'**ID del cliente**: le feature si leggono dall'**online store** di **SageMaker Feature Store** |
| Dati di training | file Parquet su S3 scritti dal preprocess | **offline store** del Feature Store, con query **point-in-time** (le feature come erano a una certa data) |
| Modelli serviti | un modello per endpoint | **multi-model endpoint**: molti modelli (mercati × versioni mensili) su un solo endpoint, caricati su richiesta |
| Valutazione | metriche contro il target (RMSE, AUC, lift) | metriche **senza etichette**: silhouette, dimensione dei segmenti, stabilità rispetto alla versione precedente |
| Monitoraggio | drift delle feature, qualità con ground truth | drift delle feature, **spostamenti dei clienti tra segmenti** e **deriva dei centroidi** |

Restano come nei progetti precedenti e si riusano senza reinventarli: API Gateway + Lambda + API key (linear regression p1), Pipelines + Model Registry con approvazione manuale, EventBridge Scheduler, PSI fatto a mano.

## Nota sui servizi AWS

Dal 30/07/2026 **SageMaker Model Monitor, Clarify, Debugger e Profiler non sono più aperti ai nuovi clienti** ([servizi in manutenzione](https://docs.aws.amazon.com/general/latest/gr/maintenance_services.html)). Il monitoraggio dei segmenti si fa con codice proprio, pubblicando metriche su CloudWatch.

**Prima di iniziare**, verificare nella documentazione che siano ancora disponibili per nuovi clienti le funzionalità usate qui: SageMaker Feature Store (online e offline store), multi-model endpoint **con il container prebuilt scikit-learn** (controllare che sia nella lista dei container supportati e su quali tipi di istanza), Pipelines, Model Registry, Processing.

## Risorse condivise

Si riusano bootstrap (budget + bucket dello state) e moduli Terraform dalla cartella comune [`aws-shared/`](../../aws-shared/), creata nel progetto [`tree-ensembles`](../../tree-ensembles/03-production/README.md). State nello stesso bucket, con chiave `clustering-p1-customer-segments/<env>/terraform.tfstate`. Il budget AWS è unico per l'account: verificare che la soglia basti anche per questo progetto.

## Costi da tenere d'occhio
- **Multi-model endpoint**: è un endpoint su istanza, quindi si paga **ogni ora in cui è acceso**, anche senza traffico. È la voce più alta: in `dev` crearlo solo quando serve e distruggerlo subito dopo.
- **Online store** del Feature Store: si paga per unità di lettura/scrittura e per GB di spazio. Usare il livello standard, non quello in memoria.
- **Offline store**: spazio su S3 e query Athena (si paga per dati letti: partizionare e filtrare per data).
- **Processing job** di ingestione: ognuno paga l'avvio dell'istanza; in `dev` lanciarli a mano.
- A fine esercizio: `terraform destroy` in `dev` e `prod`. Attenzione: cancellare un feature group **non** cancella i dati dell'offline store su S3 né, a seconda del formato, la tabella Glue: verificarlo e pulire esplicitamente (es. `force_destroy` sul bucket o uno script documentato).

## Problemi

| Cartella | Pattern |
|---|---|
| [`p1-customer-segments`](p1-customer-segments/) | API real-time con feature lette dal Feature Store e modelli su multi-model endpoint, ricalcolo mensile, monitoraggio degli spostamenti tra segmenti |
