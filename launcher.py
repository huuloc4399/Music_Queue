import os
import sys
import subprocess
import shutil
import urllib.request
import zipfile

base_dir = os.path.abspath(os.path.dirname(__file__))
chrome_bin_dir = os.path.join(base_dir, "chrome_bin")

def check_and_install_requirements():
    try:
        import flask
        import selenium
        import requests
    except ImportError:
        print(">>> Missing dependencies. Installing automatically...")
        req_path = os.path.join(base_dir, "requirements.txt")
        if os.path.exists(req_path):
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", req_path])
        else:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "flask", "selenium", "requests"])

def find_system_chrome():
    paths = [
        os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"),
        os.path.expandvars(r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"),
        os.path.expandvars(r"%LocalAppData%\Google\Chrome\Application\chrome.exe")
    ]
    for path in paths:
        if os.path.exists(path):
            return path
    return None

def download_chrome_standalone():
    if not os.path.exists(chrome_bin_dir):
        os.makedirs(chrome_bin_dir)
        
    chrome_exe = os.path.join(chrome_bin_dir, "chrome.exe")
    driver_exe = os.path.join(chrome_bin_dir, "chromedriver.exe")
    
    if os.path.exists(chrome_exe) and os.path.exists(driver_exe):
        return chrome_exe, driver_exe

    print(">>> Standalone Chrome not found. Downloading lightweight version...")
    
    chrome_url = "https://storage.googleapis.com/chrome-for-testing-public/120.0.6099.109/win64/chrome-win64.zip"
    driver_url = "https://storage.googleapis.com/chrome-for-testing-public/120.0.6099.109/win64/chromedriver-win64.zip"
    
    chrome_zip = os.path.join(chrome_bin_dir, "chrome.zip")
    driver_zip = os.path.join(chrome_bin_dir, "driver.zip")
    
    try:
        print("+ Downloading Chrome...")
        urllib.request.urlretrieve(chrome_url, chrome_zip)
        print("+ Downloading Chromedriver...")
        urllib.request.urlretrieve(driver_url, driver_zip)
        
        print("+ Extracting Chrome files...")
        with zipfile.ZipFile(chrome_zip, 'r') as zip_ref:
            zip_ref.extractall(chrome_bin_dir)
        with zipfile.ZipFile(driver_zip, 'r') as zip_ref:
            zip_ref.extractall(chrome_bin_dir)
            
        src_chrome = os.path.join(chrome_bin_dir, "chrome-win64", "chrome.exe")
        if os.path.exists(src_chrome):
            shutil.move(src_chrome, chrome_exe)
            
        src_driver = os.path.join(chrome_bin_dir, "chromedriver-win64", "chromedriver.exe")
        if os.path.exists(src_driver):
            shutil.move(src_driver, driver_exe)
            
        os.remove(chrome_zip)
        os.remove(driver_zip)
        shutil.rmtree(os.path.join(chrome_bin_dir, "chrome-win64"), ignore_errors=True)
        shutil.rmtree(os.path.join(chrome_bin_dir, "chromedriver-win64"), ignore_errors=True)
        
        print(">>> Browser download complete!")
        return chrome_exe, driver_exe
    except Exception as e:
        print(f"Error downloading Chrome: {e}")
        return None, None

def download_cloudflared():
    cf_path = os.path.join(base_dir, "cloudflared.exe")
    if os.path.exists(cf_path):
        return cf_path

    print(">>> Cloudflared binary missing. Downloading official package...")
    cf_url = "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.zip"
    cf_zip = os.path.join(base_dir, "cloudflared.zip")
    
    try:
        print("+ Downloading Cloudflared...")
        urllib.request.urlretrieve(cf_url, cf_zip)
        
        print("+ Extracting Cloudflared file...")
        extract_dir = os.path.join(base_dir, "cf_temp")
        with zipfile.ZipFile(cf_zip, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)
            
        for file in os.listdir(extract_dir):
            if file.endswith(".exe"):
                shutil.move(os.path.join(extract_dir, file), cf_path)
                break
                
        os.remove(cf_zip)
        shutil.rmtree(extract_dir, ignore_errors=True)
        print(">>> Cloudflared setup complete!")
        return cf_path
    except Exception as e:
        print(f"Error downloading Cloudflared: {e}")
        return None

def start_cloudflare_tunnel():
    cf_path = download_cloudflared()
    if cf_path and os.path.exists(cf_path):
        print(">>> Starting Cloudflare Tunnel...")
        subprocess.Popen([cf_path, "tunnel", "--url", "http://127.0.0.1:5000"], creationflags=subprocess.CREATE_NEW_CONSOLE)
    else:
        print(">>> Error: Could not launch Cloudflare Tunnel.")

def main():
    check_and_install_requirements()
    
    chrome_path = find_system_chrome()
    if chrome_path:
        print(f">>> Found system Chrome: {chrome_path}")
        os.environ["SYSTEM_CHROME_PATH"] = chrome_path
    else:
        chrome_exe, driver_exe = download_chrome_standalone()
        if chrome_exe:
            os.environ["SYSTEM_CHROME_PATH"] = chrome_exe

    start_cloudflare_tunnel()

    script_path = os.path.join(base_dir, "app_auto.py")
    if os.path.exists(script_path):
        subprocess.call([sys.executable, script_path])
    else:
        print("Error: app_auto.py not found.")

if __name__ == "__main__":
    main()