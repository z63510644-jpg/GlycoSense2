# GlycoSense2

GlycoSense2 is a bilingual Arabic/English educational application for exploring diabetes-related health indicators. It includes a React/Vite frontend and a FastAPI backend. Its machine-learning comparison uses all eight predictors in the Pima Indians Diabetes Dataset and tunes six classifiers with training-only cross-validation.

## 1. Introduction

This project is an educational demonstration of machine-learning workflows on a public dataset. It is not a clinical screening or diagnostic system, and its model score is not an individual's clinical probability.

## 2. Dataset

The project uses the **Pima Indians Diabetes Dataset**, containing 768 records of women aged 21 or older from the Pima Indian community. The checked-in CSV is `backend/data/diabetes.csv`.

Dataset source/mirror: [Pima Indians Diabetes Dataset CSV](https://github.com/Kabin24/Pima-Indians-Diabetes-Dataset/blob/main/diabetes.csv).

All eight predictors are used:

1. `Pregnancies`
2. `Glucose`
3. `BloodPressure`
4. `SkinThickness`
5. `Insulin`
6. `BMI`
7. `DiabetesPedigreeFunction`
8. `Age`

The target is `Outcome`. The `Glucose` field represents the 2-hour oral glucose tolerance test measurement, not fasting glucose.

## 3. Data preprocessing and missing values

- The five columns `Glucose`, `BloodPressure`, `SkinThickness`, `Insulin`, and `BMI` use zero as a missing-value code; those zeroes are converted to `NaN`.
- Zero remains a valid value for `Pregnancies`, and is not treated as missing in `DiabetesPedigreeFunction` or `Age`.
- Missing numeric values are median-imputed.
- Features are standardized using `StandardScaler`.
- Imputation and scaling are steps inside each scikit-learn `Pipeline`. During cross-validation, each step is fitted separately on that fold's training portion only. This prevents preprocessing leakage into validation folds.
- At prediction time, the same five zero-coded fields are treated as missing. Optional fields not supplied to the API are median-imputed by the fitted pipeline; the response remains an educational estimate and should not be interpreted clinically.

## 4. Train/test protocol and leakage prevention

A single stratified 80/20 split is created with `random_state=42`: 614 training records and 154 holdout test records.

**Hyperparameter selection is performed only on the 614 training records.** Each model uses `RandomizedSearchCV` with `StratifiedKFold(n_splits=5, shuffle=True, random_state=42)`, 12 sampled configurations per model, and `scoring="roc_auc"`. The holdout test data is not passed to the search, cross-validation, preprocessing fit, or parameter selection.

After the best configuration has been selected for each classifier, that selected pipeline is evaluated once on the same untouched 154-record test set. Accuracy, precision, recall, F1, ROC-AUC, confusion matrices, and ROC curves are then calculated from those predictions. The test set is not reused to select or revise parameters.

## 5. Models and tuning

Six model families are tuned independently:

1. Logistic Regression
2. Random Forest
3. Support Vector Machine (RBF)
4. K-Nearest Neighbors
5. Decision Tree
6. Gradient Boosting

Search spaces cover model-specific regularization, tree complexity, ensemble size, sampling, neighborhood size, and class weighting. The exact winning parameters are stored in [`artifacts/best_params.json`](artifacts/best_params.json).

### Gradient Boosting early stopping

Gradient Boosting uses `n_iter_no_change=10`, `validation_fraction=0.1`, and `tol=1e-4`. This enables early stopping using an internal validation subset drawn from the current training fold. It does not use the outer holdout test set.

## 6. Before and after comparison

**Before:** three predictors (`Glucose`, `BMI`, `Age`), fixed baseline model settings, and median imputation/scaling.  
**After:** all eight Pima predictors, 5-fold training-only RandomizedSearchCV for every model, and Gradient Boosting early stopping. Both result sets use the same stratified 80/20 split seed and 154-record holdout, so the table is a direct project-level comparison, not an external validation.

### Before — previous three-feature baseline

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---:|---:|---:|---:|---:|
| Logistic Regression | 0.6948 | 0.5574 | 0.6296 | 0.5913 | 0.7869 |
| Random Forest | 0.7338 | 0.6066 | 0.6852 | 0.6435 | 0.8089 |
| SVM | 0.7403 | 0.6029 | 0.7593 | 0.6721 | 0.8071 |
| KNN | 0.7468 | 0.6596 | 0.5741 | 0.6139 | 0.7784 |
| Decision Tree | 0.7208 | 0.5663 | 0.8704 | 0.6861 | 0.8013 |
| Gradient Boosting | 0.7597 | 0.6604 | 0.6481 | 0.6542 | 0.8183 |

### After — tuned eight-feature models

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---:|---:|---:|---:|---:|
| Logistic Regression | 0.6948 | 0.5778 | 0.4815 | 0.5253 | 0.8072 |
| Random Forest | 0.7338 | 0.5915 | 0.7778 | 0.6720 | 0.8117 |
| SVM | 0.7338 | 0.5942 | 0.7593 | 0.6667 | 0.8143 |
| KNN | 0.7468 | 0.6667 | 0.5556 | 0.6061 | 0.8104 |
| Decision Tree | **0.7727** | 0.6508 | **0.7593** | **0.7009** | 0.7992 |
| Gradient Boosting | 0.7468 | **0.6829** | 0.5185 | 0.5895 | **0.8163** |

**Reading the comparison:** on this shared holdout, Gradient Boosting achieved the highest ROC-AUC (0.8163) and precision (0.6829); Random Forest achieved the highest recall (0.7778); and Decision Tree achieved the highest accuracy (0.7727) and F1 (0.7009). These are metric-specific winners on this particular split, not evidence of external clinical validation. Not every metric improved for every model; using all features and tuning is a more complete methodology, not a guarantee that each score rises.

## 7. Cross-validation results and selected parameters

The following are mean 5-fold ROC-AUC scores calculated from the training partition only. They are model-selection scores, not holdout test metrics.

| Model | Best mean CV ROC-AUC |
|---|---:|
| Logistic Regression | 0.8446 |
| Random Forest | 0.8388 |
| SVM | **0.8465** |
| KNN | 0.8335 |
| Decision Tree | 0.7676 |
| Gradient Boosting | 0.8388 |

Selected parameters from the training-only search:

- **Logistic Regression:** `C=0.04208`, `class_weight=None`, `solver=lbfgs`.
- **Random Forest:** `n_estimators=171`, `max_depth=4`, `max_features=sqrt`, `min_samples_split=11`, `min_samples_leaf=1`, `class_weight=balanced`.
- **SVM:** `C=4.82246`, `gamma=0.01`, `class_weight=balanced`.
- **KNN:** `n_neighbors=30`, `weights=distance`, `p=2`.
- **Decision Tree:** `max_depth=5`, `min_samples_split=4`, `min_samples_leaf=5`, `criterion=gini`, `class_weight=None`.
- **Gradient Boosting:** `n_estimators=373` (upper search proposal; early stopping may stop earlier), `learning_rate=0.010636`, `max_depth=2`, `min_samples_leaf=4`, `subsample=0.85`, with early stopping enabled.

The machine-readable exact values are in [`artifacts/best_params.json`](artifacts/best_params.json).

## 8. Evaluation artifacts

The CI workflow regenerates these files from the same holdout evaluation:

- [`artifacts/results.csv`](artifacts/results.csv) — six-model metric table.
- [`artifacts/best_params.json`](artifacts/best_params.json) — selected hyperparameters and training-only CV scores.
- [`artifacts/confusion_matrix.png`](artifacts/confusion_matrix.png) — one confusion matrix per tuned model.
- [`artifacts/roc_curves.png`](artifacts/roc_curves.png) — ROC curves for all six models.
- [`artifacts/accuracy_bar.png`](artifacts/accuracy_bar.png) — accuracy comparison.

[Open the successful evaluation workflow run](https://github.com/z63510644-jpg/GlycoSense2/actions/runs/46871222801) to download the matching report artifact.

To regenerate the root-level report from inside `backend/`:

```bash
python train_evaluate.py --output-dir ../artifacts
```

## API endpoints

- `GET /api/health` — service health.
- `POST /api/assess` — illustrative rules-based score.
- `GET /api/ml/metrics` — six tuned model comparisons, eight feature names, and evaluation protocol.
- `GET /api/ml/stability` — repeated-holdout stability summary for Logistic Regression.
- `POST /api/ml/predict` — educational prediction using all eight Pima features. `age`, `glucose`, and `bmi` are required; `pregnancies`, `blood_pressure`, `skin_thickness`, `insulin`, and `diabetes_pedigree_function` are optional and median-imputed when omitted.

## Run locally

Backend:

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
pytest -q
python train_evaluate.py --output-dir ../artifacts
```

Frontend in a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. Vite proxies /api requests to http://127.0.0.1:8000.

## Docker

From the repository root:

```bash
docker build -t glycosense-api ./backend
docker run --rm -p 8000:8000 glycosense-api
```

Check `http://localhost:8000/api/health` and `http://localhost:8000/api/ml/metrics`. The first metrics request runs the model searches and may take longer than the health endpoint.

## Dataset limitations and responsible use

This historical dataset is limited to women aged 21 or older from one community and is not representative of all people or populations. Results may not generalize beyond this dataset. Holdout metrics from one split are not clinical validation. The classifier output is not an individual's clinical probability or diagnosis. The rules-based score and ML output are educational demonstrations only, not clinically validated, and not a substitute for professional medical advice. The API is stateless and does not persist submitted patient data.
