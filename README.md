<p align="center">
  <img src="frontend/favicon.svg" alt="FraudLens monogram" width="74" />
</p>
<h1 align="center">FraudLens AI</h1>
<p align="center"><em>Precision is our advantage.</em></p>
<p align="center">Financial Risk Intelligence · Graphite Gold Edition</p>
<p align="center"><strong>v3.5.1 — Portfolio Edition</strong> · Python · FastAPI · Machine Learning · Docker · 45 automated tests passed locally</p>

![FraudLens AI landing page — Graphite Gold](docs/images/graphite-gold.png)

## Overview

FraudLens AI is a full-stack portfolio prototype for exploring credit-card fraud detection, prioritizing suspicious transactions and communicating model results. It combines a trained machine-learning pipeline with a custom bilingual web interface, transaction-level sensitivity analysis and executive reports.

I built this project to connect data science with business decisions: not only training a classifier, but also evaluating its limitations, exposing inference through an API and creating an interface that analysts can use to investigate alerts.

**Status:** completed portfolio edition, designed for local execution. The public-demo mode was tested locally over HTTPS in Docker. An AWS EC2 instance was provisioned, accessed through SSH and prepared with Docker as an infrastructure exercise; no live cloud application is maintained. No live bank integration, production deployment or verified commercial savings. Alerts require human review.

## Key capabilities

| Module | What it does |
| --- | --- |
| Risk overview | Historical test metrics and model comparison |
| Transaction scanner | CSV validation, batch inference, sortable results and an interactive score histogram |
| Alert center | Filter and paginate historical outcomes against reference labels |
| Risk Inspector | Explore how replacing one feature at a time with its training median changes the model score |
| Report center | PDF preview, executive PDF, Excel and CSV exports |
| Business impact | Hypothetical cost and prevention scenarios in Colombian pesos (COP) |
| Interface | Spanish/English, responsive Graphite Gold design, GSAP/ScrollTrigger and Lenis enhancements |

## Model evaluation

The selected Gradient Boosting pipeline was evaluated on a chronologically reserved portion of the historical Kaggle credit-card fraud dataset, after model and threshold selection on validation data.

| Metric | Held-out test result |
| --- | ---: |
| Transactions | 56,746 |
| Precision | 95.83% |
| Recall | 62.16% |
| F1 score | 75.41% |
| ROC-AUC | 97.69% |
| Average precision | 76.67% |
| Accuracy | 99.95% |

| Actual class | No alert | Alert |
| --- | ---: | ---: |
| Legitimate | 56,670 | 2 |
| Fraud | 28 | 46 |

Of 48 alerts, 46 corresponded to labeled fraud; 28 of 74 labeled fraud cases were missed. The high accuracy reflects the substantial class imbalance and is not sufficient to assess the model alone. An always-legitimate classifier would achieve about 99.87% accuracy on this test set. The results are not proof of production effectiveness or generalization to other banks.

## Product walkthrough

### Transaction scanner

The histogram displays the distribution of model scores; linear and logarithmic views help explore sparse intervals without changing the fixed classification threshold.

![Score distribution in a 100-row demonstration file](docs/images/score-distribution.png)

### Risk Inspector

For each of the 29 features, the system substitutes its training median while holding other inputs fixed and compares the resulting score against the original. The signed difference is a local sensitivity measure, not a SHAP value or causal explanation. The anonymized V1–V28 features cannot be interpreted as specific banking behaviors.

![Risk Inspector showing the sensitivity of one demonstration transaction](docs/images/risk-inspector.png)

The screenshots show the locally running interface from earlier iterations of the Graphite Gold edition, using benchmark-derived demonstration data. They do not represent live monitoring.

## Architecture

```mermaid
flowchart TD
    U[Analyst / browser] --> F[HTML · CSS · JavaScript]
    F --> A[FastAPI REST API]
    A --> V[Local / demo security and CSV validation]
    V --> M[Scikit-learn pipeline and fixed threshold]
    M --> X[Local sensitivity analysis]
    A --> R[Historical evaluation reports]
    A --> E[PDF / Excel / CSV exports]
    M --> E
    A --> F
```

**Stack:** Python, pandas, NumPy, scikit-learn, joblib, FastAPI, Uvicorn, HTML, CSS, JavaScript, GSAP, ScrollTrigger, Lenis, ReportLab, openpyxl, Matplotlib, Seaborn, Plotly, Streamlit (earlier prototype), Pytest, HTTPX, Docker, GitHub Actions and AWS EC2 (infrastructure exercise).

## Repository structure

```text
FraudLens-AI/
├── backend/         # REST API, export, explanation, security
├── frontend/        # Graphite Gold web interface and language support
├── src/             # Data analysis, training, selection and evaluation
├── tests/           # Isolated API tests
├── docs/images/     # Selected public demonstration screenshots
├── app.py           # Original Streamlit prototype
├── requirements.txt
├── requirements-dev.txt
├── requirements-web.txt # Minimal web runtime dependencies
├── Dockerfile
├── .dockerignore
├── .github/workflows/ci.yml
└── README.md
```

