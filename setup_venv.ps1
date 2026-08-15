# PowerShell script to create a venv and install requirements
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
Write-Host "Virtualenv ready. Use .\.venv\Scripts\Activate.ps1 to activate."