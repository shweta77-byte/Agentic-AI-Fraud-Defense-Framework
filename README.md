# Agentic AI Fraud Defense Framework

<p align="center">
  <img src="assets/fraud-defense-hero.gif" alt="Agentic AI Fraud Defense cybersecurity animation" width="100%">
</p>

<h3 align="center">
  Intelligent Fraud Detection. Explainable Decisions. Human-Governed AI.
</h3>

<p align="center">
  An extended research prototype exploring agentic AI for financial fraud detection, investigation and risk mitigation.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/FastAPI-API-009688?logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/Agentic_AI-Orchestration-087EA4" alt="Agentic AI">
  <img src="https://img.shields.io/badge/Security-Human--Governed-16A085" alt="Human governed">
  <img src="https://img.shields.io/badge/Status-Research_Prototype-64748B" alt="Research prototype">
</p>

<p align="center">
  <a href="#overview">Overview</a> •
  <a href="#architecture">Architecture</a> •
  <a href="#key-capabilities">Features</a> •
  <a href="#getting-started">Installation</a> •
  <a href="#api-reference">API</a> •
  <a href="#testing">Testing</a>
</p>

---

## Overview

Financial fraud is becoming increasingly complex as digital payment ecosystems grow. Traditional rule-based systems can struggle to identify coordinated suspicious behavior, evolving transaction patterns and relationships between seemingly unrelated entities.

The **Agentic AI Fraud Defense Framework** explores a layered approach to financial fraud detection by combining multiple detection signals, graph-based investigation, specialized AI agents and governance policies.

This repository extends an existing research prototype based on the five-layer architecture proposed in:

*“A Framework for Agentic AI-Driven Financial Fraud Detection, Investigation, and Risk Mitigation in Real-Time Payment Ecosystems.”*

The implementation demonstrates how a transaction can move through a structured decision pipeline:

**Sense → Reason → Decide → Act → Learn**

The goal is to explore a fraud-defense system that is not only capable of identifying suspicious transactions, but can also investigate supporting evidence, recommend proportionate actions and maintain an auditable decision trail.

> **Research scope:** This is a research and demonstration prototype. It does not process real financial transactions or customer data, and it does not claim illustrative performance figures from the research paper as measured results. Response actions are simulated.

## Architecture

The framework follows a five-layer architecture.

<p align="center">
  <img src="assets/fraud-defense-architecture.svg" alt="Five-layer Agentic AI Fraud Defense architecture" width="100%">
</p>

### The five layers

| Layer | Component | Responsibility |
|---|---|---|
| L1 | Real-Time Ingestion | Receives transaction events and associated signals. |
| L2 | Feature & Graph Store | Builds behavioral features and maintains transaction relationships. |
| L3 | Detection & Reasoning | Combines tabular, sequence, graph and anomaly signals. |
| L4 | Agentic Orchestration | Coordinates triage, investigation and response agents. |
| L5 | Governance & Risk | Enforces policy guardrails, auditability and human oversight. |

### Agentic decision workflow

| Stage | Function |
|---|---|
| **Sense** | Collects transaction information and computes behavioral features. |
| **Reason** | Detection, triage and investigation components analyze the available evidence. |
| **Decide** | The response agent proposes an action and governance policies evaluate it. |
| **Act** | The prototype records the decision and updates its graph and event stores. |
| **Learn** | Analyst feedback is recorded for future model and policy improvement workflows. |

## Key capabilities

### 1. Multi-signal fraud detection

The detection ensemble evaluates transactions through multiple perspectives:

- **Tabular scoring:** Feature-based transaction risk assessment.
- **Sequence scoring:** Behavioral deviations across recent account activity.
- **Graph scoring:** Suspicious relationships and connected-entity risk.
- **Anomaly scoring:** Additional anomaly detection signal.
- **Uncertainty estimation:** Represents uncertainty associated with the detection output.

Combining these signals provides a broader assessment than relying on a single risk indicator.

### 2. Agentic investigation

The orchestration layer coordinates specialized agents:

