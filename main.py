import subprocess, sys, os, webbrowser, platform, threading
from flask import Flask, request, jsonify
from flask_cors import CORS
import speech_recognition as sr

BASE = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
app = Flask(__name__, static_folder=BASE, static_url_path='')
CORS(app)

OS = platform.system()

APP_MAP = {
    "chrome": {"Windows": "start chrome", "Darwin": "open -a 'Google Chrome'", "Linux": "google-chrome"},
    "firefox": {"Windows": "start firefox", "Darwin": "open -a Firefox", "Linux": "firefox"},
    "vscode": {"Windows": "code .", "Darwin": "code", "Linux": "code"},
    "notepad": {"Windows": "notepad", "Darwin": "open -a TextEdit", "Linux": "gedit"},
    "terminal": {"Windows": "start powershell", "Darwin": "open -a Terminal", "Linux": "x-terminal-emulator"},
    "spotify": {"Windows": r'"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe" https://open.spotify.com', "Darwin": "open -a 'Brave Browser' https://open.spotify.com", "Linux": "brave https://open.spotify.com"},
    "discord": {"Windows": r'"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe" https://discord.com/app', "Darwin": "open -a 'Brave Browser' https://discord.com/app", "Linux": "brave https://discord.com/app"},
    "explorer": {"Windows": "explorer", "Darwin": "open ~", "Linux": "nautilus"},
    "calculator": {"Windows": "calc", "Darwin": "open -a Calculator", "Linux": "gnome-calculator"},
    "word": {"Windows": "winword", "Darwin": "open -a 'Microsoft Word'", "Linux": "libreoffice --writer"},
    "excel": {"Windows": "excel", "Darwin": "open -a 'Microsoft Excel'", "Linux": "libreoffice --calc"},
    "vlc": {"Windows": "vlc", "Darwin": "open -a VLC", "Linux": "vlc"},
    "steam": {"Windows": "steam", "Darwin": "open -a Steam", "Linux": "steam"},
    "obs": {"Windows": "obs64", "Darwin": "open -a OBS", "Linux": "obs"},
    "slack": {"Windows": "slack", "Darwin": "open -a Slack", "Linux": "slack"},
    "zoom": {"Windows": "zoom", "Darwin": "open -a zoom.us", "Linux": "zoom"},
    "postman": {"Windows": "postman", "Darwin": "open -a Postman", "Linux": "postman"},
    "figma": {"Darwin": "open -a Figma", "Linux": "figma", "Windows": "figma"},
    "settings": {"Windows": "ms-settings:", "Darwin": "open -a 'System Preferences'", "Linux": "gnome-control-center"},
    "paint": {"Windows": "mspaint", "Darwin": "open -a Preview", "Linux": "kolourpaint"},
    "task manager": {"Windows": "taskmgr", "Darwin": "open -a 'Activity Monitor'", "Linux": "gnome-system-monitor"},
}

SEARCH_ENGINES = {
    "google": "https://www.google.com/search?q=",
    "youtube": "https://www.youtube.com/results?search_query=",
    "github": "https://github.com/search?q=",
    "stackoverflow": "https://stackoverflow.com/search?q=",
    "reddit": "https://www.reddit.com/search/?q=",
    "amazon": "https://www.amazon.com/s?k=",
    "wikipedia": "https://en.wikipedia.org/wiki/Special:Search?search=",
}

