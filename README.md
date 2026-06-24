\# GIS Shapefile Schema \& Projection Comparator



Questo strumento in Python automatizza il controllo di qualità e la validazione dei dati geografici (Shapefile) durante i flussi di aggiornamento dei database geografici aziendali.



Il tool confronta un set di shapefile di "Input" (es. dati aggiornati prodotti annualmente) con uno "Standard" di riferimento, individuando anomalie geometriche, di proiezione o di struttura tabellare.



\## 🛠️ Funzionalità

\- \*\*Validazione DBF Interattiva\*\*: Analizza la presenza dei campi, i tipi di dato, le lunghezze, i decimali e soprattutto \*l'ordine/posizione\* accurata delle colonne.

\- \*\*Controllo Proiezione (PRJ)\*\*: Confronta le stringhe WKT dei file `.prj` per garantire la coerenza del sistema di riferimento spaziale (es. ETRS89 / UTM Zone 32N).

\- \*\*Mappatura Automatizzata\*\*: Gestisce i suffissi temporali dei file di input secondo lo standard impostato `\[NomeFile]\_\[Anno]\_E32`.



\## 📦 Requisiti e Installazione

Il tool non richiede pesanti dipendenze GIS (come GDAL o QGIS API), ma si basa sulla libreria leggera `pyshp`.



```bash

pip install -r requirements.txt