| Agent | Responsibility |
|---|---|
| Triage Agent | Ranks and routes transaction alerts. |
| Investigator Agent | Collects historical, device and graph-related evidence. |
| Response Agent | Proposes an appropriate transaction response. |

### 3. Policy-governed response

The framework supports four response actions:

| Action | Description |
|---|---|
| `RELEASE` | Allow the transaction in the simulation. |
| `STEP_UP` | Request additional verification. |
| `SOFT_HOLD` | Temporarily hold for further assessment. |
| `ESCALATE` | Route the case for higher-level review. |

Governance policies constrain the available response actions and can require human review for higher-impact decisions.

### 4. Transaction idempotency and conflict detection

An additional engineering enhancement has been implemented in the transaction evaluation workflow.

The system now handles repeated transaction submissions using transaction ID-based idempotency.

- Identical transaction ID and identical payload: returns the original decision.
- Identical transaction ID with a different payload: raises `TransactionIdConflictError`.
- Duplicate requests do not repeat event appends, graph updates or audit writes.
- Transaction conflicts are mapped to HTTP `409 Conflict`.
- Failed evaluations are not cached.
- A thread lock protects concurrent evaluations within the application instance.

**Implementation limitation:** Idempotency is currently maintained in memory. It does not persist across application restarts or coordinate multiple application workers.

### 5. Explainability and auditability

Each transaction evaluation produces structured decision information, including:

- Composite risk score.
- Risk classification.
- Selected response action.
- Human-review requirement.
- Detector scores.
- Investigation evidence.
- Explanation and governance information.
- Audit record reference.

Analyst feedback can also be submitted and recorded through the feedback endpoint.

## Technology stack

| Category | Technology |
|---|---|
| Programming language | Python |
| API framework | FastAPI |
| Data validation | Pydantic |
| Event storage | In-memory EventStore |
| Graph processing | TransactionGraph |
| Detection | Modular detection ensemble |
| Orchestration | Specialized Python agents |
| Testing | Pytest |
| API documentation | Swagger / OpenAPI |

## Getting started

### Prerequisites

- Python 3.10 or later.
- Git.
- pip.

### 1. Clone the repository

```bash
git clone https://github.com/shweta77-byte/Agentic-AI-Fraud-Defense-Framework.git

cd Agentic-AI-Fraud-Defense-Framework
```

### 2. Create a virtual environment

**Windows PowerShell**

```powershell
python -m venv .venv

.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

.\.venv\Scripts\Activate.ps1
```

**Linux / macOS**

```bash
python -m venv .venv

source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the API server

```bash
python -m uvicorn app.main:app --reload
```

The default local endpoints are:

| Service | URL |
|---|---|
| API server | http://127.0.0.1:8000 |
| Swagger UI | http://127.0.0.1:8000/docs |
| Health check | http://127.0.0.1:8000/health |

If port 8000 is unavailable, use port 8001:

```bash
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

## API reference

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check API health. |
| POST | `/v1/transactions/evaluate` | Evaluate a financial transaction. |
| POST | `/v1/feedback` | Submit analyst feedback. |
| GET | `/v1/audit/{transaction_id}` | Retrieve transaction audit records. |
| GET | `/v1/graph/account/{account_id}` | Inspect an account's graph neighborhood. |

Interactive API documentation is available through `/docs`.

### Example transaction request

```json
{
  "transaction_id": "tx-demo-001",
  "account_id": "acct-100",
  "merchant_id": "merchant-77",
  "counterparty_id": "cp-22",
  "device_id": "device-new",
  "amount": 1250.00,
  "currency": "USD",
  "country": "US",
  "channel": "RTP",
  "timestamp": "2026-08-20T18:30:00Z",
  "kyc_score": 0.82
}
```

### Example decision structure

```json
{
  "transaction_id": "tx-demo-001",
  "composite_risk": 0.87,
  "risk_level": "HIGH",
  "action": "SOFT_HOLD",
  "human_review_required": true,
  "explanation": [
    "Illustrative explanation of elevated transaction risk."
  ],
  "detector_scores": {},
  "investigation": {},
  "policy_version": "example-version",
  "audit_id": "example-audit-id"
}
```

