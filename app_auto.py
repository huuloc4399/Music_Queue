import threading
import time
import re
import os
import sys
import requests
import webbrowser
from flask import Flask, render_template, request, jsonify
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By

base_dir = os.path.abspath(os.path.dirname(__file__))
template_dir = os.path.join(base_dir, 'templates')
app = Flask(__name__, template_folder=template_dir)

music_queue = []
current_song_info = {'title': 'Waiting for music...', 'thumbnail': '', 'id': ''}
driver = None 
is_playing = False 
skip_flag = False

def get_video_info(video_id):
    try:
        url = f"https://www.youtube.com/oembed?url=http://www.youtube.com/watch?v={video_id}&format=json"
        response = requests.get(url, timeout=3)
        if response.status_code == 200:
            data = response.json()
            return {'id': video_id, 'title': data.get('title'), 'thumbnail': data.get('thumbnail_url')}
    except: pass
    return {'id': video_id, 'title': f'YouTube ID: {video_id}', 'thumbnail': f'https://img.youtube.com/vi/{video_id}/mqdefault.jpg'}

def start_browser_bot():
    global driver, is_playing, skip_flag, current_song_info
    
    browser_path = os.environ.get("SYSTEM_CHROME_PATH")
    driver_path = os.path.join(base_dir, "chrome_bin", "chromedriver.exe")
    
    if not browser_path or not os.path.exists(browser_path):
        browser_path = os.path.join(base_dir, "chrome_bin", "chrome.exe")
        
    if not os.path.exists(browser_path):
        print("Error: Chrome executable path not found.")
        return
        
    options = Options()
    options.binary_location = browser_path 
    profile_path = os.path.join(base_dir, "browser_profile")
    
    options.add_argument(f"--user-data-dir={profile_path}")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--no-first-run")
    options.add_argument("--no-default-browser-check")
    options.add_argument("--disable-gpu")
    options.add_argument("--remote-allow-origins=*")
    options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
    options.add_experimental_option('useAutomationExtension', False)
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    options.add_argument("--autoplay-policy=no-user-gesture-required")
    options.add_argument("--log-level=3")
    
    service = Service(executable_path=driver_path) if os.path.exists(driver_path) else None
    
    try:
        if service:
            driver = webdriver.Chrome(service=service, options=options)
        else:
            driver = webdriver.Chrome(options=options)
            
        driver.set_window_size(1280, 720)
        driver.get("data:text/html,<h1 style='color:green; font-family:sans-serif; text-align:center; margin-top:20%'>BOT IS READY!</h1>")
        
        while True:
            try:
                if skip_flag:
                    is_playing = False
                    skip_flag = False
                    driver.get("data:text/html,<h1>Switching song...</h1>")
                    time.sleep(1)
                
                if not is_playing and len(music_queue) > 0:
                    song = music_queue.pop(0)
                    current_song_info = song
                    print(f">>> BOT playing: {song['title']}")
                    driver.get(f"https://www.youtube.com/watch?v={song['id']}")
                    is_playing = True
                    time.sleep(5) 
                
                if is_playing:
                    try:
                        skip_btns = driver.find_elements(By.CLASS_NAME, "ytp-ad-skip-button") + driver.find_elements(By.CLASS_NAME, "ytp-skip-ad-button")
                        for btn in skip_btns: 
                            btn.click()
                    except: pass
                    
                    try:
                        is_ended = driver.execute_script("var v = document.querySelector('video'); return v ? v.ended : false;")
                        if is_ended:
                            print(">>> BOT playback finished")
                            is_playing = False
                            current_song_info = {'title': 'End of queue', 'thumbnail': '', 'id': ''}
                    except: pass
                
                time.sleep(1)
            except:
                time.sleep(2)
    except Exception as e:
        print(f"Bot Error: {e}")

def extract_video_id(url):
    if not url: return None
    url = str(url).strip()
    if len(url) == 11 and re.match(r"^[0-9A-Za-z_-]{11}$", url):
        return url
    regex = r"(?:v=|\/shorts\/|youtu\.be\/|\/embed\/)([0-9A-Za-z_-]{11})"
    match = re.search(regex, url)
    if match: return match.group(1)
    return None

@app.route('/')
def index(): 
    return render_template('admin.html')

@app.route('/add', methods=['POST', 'GET'])
def add_song():
    link = request.form.get('link')
    if not link and request.json:
        link = request.json.get('link')
    if not link:
        link = request.args.get('link')
        
    print(f">>> Received link: {link}")
    
    video_id = extract_video_id(link)
    if video_id:
        info = get_video_info(video_id)
        music_queue.append(info)
        print(f">>> Added to queue: {info['title']}")
        return jsonify({'status': 'success', 'message': f'Added: {info["title"]}'})
        
    print(">>> Invalid or empty link received")
    return jsonify({'status': 'error', 'message': 'Invalid link'})

@app.route('/trigger_skip', methods=['POST'])
def trigger_skip():
    global skip_flag; skip_flag = True
    return jsonify({'status': 'success', 'message': 'Skipping...'})

@app.route('/remove', methods=['POST'])
def remove_song():
    video_id = request.form.get('id')
    global music_queue
    music_queue = [s for s in music_queue if s['id'] != video_id]
    return jsonify({'status': 'success', 'message': 'Removed'})

@app.route('/status_api', methods=['GET'])
def status_api():
    global current_song_info
    if driver and is_playing:
        try:
            browser_title = driver.title.replace(" - YouTube", "")
            if browser_title and "YouTube" not in browser_title: current_song_info['title'] = browser_title
        except: pass
    return jsonify({'current': current_song_info, 'queue': music_queue})

def open_browser():
    time.sleep(2)
    webbrowser.open_new("http://127.0.0.1:5000/?admin=1")

if __name__ == '__main__':
    bot_thread = threading.Thread(target=start_browser_bot)
    bot_thread.daemon = True
    bot_thread.start()
    
    ui_thread = threading.Thread(target=open_browser)
    ui_thread.daemon = True
    ui_thread.start()
    
    app.run(debug=False, port=5000)