def parse_command(text):
    text = text.lower().strip()
    if text.startswith("open ") and ("." in text):
        target = text[5:].strip()
        if not target.startswith("http"):
            target = "https://" + target
        return {"action": "url", "target": target}
    for engine, url in SEARCH_ENGINES.items():
        if f"search on {engine}" in text or f"{engine} search" in text or f"search {engine}" in text:
            query = text.split("for ")[-1] if " for " in text else text.split("search")[-1].replace(f"on {engine}", "").replace(engine, "").strip()
            return {"action": "url", "target": url + query.replace(" ", "+")}
    if "search" in text or "google" in text:
        query = text.replace("search for", "").replace("search", "").replace("google", "").strip()
        if query:
            return {"action": "url", "target": SEARCH_ENGINES["google"] + query.replace(" ", "+")}
    if "youtube" in text and ("play" in text or "watch" in text or "open" in text):
        query = text.replace("play on youtube", "").replace("watch on youtube", "").replace("open youtube", "").replace("youtube", "").strip()
        if query:
            return {"action": "url", "target": SEARCH_ENGINES["youtube"] + query.replace(" ", "+")}
        return {"action": "url", "target": "https://youtube.com"}
    if text.startswith("open "):
        app_name = text[5:].strip()
        for key in APP_MAP:
            if key in app_name:
                cmd = APP_MAP[key].get(OS)
                if cmd:
                    return {"action": "app", "cmd": cmd, "name": key}
        return {"action": "url", "target": f"https://www.google.com/search?q={app_name.replace(' ', '+')}"}
    if text.startswith("launch ") or text.startswith("start "):
        app_name = text.replace("launch ", "").replace("start ", "").strip()
        for key in APP_MAP:
            if key in app_name:
                cmd = APP_MAP[key].get(OS)
                if cmd:
                    return {"action": "app", "cmd": cmd, "name": key}
    if text.startswith("close ") or text.startswith("kill "):
        app_name = text.replace("close ", "").replace("kill ", "").strip()
        return {"action": "close", "name": app_name}
    if "screenshot" in text:
        return {"action": "system", "cmd": "screenshot"}
    if "shutdown" in text or "shut down" in text:
        return {"action": "system", "cmd": "shutdown"}
    if "restart" in text or "reboot" in text:
        return {"action": "system", "cmd": "restart"}
    if "sleep" in text or "hibernate" in text:
        return {"action": "system", "cmd": "sleep"}
    if "lock" in text:
        return {"action": "system", "cmd": "lock"}
    return {"action": "unknown"}

def execute(parsed):
    action = parsed["action"]
    if action == "url":
        webbrowser.open(parsed["target"])
        return f"Opened {parsed['target']}"
    elif action == "app":
        cmd = parsed["cmd"]
        try:
            subprocess.Popen(cmd, shell=True)
            return f"Launched {parsed['name']}"
        except Exception as e:
            return f"Failed: {e}"
    elif action == "close":
        name = parsed["name"]
        subprocess.run(f"taskkill /f /im {name}.exe", shell=True)
        return f"Closed {name}"
    elif action == "system":
        cmd = parsed["cmd"]
        if cmd == "screenshot":
            subprocess.Popen("snippingtool", shell=True)
            return "Screenshot taken"
        elif cmd == "shutdown":
            os.system("shutdown /s /t 1")
            return "Shutting down"
        elif cmd == "restart":
            os.system("shutdown /r /t 1")
            return "Restarting"
        elif cmd == "sleep":
            os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
            return "Sleeping"
        elif cmd == "lock":
            os.system("rundll32.exe user32.dll,LockWorkStation")
            return "Locked"
    return "Command not recognized"

@app.route('/')
def index():
    return app.send_static_file('index.html')

@app.route('/command', methods=['POST'])
def command():
    data = request.json
    text = data.get('text', '')
    if not text:
        return jsonify({"status": "error", "message": "No command"})
    parsed = parse_command(text)
    result = execute(parsed)
    return jsonify({"status": "ok", "message": result, "action": parsed["action"]})

@app.route('/listen', methods=['POST'])
def listen():
    r = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            r.adjust_for_ambient_noise(source, duration=0.5)
            audio = r.listen(source, timeout=5, phrase_time_limit=8)
        text = r.recognize_google(audio)
        return jsonify({"status": "ok", "text": text})
    except sr.WaitTimeoutError:
        return jsonify({"status": "error", "text": "No speech detected"})
    except sr.UnknownValueError:
        return jsonify({"status": "error", "text": "Could not understand"})
    except Exception as e:
        return jsonify({"status": "error", "text": str(e)})

if __name__ == '__main__':
    import webview
    t = threading.Thread(target=lambda: app.run(debug=False, port=5000))
    t.daemon = True
    t.start()
    webview.create_window('Jarvis', 'http://localhost:5000', width=480, height=780, resizable=False)
    webview.start()