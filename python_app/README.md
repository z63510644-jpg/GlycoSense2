# GlycoSense2 — Python Edition

A Python-only Streamlit version of the GlycoSense educational demo. The interface, form handling, state, and scoring logic are Python; there is no React/Vite frontend or separate JavaScript application.

## Run locally

```bash
cd python_app
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Streamlit prints a local URL. Open it in a browser on a laptop, tablet, or phone.

## Deploy

The app can be deployed from this folder using Streamlit Community Cloud:
1. Connect the GitHub repository.
2. Select the `python-streamlit` branch.
3. Set the app file path to `python_app/app.py`.
4. Deploy.

## Important health notice

GlycoSense is an educational demonstration only. Its transparent point-based rules are illustrative, not clinically validated; the score is not a probability, diagnosis, or medical decision. Do not use it to start, stop, or change treatment. A qualified healthcare professional should interpret real measurements. The app does not store submitted form data in a database.
