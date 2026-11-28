# RGPV Result Analyzer · GGITS

Web tool for faculty: enter branch, semester and roll range (or upload a roll list) →
the app downloads results from result.rgpv.ac.in and produces

1. **Result Analysis Excel** (official GGITS one-sheet format, live formulas)
2. **One-page A4 dashboard** (HTML → *Save as PDF*)
3. **Raw downloaded result** Excel

An already-downloaded result Excel can also be uploaded for analysis only.

## Run locally
```
sudo apt install tesseract-ocr
pip install -r requirements.txt
streamlit run app.py
```

## Deploy (Streamlit Community Cloud)
share.streamlit.io → Create app → this repo → main file `app.py` → Deploy.
`packages.txt` installs Tesseract OCR automatically.