This is an illustrative response structure, not a measured result from an actual evaluation.

### Transaction conflict response

If a previously evaluated transaction ID is reused with a different payload, the API returns:

```http
HTTP/1.1 409 Conflict
```

## Run the demonstration

Execute the synthetic scenario:

```bash
python -m app.demo
```

The demonstration establishes a normal behavioral baseline and evaluates a suspicious synthetic payment.

The output includes information such as:

- Detector scores.
- Triage decision.
- Investigation evidence.
- Response action.
- Explanation.
- Governance result.
- Audit record ID.

## Testing

Run the complete test suite:

```bash
python -m pytest tests/ -v
```

Run the orchestrator tests separately:

```bash
python -m pytest tests/test_orchestrator.py -v
```

### Regression coverage

The test suite includes coverage for:

- Low-risk transaction release.
- Suspicious transaction handling.
- Analyst feedback auditing.
- Identical transaction duplicate handling.
- Prevention of duplicate event, graph and audit side effects.
- Transaction ID conflict detection.
- Failed evaluation and cache behavior.
- API endpoint idempotency and HTTP 409 mapping.

**Development test status:** The latest reported development run completed with 7 passing tests in the complete test suite. Re-run the commands above to verify the current checkout.

## Repository structure

```text
Agentic-AI-Fraud-Defense-Framework/
│
├── app/
│   ├── agents/
│   ├── core/
│   ├── detectors/
│   ├── governance/
│   ├── services/
│   ├── demo.py
│   ├── main.py
│   ├── models.py
│   └── settings.py
│
├── assets/
│   ├── fraud-defense-hero.gif
│   └── fraud-defense-architecture.svg
│
├── docs/
│   ├── ARCHITECTURE.md
│   ├── EB2_NIW_PROJECT_SUMMARY.md
│   └── MODEL_CARD.md
│
├── tests/
├── .github/
│   └── workflows/
├── Dockerfile
├── LICENSE
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Future research and development directions

Potential future extensions include:

| Area | Potential technology |
|---|---|
| Tabular machine learning | XGBoost, LightGBM |
| Sequence modeling | LSTM, Transformer |
| Graph database | Neo4j, Amazon Neptune |
| Graph learning | Graph Neural Networks |
| Explainability | SHAP |
| Streaming ingestion | Kafka, Pulsar |
| Feature serving | Redis, Feast |
| Model lifecycle | MLflow |
| Policy optimization | Constrained reinforcement learning |
| Privacy-preserving collaboration | Federated learning |

These are research directions, not claims about currently implemented components.

## Responsible use and limitations

Financial decisions can materially affect individuals and organizations.

Before real-world deployment, this prototype would require:

- Security and privacy reviews.
- Data protection and governance controls.
- Model validation and fairness testing.
- Regulatory and compliance review.
- Production-grade monitoring and incident response.
- Human appeal, override and escalation procedures.
- Persistent storage and distributed idempotency controls.

The framework is intended for research, education and demonstration—not autonomous real-world payment authorization.

## Attribution and project context

This repository is an extended version of the original research prototype:

**Original repository:** [bbrepo/agentic-fraud-defense-framework](https://github.com/bbrepo/agentic-fraud-defense-framework)

The original repository and its contributors are acknowledged for the foundational implementation and research architecture.

The current repository maintains the original project context while incorporating additional engineering work, including transaction ID idempotency, conflict detection, API-level HTTP 409 handling and regression tests.

Please refer to the original repository's licence and retain all applicable attribution and licensing notices when using or redistributing the work.

## Research reference

Biswas, B., et al. (2026). *A Framework for Agentic AI-Driven Financial Fraud Detection, Investigation, and Risk Mitigation in Real-Time Payment Ecosystems.* International Journal of Computer Information Systems and Industrial Management Applications, 18(3s), 1029–1040.

---

<p align="center">
  <strong>Exploring explainable, governed and responsible agentic AI for financial security.</strong>
</p>

<p align="center">
  <sub>Research Prototype · Agentic AI · Financial Cybersecurity · Fraud Detection</sub>
</p>