The local `data/`, `models/`, `reports/`, demo CSV, virtual environment and credentials are intentionally excluded from version control. This repository is not a ready-to-run release with pretrained weights or datasets bundled.

## Local setup

Run from the repository root using Windows PowerShell (development environment: Python 3.14.7):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install -r requirements-dev.txt
python -m pytest -q tests/test_api.py
```

The isolated tests build temporary synthetic fixtures and do not require the benchmark dataset or trained model. For the actual application, first prepare the local artifacts described in [Reproduction guide](docs/REPRODUCTION.md).

```powershell
python -m uvicorn backend.api:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000` in your browser. The interactive API documentation is available at `/docs` on that local server. External animation libraries are loaded from a CDN and may require internet access.

## Docker (local execution)

With Docker running and the required local model and report artifacts prepared, execute from the repository root in PowerShell:

```powershell
docker build -t fraudlens-ai:3.5.1 .
docker run --rm --name fraudlens-ai -p 127.0.0.1:8000:8000 --mount "type=bind,source=$($PWD.Path)\models,target=/app/models,readonly" --mount "type=bind,source=$($PWD.Path)\reports,target=/app/reports,readonly" fraudlens-ai:3.5.1
```

Open `http://127.0.0.1:8000/`. Stop with Ctrl+C. The image does not bundle model binaries, datasets or historical reports. The optimized runtime image reduced the measured local Docker disk footprint from 1.32 GB to 744 MB (approximately 43.6%) in the development comparison; actual size may vary by platform and build.

## API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/api/health` | API status and runtime mode |
| GET | `/api/demo-file` | Authorized demonstration CSV (public-demo mode only) |
| GET | `/api/overview` | Historical metrics and model comparison |
| GET | `/api/alerts` | Filtered, paginated historical outcomes |
| GET | `/api/evaluation-image` | Saved evaluation chart |
| POST | `/api/predict` | CSV inference |
| POST | `/api/explain` | Local feature sensitivity for a CSV row |
| POST | `/api/export` | Generate PDF, XLSX or CSV reports |

## Engineering and quality

45 automated tests passed in the Windows development environment: 32 original API tests and 13 public-demo security tests. Fixtures are synthetic; these tests do not measure model accuracy or constitute a security audit. GitHub Actions is configured to run both suites on Linux.

```powershell
python -m pytest -q tests/test_api.py
$env:FRAUDLENS_MODE = "public-demo"
$env:FRAUDLENS_PUBLIC_ORIGIN = "https://demo.example.com"
python -m pytest -q tests/test_public_security.py
Remove-Item Env:FRAUDLENS_MODE, Env:FRAUDLENS_PUBLIC_ORIGIN
```

Local safeguards include trusted hosts, cross-origin checks, request and file size limits, schema and numeric validation, and no-store API response headers. The optional public-demo mode requires a specific HTTPS origin, accepts only the configured demonstration CSV, limits inputs to 500 rows / 512 KiB, restricts exports, disables interactive API documentation and applies in-memory rate and concurrency limits. Its inference path was tested in Docker with 100 sample transactions and two alerts. These alerts are not confirmed fraud.

The application is not a production-grade security solution. Public hosting would require additional network and proxy controls, resource limits, a dependency review, appropriate data permissions and independent security validation. No active public deployment is offered.

## Development journey

1. Explored an initial bank-style dataset with 5,000 transactions; initial models showed weak discrimination.
2. Switched to an established historical fraud benchmark instead of overstating the initial results.
3. Compared classifiers and optimized a decision threshold on validation data, keeping a final test set reserved.
4. Built a Streamlit prototype, then separated the frontend and inference API for a more flexible product architecture.
5. Added Graphite Gold branding, batch prediction, reporting, local explainability and bilingual navigation.
6. Added input safeguards, automated tests and continuous integration.
7. Containerized and optimized the web runtime, added the restricted demonstration mode and tested local HTTPS.
8. Practiced AWS EC2 provisioning, SSH and Docker installation; selected a local-only portfolio distribution rather than maintaining a paid server.

## Limitations and next steps

- The model expects `V1`–`V28` and `Amount` from the original compatible feature transformation. Arbitrary bank exports are not supported.
- Model scores are not calibrated probabilities. Local sensitivity is reference-dependent and does not establish causality.
- PDF reports summarize the selected scope and display up to 200 detail records; Excel and CSV preserve the selected records. Exported reports remain in Spanish.
- The economic simulator uses hypothetical prevention rates and costs; it does not measure actual savings.
- Future work: independent validation, a verified clean-clone reproduction, dependency/security review and customer discovery. Commercial readiness has not been established.

## Dataset and attribution

[Credit Card Fraud Detection — Machine Learning Group, ULB (Kaggle)](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud). Obtain the dataset from its original provider and review its current terms before using or redistributing it. No source dataset, model binary or individual prediction report is included here. See the reproduction guide for local artifact requirements.

## Author

**Jaime Andrés Solano Blanco** · Systems Engineering · Data Analytics · Artificial Intelligence

[GitHub profile](https://github.com/JaimeSolanoDev)

Developed as an independent learning and portfolio project with AI-assisted development. No open-source license is granted by this README; third-party libraries and datasets retain their respective terms.
