# GlycoSense2

GlycoSense2 is a bilingual Arabic/English educational application for exploring diabetes-related health indicators. It includes a React/Vite frontend and a FastAPI backend. The machine-learning component compares six baseline classifiers and a tuned Gradient Boosting variant using the Pima Indians Diabetes Dataset.

## 1. Introduction and problem definition

Diabetes-related measurements can be difficult to interpret, and students need a transparent way to explore how common machine-learning classifiers behave on a public dataset. This project provides an educational demonstration that accepts a small set of inputs and shows model outputs and evaluation metrics. It is not a clinical screening or diagnostic system.

## 2. Dataset source

The project uses the **Pima Indians Diabetes Dataset**, a historical dataset containing 768 records of women aged 21 or older from the Pima Indian community. The checked-in CSV is at `backend/data/diabetes.csv`.

Dataset source/mirror: [Pima Indians Diabetes Dataset CSV](https://github.com/Kabin24/Pima-Indians-Diabetes-Dataset/blob/main/diabetes.csv).

The comparison uses three input features: `Glucose`, `BMI`, and `Age`; the target is `Outcome`. The `Glucose` field represents the 2-hour oral glucose tolerance test measurement, not fasting glucose.

## 3. Data preprocessing

- Keep only the three selected features and the `Outcome` target.
- Treat zero values in `Glucose` and `BMI` as missing values.
- Impute missing feature values using the median.
- Standardize features with `StandardScaler`.
- Fit the imputer and scaler inside each scikit-learn Pipeline using training data only. The test set is not used to fit preprocessing steps, preventing data leakage.

## 4. Train/test split

All six classifiers use the **same stratified 80/20 train/test split**, with `random_state=42`. The run documented below contains 614 training records and 154 test records (768 total). Stratification preserves the class proportions in both subsets.

This is one shared holdout evaluation, **not 5-fold cross-validation**. The separate stability endpoint runs 1,000 repeated stratified random holdouts for Logistic Regression only; those overlapping resamples are not k-fold CV or independent external validation.

## 5. Model building and training

Six baseline scikit-learn Pipelines are built and fitted on the same training subset:

1. Logistic Regression
2. Random Forest (300 trees)
3. Support Vector Machine (RBF kernel)
4. K-Nearest Neighbors (7 neighbors)
5. Decision Tree (maximum depth 5)
6. Gradient Boosting baseline (`GradientBoostingClassifier`, `random_state=42`)
7. Gradient Boosting (Tuned), selected by `GridSearchCV`

Each pipeline applies median imputation and feature scaling before its classifier. The shared split, selected features, preprocessing approach, and evaluation code make the comparison consistent across algorithms.

### Gradient Boosting hyperparameter tuning

The baseline and tuned variants are evaluated on the same 154-row holdout test set. Parameter selection uses only the 614-row training partition with `GridSearchCV`, `StratifiedKFold(n_splits=5, shuffle=True, random_state=42)`, and `scoring="roc_auc"`. The holdout test data is never used during cross-validation or tuning.

Search grid: `n_estimators` = [100, 200], `learning_rate` = [0.03, 0.1], `max_depth` = [2, 3], and `subsample` = [0.8, 1.0] (16 combinations, 80 CV fits). The selected values and best mean CV ROC-AUC are printed by `train_evaluate.py`.

## 6. Model evaluation

The held-out test subset is used to calculate:

- **Accuracy:** proportion of all test predictions that are correct.
- **Precision:** proportion of predicted positive cases that are positive in the test labels.
- **Recall:** proportion of actual positive cases correctly identified.
- **F1-score:** harmonic mean of precision and recall.
- **Confusion matrix:** counts of true negatives, false positives, false negatives, and true positives for each classifier.
- **ROC curve and ROC-AUC:** true-positive rate against false-positive rate across thresholds, with area under the curve summarizing ranking performance.

The generated confusion-matrix figure contains one matrix per classifier. The ROC figure overlays all six curves and labels their AUC values. These are single-split dataset metrics, not estimates of clinical performance.

## 7. Results and comparison of the six algorithms

Evaluation run: GitHub Actions on 2026-12-02, Python 3.12, scikit-learn 1.9.1; 614 training records and 154 holdout test records.

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---:|---:|---:|---:|---:|
| Logistic Regression | 0.6948 | 0.5574 | 0.6296 | 0.5913 | 0.7869 |
| Random Forest | 0.7338 | 0.6066 | 0.6852 | 0.6435 | 0.8089 |
| SVM | 0.7403 | 0.6029 | 0.7593 | 0.6721 | 0.8071 |
| KNN | 0.7468 | 0.6596 | 0.5741 | 0.6139 | 0.7784 |
| Decision Tree | 0.7208 | 0.5663 | 0.8704 | **0.6861** | 0.8013 |
| Gradient Boosting | **0.7597** | **0.6604** | 0.6481 | 0.6542 | **0.8183** |

**Best result depends on the metric:** Gradient Boosting has the highest accuracy (0.7597), precision (0.6604), and ROC-AUC (0.8183); Decision Tree has the highest recall (0.8704) and F1 (0.6861). If F1 is selected as the single comparison criterion, Decision Tree is the strongest model on this split. No algorithm is best on every metric.

The API currently keeps **Logistic Regression as its primary model** for continuity with the application's existing prediction flow; this is not a claim that it wins the comparison. Its holdout metrics are shown alongside all six models.

### Evaluation output files

The refreshed six-model CSV is committed at [artifacts/results.csv](artifacts/results.csv). The three PNG charts and matching CSV are regenerated in the repository-root `artifacts/` directory by the CI evaluation job. Open the [latest evaluation workflow run](https://github.com/z63510644-jpg/GlycoSense2/actions/runs/46864752030) and download that artifact to get the matching confusion-matrix, ROC, and accuracy charts.

When the script is run as documented below from inside `backend/`, its default relative output directory is **`backend/artifacts/`**. To regenerate the full report directly in the repository-root folder, run `python train_evaluate.py --output-dir ../artifacts`.

## API endpoints

- `GET /api/health` — service health.
- `POST /api/assess` — illustrative rules-based score.
- `GET /api/ml/metrics` — Logistic Regression metrics and all seven model comparisons, including confusion matrices and ROC curve coordinates.
- `GET /api/ml/stability` — cached repeated-holdout stability summary for Logistic Regression.
- `POST /api/ml/predict` — educational class output for age, 2-hour glucose, and BMI.

## Run locally

Backend:

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
pytest -q
python train_evaluate.py
```

The evaluation command writes `backend/artifacts/results.csv` and the three PNG charts when run from the `backend/` directory. You can override the destination with `python train_evaluate.py --output-dir ../artifacts`.

Frontend in a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. Vite proxies /api requests to http://127.0.0.1:8000.

## Docker

From the repository root, build the backend image:

```bash
docker build -t glycosense-api ./backend
docker run --rm -p 8000:8000 glycosense-api
```

In another terminal, check `http://localhost:8000/api/health` and `http://localhost:8000/api/ml/metrics`. The metrics endpoint fits and evaluates the models on its first request and may take longer than the health endpoint.

To start the full frontend and backend development stack, run `docker compose up --build` from the repository root. The compose file uses `backend/` as the API build context and maps API port 8000.

## Dataset limitations and responsible use

The dataset is limited to women aged 21 or older from one community and is not representative of all people or populations. Results may not generalize beyond this dataset. The classifier output is not an individual's clinical probability or diagnosis. Both the rules-based score and ML output are educational demonstrations only, not clinically validated, and not a substitute for professional medical advice. The API is stateless and does not persist submitted patient data.
