$ErrorActionPreference = "Stop"
python -m PyInstaller --name AIVAP-Streamlit --onefile --collect-all streamlit --copy-metadata streamlit streamlit_app.py
python -m PyInstaller --name AIVAP-API --onefile aivap/api_runner.py
Write-Host "Build complete. See dist/."
