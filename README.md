# Kayfa HR Dashboard - Blue Fixed Version

## Put these files in the same folder
- `app.py`
- `cleaned_employee_attrition.csv`
- `requirements.txt`
- `.streamlit/config.toml`
- Your logo file, preferably named `kayfa_logo.png`

## Supported logo names
The app automatically searches for:
- `kayfa_logo.png`
- `kayfa_logo.jpg`
- `kayfa_logo.jpeg`
- `logo.png`
- `logo.jpg`
- `logo.jpeg`
- `Kayfa_logo.png`
- `Kayfa_Logo.png`
- `KAYFA_LOGO.png`

## Important
If the site still looks white:
1. Make sure `.streamlit/config.toml` is inside the same project folder.
2. Stop Streamlit completely with Ctrl+C.
3. Run again:
   `streamlit run app.py`

## Run
```bash
streamlit run app.py
```
