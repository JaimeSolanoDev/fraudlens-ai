# Local reproduction guide

The public repository contains source code, not the datasets, serialized models or historical reports. This guide describes the intended benchmark workflow; it has not yet been verified end to end from a clean clone. Use the versions in `requirements.txt` to recreate the original environment. Run commands from the project root.

## 1. Obtain the benchmark

Download `creditcard.csv` from [the original Kaggle dataset](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud) after reviewing its terms. Create a local `data/` directory and put the CSV inside it. Keep the original `Time`, `V1`–`V28`, `Amount` and `Class` columns. Do not upload the dataset or confidential information to GitHub.

```powershell
New-Item -ItemType Directory -Force -Path data, models, reports
```

## 2. Training and evaluation

The intended benchmark workflow uses the scripts below. Inspect their input/output paths and split logic before running; the initial bank-style experiment is separate and its dataset is not required for the intended benchmark workflow. Preserve the chronological train/validation/test split and do not optimize on test outcomes.

```powershell
python src/entrenamiento_v2.py
python src/optimizacion.py
python src/seleccion_modelo.py
python src/evaluacion_final.py
```

The scripts may generate intermediate files. If a figure opens, close it when ready to return to the terminal. Confirm that the selected model and evaluation artifacts match before serving the application. Results may vary with dependencies and training configuration. The complete training scripts and the original serialized model were not available for verification when writing this guide.

## 3. Required runtime artifacts

| Local path | Purpose |
| --- | --- |
| `models/modelo_final.joblib` | Trusted local pipeline with `predict_proba`, binary classes `[0,1]`, and a fitted `imputacion` step for Risk Inspector |
| `models/configuracion_final.json` | Model name (`modelo`), `variables`, `umbral`, and `corte_prueba` for reproducing the evaluation |
| `reports/metricas_finales.json` | Held-out test metrics |
| `reports/comparacion_optimizada.csv` | Validation model comparison |
| `reports/predicciones_finales.csv` | Historical predictions and reference labels |
| `reports/evaluacion_final.png` | Optional evaluation visualization |

The expected feature order is `V1` through `V28`, followed by `Amount`. Only load serialized models you trained or trust; joblib can execute code while loading a file. Restart the API after replacing model artifacts because the model is cached in memory.

## 4. Demonstration file

For a smoke test, generate a 100-row sample from the reserved dataset: 95 legitimate transactions and 5 labeled fraud cases, shuffled and exported without labels. This is a demonstration sample, not an independent test or representative prevalence estimate.

```powershell
python -c "import pandas as pd; import json; df=pd.read_csv('data/creditcard.csv').drop_duplicates(); c=json.load(open('models/configuracion_final.json', encoding='utf-8')); df=df[df['Time']>=c['corte_prueba']]; muestra=pd.concat([df[df['Class']==0].sample(95,random_state=42),df[df['Class']==1].sample(5,random_state=42)]).sample(frac=1,random_state=42); muestra[c['variables']].to_csv('data/transacciones_prueba.csv',index=False)"
```

Start Uvicorn locally, open Scanner, upload the sample, inspect a transaction and export a report. The original development run flagged two of the 100 transactions; their true labels were not verified separately in that demonstration.

## 5. Tests without benchmark data

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest -q tests/test_api.py
```

These tests use temporary synthetic data and a temporary model, without replacing your trained files. The API restricts access to local hosts. Do not bind it to a public address or use real customer data.
