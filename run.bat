@echo off
if not exist browser_profile (
    python_embed\Portable_Python-3.10.5_x64\App\Python\python.exe -m pip install -r requirements.txt
)
start cloudflared-windows-amd64.exe tunnel --url http://127.0.0.1:5000
python_embed\Portable_Python-3.10.5_x64\App\Python\python.exe app_auto.py
pause