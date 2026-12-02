# GlycoSense2 — Python Edition

A standalone Streamlit version of GlycoSense2. This edition is maintained separately from the main web application and uses Python for its interface and assessment logic.

## What is included

- Arabic and English interface.
- Light and dark appearance options.
- A short educational assessment form.
- A results view with a score summary, contributing factors, and general guidance.
- A transparent, rule-based scoring function in `engine.py`.

This edition does not use the React frontend or the FastAPI service in the repository's main application.

## Requirements

- Python 3.10 or newer.
- The packages listed in `requirements.txt`.

## Run locally

From the repository root:

```bash
cd python_app
python -m venv .venv
```

Activate the environment:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

Install the dependencies and start Streamlit:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Streamlit will print a local address in the terminal. Open that address in a browser.

## Deployment

The Python edition can be deployed independently through Streamlit Community Cloud:

1. Connect the GitHub repository.
2. Select the `python-streamlit` branch if that branch is available.
3. Set the application entry point to `python_app/app.py`.
4. Add the dependencies from `python_app/requirements.txt` if the deployment interface requests a dependency file path.
5. Deploy and review the application before sharing it.

The deployment branch and service configuration should be checked before following these steps; they are not created automatically by this repository folder.

## Important limitations

The score is produced by a small, illustrative ruleset. It is not a validated risk calculator, a diagnosis, or a medical recommendation. It should not be used to make treatment decisions. The application does not save submitted form data to a database.

For details about the main project's laboratory interpretation limitations and validation requirements, see [the clinical safety and validation plan](../backend/CLINICAL_VALIDATION.md).
