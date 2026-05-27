# JARVIS

Personal voice/text assistant. Opens apps, browsers, searches — local only.

---

## Setup

### 1. Install Python deps

```bash
pip install flask flask-cors SpeechRecognition
```

**For voice (mic):**

- **Windows/Mac:** `pip install PyAudio`
- **Linux:** `sudo apt install portaudio19-dev python3-pyaudio`

### 2. Run

```bash
python main.py
```

Open browser → `http://localhost:5000`

---

## Commands

| Say / Type | Action |
|---|---|
| `open chrome` | launches Chrome |
| `open vscode` | launches VS Code |
| `open terminal` | opens terminal |
| `open spotify` | launches Spotify |
| `search for cats` | Google search |
| `youtube search lofi` | YouTube search |
| `search on github for flask` | GitHub search |
| `open youtube.com` | direct URL |
| `screenshot` | captures screen |
| `lock` | locks screen |
| `shutdown` | shuts down PC |

**Supported apps:** chrome, firefox, vscode, notepad, terminal, spotify, discord, explorer, calculator, word, excel, vlc, steam, obs, slack, zoom, postman, figma, settings, paint, task manager

**Search engines:** google, youtube, github, stackoverflow, reddit, amazon, wikipedia

---

## Voice

Click the blob → speak → done.

Needs mic permission. Uses Google Speech API (free, no key needed).

---

## Add custom apps

Edit `APP_MAP` in `main.py`:

```python
"myapp": {
    "Windows": "myapp.exe",
    "Darwin": "open -a 'MyApp'",
    "Linux": "myapp"
},
```

---

## Auto-start (optional)

**Windows:** Add shortcut to `main.py` in `shell:startup`

**Mac:** Create a `.plist` in `~/Library/LaunchAgents/`

**Linux:** Add to `.bashrc` or create a systemd service
