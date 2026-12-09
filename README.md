# UXSense: Intelligent UI/UX Evaluation from Interaction Logs

> Predict *where* users struggle in a web interface, and *when* they are about to fail, using only interaction data. No human evaluator watching every session.

**Team:** Samrah Mumtaz · Muhammad Salman Butt
**Status:** In progress (3-week build)

---

## Why this exists

Usability studies are slow, subjective and small-scale. Tools like Hotjar and Microsoft Clarity *show* what users did, but a person still has to interpret it. UXSense learns from interaction logs to:

1. **Detect struggle points**: flag screens and elements that cause difficulty.
2. **Predict task failure early**: warn from the first few seconds of a session.
3. **Cluster user behaviour**: separate efficient, lost and exploring users.
4. **Validate against real users**: compare predictions with SUS scores and task-level ratings.

## Architecture

```mermaid
flowchart LR
    A[Target web app<br/>+ tracker.js] -->|batched events| B[Collector API<br/>FastAPI]
    B --> C[(SQLite)]
    C --> D[Feature pipeline<br/>pandas]
    D --> E[ML models<br/>scikit-learn / XGBoost]
    E --> F[Dashboard<br/>Streamlit + Plotly]
    C --> F
    G[User study<br/>SUS + task ratings] -->|ground-truth labels| D
```

## Tech stack

| Layer | Tool |
|---|---|
| Logger | Vanilla JavaScript (`tracker.js`), `navigator.sendBeacon` |
| Collector | Python 3.11+, FastAPI, Uvicorn |
| Storage | SQLite (raw events), CSV/Parquet (features) |
| ML | pandas, NumPy, scikit-learn, XGBoost, imbalanced-learn, joblib |
| Analysis | Jupyter, matplotlib, seaborn |
| Dashboard | Streamlit, Plotly |
| Tooling | Git/GitHub, venv, pytest |

## Repository structure

```
uxsense/
├── README.md
├── requirements.txt
├── .gitignore
├── tracker/              # JS logger injected into the target app
│   └── tracker.js
├── collector/            # FastAPI service that receives and stores events
│   ├── main.py
│   ├── db.py
│   └── schemas.py
├── data/                 # (gitignored) raw/ and processed/ datasets
│   ├── raw/
│   └── processed/
├── ml/                   # feature engineering, training, evaluation
│   ├── features.py
│   ├── labels.py
│   ├── train_struggle.py
│   ├── train_early_fail.py
│   ├── cluster.py
│   ├── evaluate.py
│   └── models/
├── notebooks/            # exploration and experiments
├── dashboard/            # Streamlit app
│   └── app.py
├── study/                # usability study material
│   ├── tasks.md
│   ├── sus_questionnaire.md
│   └── consent.md
├── docs/                 # proposal, report, figures
└── tests/
```

## Quickstart

```bash
# 1. Clone and set up
git clone https://github.com/<user>/uxsense.git && cd uxsense
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. Start the collector
uvicorn collector.main:app --reload --port 8000

# 3. Add the tracker to the target app's HTML
#    <script src="http://localhost:8000/static/tracker.js" defer></script>

# 4. Explore data and train
jupyter lab
python -m ml.train_struggle

# 5. Launch the dashboard
streamlit run dashboard/app.py
```

## Event schema

| Field | Description |
|---|---|
| `session_id` | Random ID per visit (anonymous) |
| `participant_id` | Anonymous study ID (P01, P02, …) |
| `task_id` | Task the participant is performing |
| `screen` | Page or route name |
| `event_type` | `click`, `scroll`, `mousemove`, `hover`, `back`, `form_error`, `rage_click`, `submit`, `abandon` |
| `target` | CSS selector of the element involved |
| `x`, `y` | Pointer position (viewport-relative) |
| `viewport_w`, `viewport_h` | Viewport size |
| `ts` | Timestamp (ms) |

## ML tasks

| Task | Type | Models | Metrics |
|---|---|---|---|
| Struggle-point detection | Binary classification (screen/element level) | Rule-based baseline, Logistic Regression, Random Forest, XGBoost | Precision, Recall, F1, ROC-AUC |
| Early task-failure prediction | Binary classification from first *N* seconds | Logistic Regression, Random Forest, XGBoost | F1, ROC-AUC, accuracy vs. *N* |
| Behaviour clustering | Unsupervised | K-Means, DBSCAN | Silhouette score, cluster profiles |

**Ground truth:** per-task difficulty rating (1–5) and SUS score from participants.
**Validation:** stratified, participant-grouped cross-validation (no participant appears in both train and test).

## Dashboard

- Click and scroll heatmaps per screen
- Funnel and drop-off view per task
- Per-screen **friction score**
- User cluster explorer
- Predicted vs. reported difficulty
- Recommended fixes (e.g. small tap targets, repeated dead clicks)

## Usability study protocol

1. Recruit 10–15 participants.
2. Brief and consent (`study/consent.md`).
3. Participants complete 4–5 fixed tasks while the logger runs.
4. After each task: difficulty rating (1–5). After all tasks: SUS questionnaire.
5. Redesign flagged screens, then re-test with 5+ participants and compare task success and SUS.

## Roadmap

- [ ] **Week 1:** repo, logger, collector, study design, pilot run, start data collection
- [ ] **Week 2:** feature engineering, baselines and models, dashboard skeleton, continue data collection
- [ ] **Week 3:** early-failure model and clustering, full dashboard, redesign and re-test, report and presentation

## Ethics and privacy

All participants give informed consent. Logs are anonymous: no names, no keystroke content, no form field values. Only interaction metadata is stored.

## References

- Nielsen, J. (1994). Heuristic evaluation. *Usability Inspection Methods*. Wiley.
- Brooke, J. (1996). SUS: A quick and dirty usability scale.
- Ivory, M. Y., & Hearst, M. A. (2001). The state of the art in automating usability evaluation of user interfaces. *ACM Computing Surveys, 33*(4).
- Huang, J., White, R., & Buscher, G. (2012). User see, user point: gaze and cursor alignment in web search. *CHI 2012*.

