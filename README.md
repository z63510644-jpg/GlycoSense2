# GlycoSense2

Bilingual Arabic/English educational health-indicator application with a React/Vite frontend and FastAPI backend.

## Machine-learning comparison

Five scikit-learn classifiers are evaluated on the exact same stratified 80/20 train/test split (random_state=42): Logistic Regression, Random Forest, SVM, KNN, and Decision Tree. All use the same three features (Glucose, BMI, Age) and preprocessing pipeline. Median imputation and scaling are fitted on training data only, inside each pipeline, to prevent test-set leakage.

The glucose feature is the dataset's 2-hour oral glucose tolerance test measurement, not fasting glucose. Zero values in Glucose and BMI are treated as missing and median-imputed.

**This comparison does not use 5-fold cross-validation.** All five algorithms are measured on one shared holdout set. The separate stability endpoint performs repeated random holdout evaluations for Logistic Regression only; it is not k-fold CV.

### Run the evaluation and create the report artifacts

From the repository root:

    cd backend
    python -m venv .venv
    # Windows: .venv\Scripts\activate
    # macOS/Linux: source .venv/bin/activate
    pip install -r requirements.txt
    python train_evaluate.py

The script prints the Accuracy, Precision, Recall, F1, and ROC-AUC table and saves:

- artifacts/results.csv
- artifacts/confusion_matrix.png (one matrix for each of the five models)
- artifacts/roc_curves.png (all five ROC curves, with AUC)
- artifacts/accuracy_bar.png

### Results table

The script generates the measured values from the checked-in dataset and installed scikit-learn version. It writes the complete table to artifacts/results.csv and prints it to the terminal. No placeholder or illustrative scores are presented as measured results here.

Evaluation run: GitHub Actions on 2026-12-01, Python 3.12, scikit-learn 1.9.1; 614 training records and 154 holdout test records from the 768-row dataset.

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---:|---:|---:|---:|---:|
| Logistic Regression | 0.6948 | 0.5574 | 0.6296 | 0.5913 | 0.7869 |
| Random Forest | 0.7338 | 0.6066 | 0.6852 | 0.6435 | 0.8089 |
| SVM | 0.7403 | 0.6029 | 0.7593 | 0.6721 | 0.8071 |
| KNN | 0.7468 | 0.6596 | 0.5741 | 0.6139 | 0.7784 |
| Decision Tree | 0.7208 | 0.5663 | 0.8704 | 0.6861 | 0.8013 |

These are single-split dataset metrics, not cross-validation estimates or clinical performance claims. The generated CSV and three PNG charts are also uploaded as the **glycosense-model-evaluation** artifact in [the successful GitHub Actions run](https://github.com/z63510644-jpg/GlycoSense2/actions/runs/46748603839).

## API endpoints

- GET /api/health — service health.
- POST /api/assess — illustrative rules-based score.
- GET /api/ml/metrics — primary Logistic Regression metrics and all five model comparisons, including confusion matrices and ROC curve coordinates.
- GET /api/ml/stability — cached repeated-holdout stability summary for Logistic Regression.
- POST /api/ml/predict — educational class output for age, 2-hour glucose, and BMI.

## Run locally

Backend:

    cd backend
    python -m venv .venv
    pip install -r requirements.txt
    uvicorn app.main:app --reload --port 8000

Frontend in a second terminal:

    cd frontend
    npm install
    npm run dev

Open http://localhost:5173. Vite proxies /api requests to http://127.0.0.1:8000.

## Docker

Run docker compose up --build from the repository root. The compose file uses backend/ as the build context. The Dockerfile copies both app/ and data/ and listens on port 8000, matching the compose port mapping.

## Tests

    cd backend
    pip install -r requirements.txt
    pytest -q

## Dataset and limitations

The dataset contains 768 records from women aged 21 or older from the Pima Indian community. It is a limited historical dataset and is not representative of all people or populations. The classifier output is not an individual's clinical probability or diagnosis. This project is for coursework and educational demonstration only.

Dataset mirror: https://github.com/Kabin24/Pima-Indians-Diabetes-Dataset/blob/main/diabetes.csv

## Medical and privacy notice

Both the rules-based score and ML output are educational demonstrations only. Neither is clinically validated, a diagnosis, a clinical risk probability, or a substitute for professional medical advice. The API is stateless and does not persist submitted patient data.
