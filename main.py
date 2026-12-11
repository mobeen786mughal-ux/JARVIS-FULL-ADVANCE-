"""
JARVIS — Full Backend + Mobile Bridge + Gmail + Twilio
Run: python main.py
"""
from __future__ import annotations

import sys, os, re, io, time, uuid, math, base64, sqlite3, secrets, asyncio, json
import threading, subprocess, heapq, shutil, webbrowser
from pathlib import Path
from typing import Optional, Callable

import psutil
import requests
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTextEdit, QLineEdit, QPushButton, QLabel, QFrame, QProgressBar,
    QTabWidget, QListWidget, QMessageBox, QFileDialog, QComboBox,
)
from PySide6.QtCore import Qt, QTimer, QThread, Signal, QPointF, QRectF
from PySide6.QtGui import QPainter, QColor, QPen, QRadialGradient, QBrush, QFont

# ── Optional imports ─────────────────────────────────────────
try:
    import pyautogui as _pg
except Exception:
    _pg = None

try:
    import pyttsx3; _tts_ok = True
except Exception:
    _tts_ok = False

try:
    import speech_recognition as sr; _sr_ok = True
except Exception:
    _sr_ok = False

try:
    import mss; _mss_ok = True
except Exception:
    _mss_ok = False

try:
    from PIL import Image as _PILImage; _pil_ok = True
except Exception:
    _pil_ok = False

try:
    from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Header, HTTPException
    from fastapi.responses import HTMLResponse
    import uvicorn; _mobile_ok = True
except Exception:
    _mobile_ok = False

try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from email.mime.text import MIMEText
    _gmail_ok = True
except Exception:
    _gmail_ok = False

try:
    from twilio.rest import Client as TwilioClient
    _twilio_ok = True
except Exception:
    _twilio_ok = False


# ─────────────────────────────────────────────────────────────
# PROVIDER PRESETS (same as before)
# ─────────────────────────────────────────────────────────────
PROVIDERS = {
    "openai": {
        "label": "OpenAI",
        "base_url": "https://api.openai.com/v1",
        "key_hint": "sk-...",
        "key_url": "https://platform.openai.com/api-keys",
        "models": [
            "gpt-5.6-sol", "gpt-5.6-terra", "gpt-5.6-luna",
            "gpt-6.1-terra", "gpt-6.1-sol", "gpt-6",
            "gpt-5.4", "gpt-5.4-mini",
        ],
        "vision_models": ["gpt-5.6-sol", "gpt-5.6-terra", "gpt-5.6-luna", "gpt-6.1-terra"],
    },
    "groq": {
        "label": "Groq (ultra-fast)",
        "base_url": "https://api.groq.com/openai/v1",
        "key_hint": "gsk_...",
        "key_url": "https://console.groq.com/keys",
        "models": [
            "llama-4-maverick-17b-128e-instruct",
            "llama-4-scout-17b-16e-instruct",
            "llama-3.3-70b-versatile",
            "llama-3.1-8b-instant",
        ],
        "vision_models": ["llama-4-maverick-17b-128e-instruct"],
    },
    "gemini": {
        "label": "Google Gemini",
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
        "key_hint": "AIza...",
        "key_url": "https://aistudio.google.com/apikey",
        "models": [
            "gemini-4-neon", "gemini-4-hydrogen", "gemini-4-argon",
            "gemini-3.8-flash", "gemini-3.1-flash-lite",
        ],
        "vision_models": ["gemini-4-neon", "gemini-4-hydrogen", "gemini-4-argon", "gemini-3.8-flash"],
    },
    "claude": {
        "label": "Anthropic Claude",
        "base_url": "https://api.anthropic.com/v1/",
        "key_hint": "sk-ant-...",
        "key_url": "https://console.anthropic.com/settings/keys",
        "models": [
            "claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5",
            "claude-fable-5-2", "claude-opus-4-6",
        ],
        "vision_models": ["claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5"],
    },
    "deepseek": {
        "label": "DeepSeek",
        "base_url": "https://api.deepseek.com",
        "key_hint": "sk-...",
        "key_url": "https://platform.deepseek.com/api_keys",
        "models": ["deepseek-flash", "deepseek-v4-pro"],
        "vision_models": ["deepseek-flash"],
    },
    "ollama": {
        "label": "Ollama (local)",
        "base_url": "http://localhost:11434",
        "key_hint": "(khali chhodo)",
        "key_url": "https://ollama.com",
        "models": ["llama3.1", "qwen2.5", "llava", "mistral"],
        "vision_models": ["llava"],
    },
}


# ─────────────────────────────────────────────────────────────
# THEME (same as before)
# ─────────────────────────────────────────────────────────────
THEME = """
QMainWindow, QWidget { background:#060a10; color:#c8e8ff;
    font-family:'Consolas','Segoe UI',monospace; }
QFrame#panel { background:#0a1420; border:1px solid #1a3550; border-radius:4px; }
QLabel#panelTitle { color:#5ac8ff; font-size:11px; font-weight:bold;
    letter-spacing:3px; padding:8px 6px; border-bottom:1px solid #1a3550; }
QTextEdit, QLineEdit, QComboBox { background:#050a10; border:1px solid #1a3550;
    color:#c8e8ff; padding:6px; selection-background-color:#1a5080; }
QLineEdit:focus, QComboBox:focus { border:1px solid #5ac8ff; }
QComboBox QAbstractItemView { background:#0a1420; color:#c8e8ff;
    selection-background-color:#153048; border:1px solid #5ac8ff; }
QPushButton { background:#0a2030; border:1px solid #5ac8ff; color:#5ac8ff;
    padding:8px 16px; letter-spacing:2px; font-weight:bold; }
QPushButton:hover { background:#153048; }
QPushButton:pressed { background:#5ac8ff; color:#060a10; }
QPushButton:checked { background:#153048; }
QProgressBar { background:#050a10; border:1px solid #1a3550;
    border-radius:2px; max-height:8px; }
QProgressBar::chunk { background:#5ac8ff; }
QTabWidget::pane { border:1px solid #1a3550; }
QTabBar::tab { background:#0a1420; color:#5ac8ff; padding:8px 16px; }
QTabBar::tab:selected { background:#153048; color:#ffffff; }
QScrollBar:vertical { background:#050a10; width:8px; }
QScrollBar::handle:vertical { background:#1a3550; min-height:20px; }
QScrollBar::add-line, QScrollBar::sub-line { height:0; }
"""


# ─────────────────────────────────────────────────────────────
# SETTINGS
# ─────────────────────────────────────────────────────────────
SETTINGS_FILE = Path("jarvis_settings.json")
DEFAULT_SETTINGS = {
    "provider": "ollama",
    "model":    "llama3.1",
    "api_key":  "",
    "base_url": "http://localhost:11434",
    "twilio_sid": "",
    "twilio_auth": "",
    "twilio_from": "",
    "my_phone": "",
}

class SettingsManager:
    def __init__(self):
        self.data = dict(DEFAULT_SETTINGS)
        self.load()

    def load(self):
        if SETTINGS_FILE.exists():
            try:
                self.data.update(json.loads(SETTINGS_FILE.read_text()))
            except Exception:
                pass

    def save(self):
        SETTINGS_FILE.write_text(json.dumps(self.data, indent=2))

    def get(self, key, default=None):
        return self.data.get(key, default)

    def set(self, key, value):
        self.data[key] = value


# ─────────────────────────────────────────────────────────────
# AI BRAIN
# ─────────────────────────────────────────────────────────────
SYSTEM_PROMPT = (
    "You are JARVIS, a sophisticated, concise, slightly witty AI assistant "
    "running as a native Windows desktop application. Answer directly. "
    "Never invent capabilities you don't have."
)

class Brain:
    def __init__(self, settings: SettingsManager):
        self.settings = settings
        self.history: list[dict] = []

    @property
    def provider(self):  return (self.settings.get("provider") or "ollama").lower()
    @property
    def model(self):     return self.settings.get("model") or "llama3.1"
    @property
    def api_key(self):   return self.settings.get("api_key") or ""
    @property
    def base_url(self):  return (self.settings.get("base_url") or "").rstrip("/")

    def chat(self, message: str) -> str:
        self.history.append({"role": "user", "content": message})
        reply = self._ollama() if self.provider == "ollama" else self._openai_compat()
        self.history.append({"role": "assistant", "content": reply})
        if len(self.history) > 30:
            self.history = self.history[-30:]
        return reply

    def _ollama(self) -> str:
        url = (self.base_url or "http://localhost:11434") + "/api/chat"
        r = requests.post(url, json={
            "model": self.model,
            "messages": [{"role": "system", "content": SYSTEM_PROMPT}] + self.history,
            "stream": False,
        }, timeout=120)
        r.raise_for_status()
        return r.json()["message"]["content"]

    def _openai_compat(self) -> str:
        if not self.api_key:
            preset = PROVIDERS.get(self.provider, {})
            raise RuntimeError(
                f"{preset.get('label', self.provider)} ki API key set nahi hai.\n"
                f"SETTINGS tab mein ja ke apni key daalo."
            )
        base = self.base_url or PROVIDERS.get(self.provider, {}).get("base_url", "")
        if not base:
            raise RuntimeError("Base URL set nahi hai.")
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        r = requests.post(base + "/chat/completions", headers=headers, json={
            "model": self.model,
            "messages": [{"role": "system", "content": SYSTEM_PROMPT}] + self.history,
        }, timeout=120)
        if r.status_code != 200:
            raise RuntimeError(f"{self.provider} API {r.status_code}: {r.text[:300]}")
        return r.json()["choices"][0]["message"]["content"]


# ─────────────────────────────────────────────────────────────
# MEMORY
# ─────────────────────────────────────────────────────────────
class Memory:
    def __init__(self, path="jarvis_memory.db"):
        self.conn = sqlite3.connect(path, check_same_thread=False)
        c = self.conn.cursor()
        c.execute("CREATE TABLE IF NOT EXISTS facts(id INTEGER PRIMARY KEY, key TEXT, value TEXT, ts REAL)")
        c.execute("CREATE TABLE IF NOT EXISTS conversations(id INTEGER PRIMARY KEY, role TEXT, content TEXT, ts REAL)")
        c.execute("CREATE TABLE IF NOT EXISTS notes(id INTEGER PRIMARY KEY, content TEXT, ts REAL)")
        c.execute("CREATE INDEX IF NOT EXISTS idx_conv ON conversations(content)")
        self.conn.commit()

    def remember(self, key, value) -> str:
        self.conn.execute("INSERT INTO facts(key,value,ts) VALUES (?,?,?)",
                          (key.lower().strip(), value.strip(), time.time()))
        self.conn.commit()
        return f"Yaad rakha: {key} = {value}"

    def recall(self, key=None):
        if key:
            return [r[0] for r in self.conn.execute(
                "SELECT value FROM facts WHERE key=? ORDER BY ts DESC LIMIT 5",
                (key.lower().strip(),))]
        return self.conn.execute(
            "SELECT key,value FROM facts ORDER BY ts DESC LIMIT 20").fetchall()

    def save_message(self, role, content):
        self.conn.execute("INSERT INTO conversations(role,content,ts) VALUES (?,?,?)",
                          (role, content, time.time()))
        self.conn.commit()

    def add_note(self, content) -> str:
        self.conn.execute("INSERT INTO notes(content,ts) VALUES (?,?)",
                          (content, time.time()))
        self.conn.commit()
        return "Note save ho gaya."

    def search(self, term, limit=20):
        return self.conn.execute(
            "SELECT role,content,ts FROM conversations WHERE content LIKE ? "
            "ORDER BY ts DESC LIMIT ?", (f"%{term}%", limit)).fetchall()


# ─────────────────────────────────────────────────────────────
# SCHEDULER
# ─────────────────────────────────────────────────────────────
class Scheduler:
    def __init__(self):
        self._tasks: dict = {}
        self._heap: list = []
        self._lock = threading.Lock()
        self._stop = threading.Event()
        threading.Thread(target=self._loop, daemon=True).start()

    def schedule(self, name, fn, delay_seconds, interval=None) -> str:
        tid = uuid.uuid4().hex[:8]
        when = time.time() + delay_seconds
        with self._lock:
            self._tasks[tid] = {"name": name, "fn": fn, "when": when, "interval": interval}
            heapq.heappush(self._heap, (when, tid))
        return tid

    def list_tasks(self):
        with self._lock:
            return [{"id": k, "name": v["name"], "in": max(0, v["when"] - time.time())}
                    for k, v in self._tasks.items()]

    def _loop(self):
        while not self._stop.is_set():
            now = time.time(); due = []
            with self._lock:
                while self._heap and self._heap[0][0] <= now:
                    _, tid = heapq.heappop(self._heap)
                    if tid in self._tasks: due.append((tid, self._tasks[tid]))
            for tid, t in due:
                try: t["fn"]()
                except Exception: pass
                if t["interval"]:
                    t["when"] = time.time() + t["interval"]
                    with self._lock: heapq.heappush(self._heap, (t["when"], tid))
                else:
                    with self._lock: self._tasks.pop(tid, None)
            self._stop.wait(0.5)

    def stop(self): self._stop.set()


# ─────────────────────────────────────────────────────────────
# VOICE
# ─────────────────────────────────────────────────────────────
class Voice:
    def __init__(self):
        self.enabled = _tts_ok
        self._engine = None
        if _tts_ok:
            try:
                self._engine = pyttsx3.init()
                self._engine.setProperty("rate", 185)
            except Exception:
                self.enabled = False
        self._rec = sr.Recognizer() if _sr_ok else None
        self._mic = sr.Microphone() if _sr_ok else None

    def speak(self, text, on_done=None):
        if not self.enabled:
            if on_done: on_done()
            return
        def _run():
            try:
                self._engine.say(text); self._engine.runAndWait()
            except Exception: pass
            if on_done: on_done()
        threading.Thread(target=_run, daemon=True).start()

    def listen_once(self, timeout=6):
        if not _sr_ok or self._mic is None: return None
        try:
            with self._mic as src:
                self._rec.adjust_for_ambient_noise(src, duration=0.4)
                audio = self._rec.listen(src, timeout=timeout, phrase_time_limit=10)
            return self._rec.recognize_google(audio)
        except Exception:
            return None


# ─────────────────────────────────────────────────────────────
# WINDOWS CONTROL
# ─────────────────────────────────────────────────────────────
KNOWN_APPS = {
    "notepad":"notepad.exe", "calc":"calc.exe", "calculator":"calc.exe",
    "chrome":"chrome.exe", "firefox":"firefox.exe", "edge":"msedge.exe",
    "code":"code", "vscode":"code", "explorer":"explorer.exe",
    "taskmgr":"taskmgr.exe", "cmd":"cmd.exe", "powershell":"powershell.exe",
    "paint":"mspaint.exe", "word":"winword.exe", "excel":"excel.exe",
}

def win_open_app(name):
    name = name.lower().strip(); exe = KNOWN_APPS.get(name, name)
    try:
        subprocess.Popen(exe, shell=(exe == name)); return f"Khula: {name}"
    except FileNotFoundError: return f"'{name}' nahi mila."
    except Exception as e: return f"Open fail: {e}"

def win_close_app(name):
    name = name.lower().strip(); exe = KNOWN_APPS.get(name, name)
    if not exe.lower().endswith(".exe"): exe += ".exe"
    killed = 0
    for p in psutil.process_iter(["name"]):
        try:
            if (p.info["name"] or "").lower() == exe.lower():
                p.terminate(); killed += 1
        except (psutil.NoSuchProcess, psutil.AccessDenied): pass
    return f"{killed} '{name}' process band." if killed else f"'{name}' chal nahi raha."

def win_volume(action):
    if not _pg: return "pyautogui install nahi hai."
    if action == "up":
        for _ in range(5): _pg.press("volumeup")
        return "Volume up."
    if action == "down":
        for _ in range(5): _pg.press("volumedown")
        return "Volume down."
    if action == "mute":
        _pg.press("volumemute"); return "Mute toggle."
    return "Unknown."

def win_lock():
    try:
        subprocess.run(["rundll32.exe","user32.dll,LockWorkStation"], check=True)
        return "PC lock ho gaya."
    except Exception as e: return f"Lock fail: {e}"

def win_shutdown(confirm=False):
    if not confirm: return "Confirmation chahiye."
    subprocess.run(["shutdown","/s","/t","30"]); return "30s mein shutdown. Cancel: shutdown /a"

def win_restart(confirm=False):
    if not confirm: return "Confirmation chahiye."
    subprocess.run(["shutdown","/r","/t","30"]); return "30s mein restart. Cancel: shutdown /a"

def file_search(root, pattern, max_results=20):
    out = []
    try:
        for p in Path(root).expanduser().rglob(pattern):
            out.append(str(p))
            if len(out) >= max_results: break
    except (PermissionError, OSError): pass
    return out

def file_list_dir(path):
    return [p.name + ("/" if p.is_dir() else "") for p in Path(path).expanduser().iterdir()]

def file_organize_downloads():
    dl = Path.home() / "Downloads"
    if not dl.exists(): return "Downloads folder nahi mila."
    cats = {
        "Images":[".jpg",".jpeg",".png",".gif",".bmp",".webp"],
        "Documents":[".pdf",".docx",".doc",".txt",".xlsx",".pptx"],
        "Archives":[".zip",".rar",".7z",".tar",".gz"],
        "Videos":[".mp4",".mkv",".avi",".mov"],
        "Audio":[".mp3",".wav",".flac",".ogg"],
        "Installers":[".exe",".msi"],
    }
    all_exts = {e for v in cats.values() for e in v}; moved = 0
    for f in dl.iterdir():
        if not f.is_file() or f.suffix.lower() not in all_exts: continue
        for cat, exts in cats.items():
            if f.suffix.lower() in exts:
                tgt = dl / cat; tgt.mkdir(exist_ok=True)
                shutil.move(str(f), str(tgt / f.name)); moved += 1; break
    return f"{moved} files organize ho gayi."


# ─────────────────────────────────────────────────────────────
# VISION
# ─────────────────────────────────────────────────────────────
def _supports_vision(brain: "Brain") -> bool:
    preset = PROVIDERS.get(brain.provider, {})
    return brain.model in preset.get("vision_models", [])

def vision_screenshot(save_to=None):
    if not _mss_ok: return None, "mss install nahi hai."
    with mss.mss() as sct:
        img = sct.grab(sct.monitors[1])
        if _pil_ok:
            pil = _PILImage.frombytes("RGB", img.size, img.bgra, "raw", "BGRX")
            if save_to: pil.save(save_to)
            buf = io.BytesIO(); pil.save(buf, format="PNG")
            return buf.getvalue(), None
        png = mss.tools.to_png(img.rgb, img.size)
        if save_to: Path(save_to).write_bytes(png)
        return png, None

def vision_describe(brain: "Brain"):
    png, err = vision_screenshot()
    if err: return f"Screenshot fail: {err}"
    if not _supports_vision(brain):
        preset = PROVIDERS.get(brain.provider, {})
        vm = preset.get("vision_models", [])
        return (f"Model '{brain.model}' vision support nahi karta. "
                f"SETTINGS tab mein in models mein se koi chuno: {', '.join(vm)}")
    b64 = base64.b64encode(png).decode()
    r = requests.post(
        (brain.base_url or "") + "/chat/completions",
        headers={"Authorization": f"Bearer {brain.api_key}",
                 "Content-Type": "application/json"},
        json={"model": brain.model, "messages": [{"role":"user","content":[
            {"type":"text","text":"Is screen par kya hai? Concise batao."},
            {"type":"image_url","image_url":{"url":f"data:image/png;base64,{b64}"}},
        ]}]}, timeout=120)
    if r.status_code != 200:
        return f"Vision API {r.status_code}: {r.text[:200]}"
    return r.json()["choices"][0]["message"]["content"]


# ─────────────────────────────────────────────────────────────
# GMAIL SERVICE
# ─────────────────────────────────────────────────────────────
GMAIL_SCOPES = ['https://www.googleapis.com/auth/gmail.modify']

def get_gmail_service():
    if not _gmail_ok:
        raise RuntimeError("Gmail libraries install nahi hain. pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib")
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', GMAIL_SCOPES)
    if not creds or not creds.valid:
        if not os.path.exists('credentials.json'):
            raise RuntimeError("credentials.json nahi mila. Google Cloud Console se download karein.")
        flow = InstalledAppFlow.from_client_secrets_file('credentials.json', GMAIL_SCOPES)
        creds = flow.run_local_server(port=0)
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
    return build('gmail', 'v1', credentials=creds)

def get_unread_emails(service, limit=5):
    results = service.users().messages().list(userId='me', q='is:unread', maxResults=limit).execute()
    messages = results.get('messages', [])
    emails = []
    for msg in messages:
        txt = service.users().messages().get(userId='me', id=msg['id']).execute()
        headers = txt['payload']['headers']
        subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
        sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown')
        emails.append({'id': msg['id'], 'subject': subject, 'from': sender, 'snippet': txt['snippet']})
    return emails

def send_email(service, to, subject, body):
    message = MIMEText(body)
    message['to'] = to
    message['subject'] = subject
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
    service.users().messages().send(userId='me', body={'raw': raw}).execute()
    return f"Email sent to {to}"

# ─────────────────────────────────────────────────────────────
# TWILIO URGENT CALL
# ─────────────────────────────────────────────────────────────
URGENT_KEYWORDS = ['urgent', 'asap', 'immediately', 'critical', 'important', 'action required']

def check_and_trigger_call(email, settings: SettingsManager):
    subject_lower = email['subject'].lower()
    if any(kw in subject_lower for kw in URGENT_KEYWORDS):
        sid = settings.get("twilio_sid")
        auth = settings.get("twilio_auth")
        from_num = settings.get("twilio_from")
        my_phone = settings.get("my_phone")
        if not all([sid, auth, from_num, my_phone]):
            return False, "Twilio credentials set nahi hain. SETTINGS tab check karein."
        if not _twilio_ok:
            return False, "twilio library install nahi hai."
        try:
            client = TwilioClient(sid, auth)
            twiml = f'<Response><Say voice="alice">Alert from JARVIS. You have an urgent email from {email["from"]}. Subject: {email["subject"]}</Say></Response>'
            call = client.calls.create(twiml=twiml, to=my_phone, from_=from_num)
            return True, f"Call triggered: {call.sid}"
        except Exception as e:
            return False, f"Twilio call failed: {e}"
    return False, "Not urgent."


# ─────────────────────────────────────────────────────────────
# MOBILE WEBSOCKET SERVER (with Gmail & Call)
# ─────────────────────────────────────────────────────────────
MOBILE_TOKEN_FILE = Path("jarvis_mobile_token.txt")

def _mobile_token():
    if MOBILE_TOKEN_FILE.exists(): return MOBILE_TOKEN_FILE.read_text().strip()
    t = secrets.token_urlsafe(32); MOBILE_TOKEN_FILE.write_text(t); return t

def mobile_build(telemetry_fn, control_fn, settings: SettingsManager):
    if not _mobile_ok: return None
    app = FastAPI(); tok = _mobile_token()

    @app.get("/")
    def root(): return HTMLResponse("<h1>JARVIS Mobile Bridge</h1>")

    @app.get("/status")
    def status(authorization: str = Header(default="")):
        if authorization != f"Bearer {tok}": raise HTTPException(401, "Unauthorized")
        return telemetry_fn()

    @app.websocket("/ws")
    async def ws(websocket: WebSocket, token_q: str = ""):
        if token_q != tok:
            await websocket.close(code=1008); return
        await websocket.accept()
        try:
            while True:
                msg = await websocket.receive_json()
                mtype = msg.get("type")
                if mtype == "command":
                    cmd = msg.get("cmd", "")
                    result = control_fn(cmd)
                    await websocket.send_json({"type": "result", "cmd": cmd, "result": result})
                elif mtype == "check_emails":
                    try:
                        service = get_gmail_service()
                        emails = get_unread_emails(service)
                        await websocket.send_json({"type": "email_list", "emails": emails})
                    except Exception as e:
                        await websocket.send_json({"type": "error", "message": str(e)})
                elif mtype == "send_email":
                    try:
                        service = get_gmail_service()
                        result = send_email(service, msg["to"], msg["subject"], msg["body"])
                        await websocket.send_json({"type": "result", "cmd": "send_email", "result": result})
                    except Exception as e:
                        await websocket.send_json({"type": "error", "message": str(e)})
                elif mtype == "ping":
                    await websocket.send_json({"type": "pong"})
        except WebSocketDisconnect:
            pass

    cfg = uvicorn.Config(app, host="127.0.0.1", port=8765, log_level="warning")
    srv = uvicorn.Server(cfg)
    def run(): threading.Thread(target=lambda: asyncio.run(srv.serve()), daemon=True).start()
    return run, tok


# ─────────────────────────────────────────────────────────────
# ORCHESTRATOR (with Gmail/Email monitor thread)
# ─────────────────────────────────────────────────────────────
class Orchestrator:
    def __init__(self, settings: SettingsManager):
        self.settings = settings
        self.brain = Brain(settings)
        self.memory = Memory()
        self.scheduler = Scheduler()
        # Start background email monitor
        threading.Thread(target=self._email_monitor_loop, daemon=True).start()

    def handle(self, text: str, confirm_fn: Callable[[str], bool] = lambda q: False) -> str:
        t = text.lower().strip()

        if m := re.match(r"open (.+)", t): return win_open_app(m.group(1))
        if m := re.match(r"(?:close|kill) (.+)", t): return win_close_app(m.group(1))

        if m := re.match(r"remember (?:that )?(.+?) is (.+)", t):
            return self.memory.remember(m.group(1), m.group(2))
        if t.startswith("recall "):
            key = t[7:].strip(); v = self.memory.recall(key)
            return f"{key} = {v[0]}" if v else f"'{key}' kuch yaad nahi."
        if t.startswith("note "): return self.memory.add_note(text[5:])

        if t in ("screenshot", "take a screenshot", "screenshot please"):
            _, err = vision_screenshot(save_to="jarvis_screenshot.png")
            return err or "Screenshot saved: jarvis_screenshot.png"
        if "screen" in t and any(k in t for k in ("describe","what's on","whats on","analyze")):
            return vision_describe(self.brain)

        if t == "lock": return win_lock()
        if t in ("shutdown","shut down"):
            if confirm_fn("PC shutdown karein (30s)?"): return win_shutdown(True)
            return "Cancel."
        if t == "restart":
            if confirm_fn("PC restart karein (30s)?"): return win_restart(True)
            return "Cancel."
        if m := re.match(r"volume (up|down|mute)", t): return win_volume(m.group(1))

        if m := re.match(r"search files? (?:for )?(.+?)(?: in (.+))?$", t):
            pat, root = m.group(1), (m.group(2) or "~").strip()
            res = file_search(root, f"*{pat}*")
            return "\n".join(res) if res else f"'{pat}' kuch nahi mila."
        if "organize downloads" in t: return file_organize_downloads()

        reply = self.brain.chat(text)
        self.memory.save_message("user", text)
        self.memory.save_message("assistant", reply)
        return reply

    def telemetry(self) -> dict:
        return {"cpu": psutil.cpu_percent(interval=0.1),
                "ram": psutil.virtual_memory().percent,
                "disk": psutil.disk_usage("C:\\").percent}

    def _email_monitor_loop(self):
        """Har 5 minute mein emails check karta hai aur urgent par call trigger karta hai."""
        while True:
            try:
                service = get_gmail_service()
                emails = get_unread_emails(service)
                for email in emails:
                    ok, msg = check_and_trigger_call(email, self.settings)
                    if ok:
                        print(f"URGENT CALL: {msg} — Subject: {email['subject']}")
            except Exception as e:
                print(f"Email monitor error: {e}")
            time.sleep(300)


# ─────────────────────────────────────────────────────────────
# ARC REACTOR (same)
# ─────────────────────────────────────────────────────────────
class ArcReactor(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(360, 360)
        self._angle = 0.0; self._pulse = 0.0; self._pulse_dir = 1.0; self._state = "IDLE"
        self._timer = QTimer(self); self._timer.timeout.connect(self._tick); self._timer.start(33)

    def set_state(self, s): self._state = s

    def _tick(self):
        self._angle = (self._angle + 1.2) % 360
        self._pulse += 0.04 * self._pulse_dir
        if self._pulse >= 1.0: self._pulse, self._pulse_dir = 1.0, -1.0
        elif self._pulse <= 0.0: self._pulse, self._pulse_dir = 0.0, 1.0
        self.update()

    def paintEvent(self, _):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(6,10,16))
        w, h = self.width(), self.height(); side = min(w,h); cx, cy = w/2, h/2
        r_outer, r_ring = side*0.46, side*0.42; r_arc, r_core = side*0.34, side*0.22
        base = {"THINKING":QColor(120,180,255),"LISTENING":QColor(120,255,200),
                "SPEAKING":QColor(180,200,255)}.get(self._state, QColor(80,200,255))
        pen = QPen(QColor(base.red(),base.green(),base.blue(),120))
        pen.setWidthF(max(1.0, side*0.004)); p.setPen(pen); p.setBrush(Qt.NoBrush)
        p.drawEllipse(QPointF(cx,cy), r_outer, r_outer)
        for i in range(60):
            ang = math.radians(i*6 + self._angle*0.3)
            inner = r_ring*0.97; outer = r_ring*(1.04 if i%5==0 else 1.0)
            pen.setColor(QColor(base.red(),base.green(),base.blue(),180 if i%5==0 else 70))
            p.setPen(pen)
            p.drawLine(QPointF(cx+math.cos(ang)*inner, cy+math.sin(ang)*inner),
                       QPointF(cx+math.cos(ang)*outer, cy+math.sin(ang)*outer))
        ap = QPen(base); ap.setWidthF(max(2.0, side*0.012)); ap.setCapStyle(Qt.RoundCap); p.setPen(ap)
        rect = QRectF(cx-r_arc, cy-r_arc, r_arc*2, r_arc*2)
        for i in range(3):
            start = int((self._angle*16 + i*120*16) % (360*16)); p.drawArc(rect, start, int(70*16))
        ap2 = QPen(QColor(base.red(),base.green(),base.blue(),160))
        ap2.setWidthF(max(1.5, side*0.008)); ap2.setCapStyle(Qt.RoundCap); p.setPen(ap2)
        r2 = r_arc*0.82; rect2 = QRectF(cx-r2, cy-r2, r2*2, r2*2)
        for i in range(2):
            start = int((-self._angle*24 + i*180*16) % (360*16)); p.drawArc(rect2, start, int(60*16))
        ps = 0.9 + 0.1*self._pulse
        grad = QRadialGradient(QPointF(cx,cy), r_core*ps)
        grad.setColorAt(0.0, QColor(255,255,255,255))
        grad.setColorAt(0.25, QColor(base.red(),base.green(),base.blue(),230))
        grad.setColorAt(0.6, QColor(base.red(),base.green(),base.blue(),90))
        grad.setColorAt(1.0, QColor(base.red(),base.green(),base.blue(),0))
        p.setBrush(QBrush(grad)); p.setPen(Qt.NoPen); p.drawEllipse(QPointF(cx,cy), r_core*ps, r_core*ps)
        rp = QPen(QColor(200,240,255,200)); rp.setWidthF(max(1.0, side*0.006))
        p.setPen(rp); p.setBrush(Qt.NoBrush); p.drawEllipse(QPointF(cx,cy), r_core*0.55, r_core*0.55)
        sa = math.radians(self._angle*3)
        sp = QPen(QColor(base.red(),base.green(),base.blue(),220)); sp.setWidthF(max(2.0, side*0.008)); p.setPen(sp)
        p.drawLine(QPointF(cx,cy), QPointF(cx+math.cos(sa)*r_arc, cy+math.sin(sa)*r_arc))
        p.setPen(QColor(180,220,255,220))
        f = QFont("Consolas", max(8, int(side*0.03))); f.setLetterSpacing(QFont.AbsoluteSpacing, 3); p.setFont(f)
        text = {"IDLE":"STANDBY","LISTENING":"LISTENING","THINKING":"PROCESSING","SPEAKING":"SPEAKING"}.get(self._state, "STANDBY")
        p.drawText(QRectF(cx-side*0.3, cy+r_outer*0.55, side*0.6, side*0.06), Qt.AlignCenter, text)
        p.end()


# ─────────────────────────────────────────────────────────────
# SYSTEM MONITOR
# ─────────────────────────────────────────────────────────────
class SystemMonitor(QThread):
    updated = Signal(dict)
    def __init__(self):
        super().__init__(); self._running = True
        psutil.cpu_percent(interval=None)
        self._prev_net = psutil.net_io_counters(); self._prev_t = time.time()
    def run(self):
        while self._running:
            try:
                cpu = psutil.cpu_percent(interval=None); ram = psutil.virtual_memory().percent
                try: disk = psutil.disk_usage("C:\\").percent
                except Exception: disk = 0.0
                now = time.time(); net = psutil.net_io_counters(); dt = max(0.1, now - self._prev_t)
                up = (net.bytes_sent - self._prev_net.bytes_sent)/dt/1024
                dn = (net.bytes_recv - self._prev_net.bytes_recv)/dt/1024
                self._prev_net, self._prev_t = net, now
                self.updated.emit({"cpu":cpu,"ram":ram,"disk":disk,"net_up":up,"net_down":dn})
            except Exception: pass
            self.msleep(1500)
    def stop(self): self._running = False; self.wait(2000)


# ─────────────────────────────────────────────────────────────
# CHAT WORKER
# ─────────────────────────────────────────────────────────────
class ChatWorker(QThread):
    ok = Signal(str); err = Signal(str)
    def __init__(self, orch, text, confirm_fn):
        super().__init__(); self.orch, self.text, self.confirm = orch, text, confirm_fn
    def run(self):
        try: self.ok.emit(str(self.orch.handle(self.text, self.confirm)))
        except Exception as e: self.err.emit(str(e))


# ─────────────────────────────────────────────────────────────
# MAIN WINDOW (full tabs + settings with Twilio)
# ─────────────────────────────────────────────────────────────
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("J.A.R.V.I.S.")
        self.resize(1500, 950)
        self.setStyleSheet(THEME)

        self.settings = SettingsManager()
        self.orch = Orchestrator(self.settings)
        self.voice = Voice()

        tabs = QTabWidget()
        tabs.addTab(self._tab_command(),    "COMMAND")
        tabs.addTab(self._tab_voice(),      "VOICE")
        tabs.addTab(self._tab_files(),      "FILES")
        tabs.addTab(self._tab_vision(),     "VISION")
        tabs.addTab(self._tab_automation(), "AUTOMATION")
        tabs.addTab(self._tab_memory(),     "MEMORY")
        tabs.addTab(self._tab_mobile(),     "MOBILE")
        tabs.addTab(self._tab_settings(),   "SETTINGS")
        self.setCentralWidget(tabs)

        self.monitor = SystemMonitor()
        self.monitor.updated.connect(self._on_telemetry)
        self.monitor.start()

    # ---------- COMMAND ----------
    def _tab_command(self):
        w = QWidget(); root = QHBoxLayout(w)
        root.setContentsMargins(16,16,16,16); root.setSpacing(16)
        root.addWidget(self._chat_panel(), 3)
        mid = QWidget(); ml = QVBoxLayout(mid)
        self.reactor = ArcReactor(); ml.addWidget(self.reactor, 1)
        self.status = QLabel("STANDBY"); self.status.setAlignment(Qt.AlignCenter)
        ml.addWidget(self.status); root.addWidget(mid, 4)
        root.addWidget(self._sys_panel(), 3)
        return w

    def _chat_panel(self):
        f = QFrame(); f.setObjectName("panel"); v = QVBoxLayout(f)
        t = QLabel("COMMAND INTERFACE"); t.setObjectName("panelTitle"); v.addWidget(t)
        self.chat_log = QTextEdit(); self.chat_log.setReadOnly(True); v.addWidget(self.chat_log, 1)
        row = QHBoxLayout()
        self.input = QLineEdit()
        self.input.setPlaceholderText(
            "Try:  open notepad · remember wifi is Home123 · screenshot · lock · organize downloads")
        self.input.returnPressed.connect(self._send)
        s = QPushButton("SEND"); s.clicked.connect(self._send)
        row.addWidget(self.input, 1); row.addWidget(s); v.addLayout(row)
        return f

    def _sys_panel(self):
        f = QFrame(); f.setObjectName("panel"); v = QVBoxLayout(f)
        t = QLabel("SYSTEM TELEMETRY"); t.setObjectName("panelTitle"); v.addWidget(t)
        self.metrics = {}
        for k in ("CPU","RAM","DISK"):
            row = QHBoxLayout()
            lbl = QLabel(k); lbl.setFixedWidth(50)
            bar = QProgressBar(); bar.setRange(0,100); bar.setTextVisible(False)
            val = QLabel("--"); val.setFixedWidth(60); val.setAlignment(Qt.AlignRight)
            row.addWidget(lbl); row.addWidget(bar,1); row.addWidget(val); v.addLayout(row)
            self.metrics[k] = (bar, val)
        v.addSpacing(10)
        self.net_up = QLabel("NET ↑ --"); self.net_dn = QLabel("NET ↓ --")
        v.addWidget(self.net_up); v.addWidget(self.net_dn); v.addStretch()
        return f

    def _confirm(self, q):
        return QMessageBox.question(self, "Confirm", q) == QMessageBox.Yes

    def _send(self):
        text = self.input.text().strip()
        if not text: return
        self.input.clear(); self._append("YOU", text)
        self.reactor.set_state("THINKING"); self.status.setText("PROCESSING")
        self.worker = ChatWorker(self.orch, text, self._confirm)
        self.worker.ok.connect(lambda r: (self._append("JARVIS", r),
                                         self.reactor.set_state("IDLE"),
                                         self.status.setText("STANDBY")))
        self.worker.err.connect(lambda e: (self._append("SYSTEM", f"ERROR: {e}"),
                                           self.reactor.set_state("IDLE"),
                                           self.status.setText("STANDBY")))
        self.worker.start()

    def _append(self, who, text):
        self.chat_log.append(f"<b style='color:#5ac8ff'>{who}:</b> {text}")

    def _on_telemetry(self, d):
        for k in ("CPU","RAM","DISK"):
            bar, val = self.metrics[k]; x = d.get(k.lower(), 0.0)
            bar.setValue(int(x)); val.setText(f"{x:.1f}%")
        self.net_up.setText(f"NET ↑ {d['net_up']:.1f} KB/s")
        self.net_dn.setText(f"NET ↓ {d['net_down']:.1f} KB/s")

    # ---------- VOICE ----------
    def _tab_voice(self):
        w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(20,20,20,20)
        h = QLabel("VOICE CONTROL"); h.setObjectName("panelTitle"); v.addWidget(h)
        tts_s = "ready" if self.voice.enabled else "unavailable (pip install pyttsx3)"
        stt_s = "ready" if _sr_ok else "unavailable (pip install SpeechRecognition pyaudio)"
        v.addWidget(QLabel(f"TTS: {tts_s}    |    STT: {stt_s}"))
        self.voice_log = QTextEdit(); self.voice_log.setReadOnly(True); v.addWidget(self.voice_log, 1)
        row = QHBoxLayout()
        b1 = QPushButton("TEST TTS"); b1.clicked.connect(lambda: self.voice.speak("Systems online, sir."))
        b2 = QPushButton("LISTEN ONCE"); b2.clicked.connect(self._listen)
        row.addWidget(b1); row.addWidget(b2); v.addLayout(row)
        return w

    def _listen(self):
        self.reactor.set_state("LISTENING"); self.voice_log.append("<i>Listening...</i>")
        def _run():
            text = self.voice.listen_once()
            if not text:
                self.voice_log.append("<i>Kuch sunai nahi diya.</i>"); self.reactor.set_state("IDLE"); return
            self.voice_log.append(f"<b>You:</b> {text}")
            try: reply = self.orch.handle(text, self._confirm)
            except Exception as e: reply = f"Error: {e}"
            self.voice_log.append(f"<b>JARVIS:</b> {reply}")
            self.voice.speak(reply); self.reactor.set_state("IDLE")
        threading.Thread(target=_run, daemon=True).start()

    # ---------- FILES ----------
    def _tab_files(self):
        w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(20,20,20,20)
        h = QLabel("FILES"); h.setObjectName("panelTitle"); v.addWidget(h)
        row = QHBoxLayout()
        self.fpath = QLineEdit(); self.fpath.setPlaceholderText("Folder path…")
        b = QPushButton("BROWSE"); b.clicked.connect(self._browse)
        l = QPushButton("LIST"); l.clicked.connect(self._list)
        row.addWidget(self.fpath, 1); row.addWidget(b); row.addWidget(l); v.addLayout(row)
        self.flist = QListWidget(); v.addWidget(self.flist, 1)
        o = QPushButton("ORGANIZE DOWNLOADS"); o.clicked.connect(self._organize); v.addWidget(o)
        return w

    def _browse(self):
        d = QFileDialog.getExistingDirectory(self, "Folder chuno")
        if d: self.fpath.setText(d)

    def _list(self):
        p = self.fpath.text().strip()
        if not p: return
        self.flist.clear()
        try:
            for item in file_list_dir(p): self.flist.addItem(item)
        except Exception as e: self.flist.addItem(f"Error: {e}")

    def _organize(self):
        self.flist.clear(); self.flist.addItem(file_organize_downloads())

    # ---------- VISION ----------
    def _tab_vision(self):
        w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(20,20,20,20)
        h = QLabel("VISION"); h.setObjectName("panelTitle"); v.addWidget(h)
        self.vlog = QTextEdit(); self.vlog.setReadOnly(True); v.addWidget(self.vlog, 1)
        row = QHBoxLayout()
        a = QPushButton("TAKE SCREENSHOT"); a.clicked.connect(self._shot)
        b = QPushButton("DESCRIBE SCREEN (vision model)"); b.clicked.connect(self._describe)
        row.addWidget(a); row.addWidget(b); v.addLayout(row)
        return w

    def _shot(self):
        _, err = vision_screenshot(save_to="jarvis_screenshot.png")
        self.vlog.append(err or "Saved: jarvis_screenshot.png")

    def _describe(self):
        self.vlog.append("<i>Analyzing…</i>")
        def _run(): self.vlog.append(f"<b>Analysis:</b> {vision_describe(self.orch.brain)}")
        threading.Thread(target=_run, daemon=True).start()

    # ---------- AUTOMATION ----------
    def _tab_automation(self):
        w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(20,20,20,20)
        h = QLabel("AUTOMATION"); h.setObjectName("panelTitle"); v.addWidget(h)
        self.alist = QListWidget(); v.addWidget(self.alist, 1)
        row = QHBoxLayout()
        r = QPushButton("REFRESH"); r.clicked.connect(self._refresh_tasks)
        s = QPushButton("+ SAMPLE TASK (5s)"); s.clicked.connect(self._add_task)
        row.addWidget(r); row.addWidget(s); v.addLayout(row)
        return w

    def _refresh_tasks(self):
        self.alist.clear()
        for t in self.orch.scheduler.list_tasks():
            self.alist.addItem(f"{t['id']}  {t['name']}  in {t['in']:.0f}s")

    def _add_task(self):
        def fn(): self.voice.speak("Scheduled task fire hua")
        tid = self.orch.scheduler.schedule("Sample reminder", fn, 5)
        self.alist.addItem(f"{tid}  Sample reminder  in 5s")

    # ---------- MEMORY ----------
    def _tab_memory(self):
        w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(20,20,20,20)
        h = QLabel("MEMORY"); h.setObjectName("panelTitle"); v.addWidget(h)
        self.mlist = QListWidget(); v.addWidget(self.mlist, 1)
        row = QHBoxLayout()
        self.msearch = QLineEdit(); self.msearch.setPlaceholderText("Search memories…")
        b = QPushButton("SEARCH"); b.clicked.connect(self._search_mem)
        row.addWidget(self.msearch, 1); row.addWidget(b); v.addLayout(row)
        self._search_mem(); return w

    def _search_mem(self):
        q = self.msearch.text().strip(); self.mlist.clear()
        if not q:
            for k, val in self.orch.memory.recall(): self.mlist.addItem(f"{k} = {val}")
        else:
            for role, content, _ in self.orch.memory.search(q):
                self.mlist.addItem(f"[{role}] {content[:100]}")

    # ---------- MOBILE ----------
    def _tab_mobile(self):
        w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(20,20,20,20)
        h = QLabel("MOBILE BRIDGE"); h.setObjectName("panelTitle"); v.addWidget(h)
        self.moblog = QTextEdit(); self.moblog.setReadOnly(True); v.addWidget(self.moblog, 1)
        b = QPushButton("START MOBILE SERVER (127.0.0.1:8765)"); b.clicked.connect(self._start_mobile); v.addWidget(b)
        return w

    def _start_mobile(self):
        if not _mobile_ok:
            self.moblog.append("FastAPI / uvicorn install nahi hai."); return
        try:
            run, tok = mobile_build(self.orch.telemetry,
                                    lambda cmd: self.orch.handle(cmd, lambda q: True),
                                    self.settings)
            run()
            self.moblog.append("Server: http://127.0.0.1:8765")
            self.moblog.append(f"Token file: jarvis_mobile_token.txt  ({tok[:8]}…)")
        except Exception as e: self.moblog.append(f"Error: {e}")

    # ---------- SETTINGS (with Twilio fields) ----------
    def _tab_settings(self):
        w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(20, 20, 20, 20); v.setSpacing(12)
        h = QLabel("SETTINGS"); h.setObjectName("panelTitle"); v.addWidget(h)

        f = QFrame(); f.setObjectName("panel")
        fv = QVBoxLayout(f); fv.setSpacing(10); fv.setContentsMargins(16,16,16,16)

        def title(text):
            lbl = QLabel(text); lbl.setStyleSheet("color:#5ac8ff;font-weight:bold;letter-spacing:1px;")
            return lbl

        # --- AI Provider ---
        fv.addWidget(title("AI PROVIDER"))
        self.s_provider = QComboBox()
        for key, p in PROVIDERS.items():
            self.s_provider.addItem(p["label"], key)
        current = self.settings.get("provider", "ollama")
        idx = self.s_provider.findData(current)
        if idx >= 0: self.s_provider.setCurrentIndex(idx)
        self.s_provider.currentIndexChanged.connect(self._on_provider_changed)
        fv.addWidget(self.s_provider)

        # --- Model ---
        fv.addWidget(title("MODEL"))
        self.s_model = QComboBox(); self.s_model.setEditable(True); self.s_model.setInsertPolicy(QComboBox.NoInsert)
        fv.addWidget(self.s_model)

        # --- API Key ---
        fv.addWidget(title("API KEY"))
        key_row = QHBoxLayout()
        self.s_apikey = QLineEdit(self.settings.get("api_key", ""))
        self.s_apikey.setEchoMode(QLineEdit.Password)
        self.s_show = QPushButton("SHOW"); self.s_show.setCheckable(True); self.s_show.setFixedWidth(80)
        def toggle_pw():
            self.s_apikey.setEchoMode(QLineEdit.Normal if self.s_show.isChecked() else QLineEdit.Password)
            self.s_show.setText("HIDE" if self.s_show.isChecked() else "SHOW")
        self.s_show.clicked.connect(toggle_pw)
        key_row.addWidget(self.s_apikey, 1); key_row.addWidget(self.s_show)
        fv.addLayout(key_row)

        # --- Base URL ---
        fv.addWidget(title("BASE URL"))
        self.s_baseurl = QLineEdit(self.settings.get("base_url", ""))
        fv.addWidget(self.s_baseurl)

        # --- Twilio Section ---
        fv.addWidget(title("TWILIO (Urgent Call)"))
        fv.addWidget(QLabel("SID"))
        self.s_twilio_sid = QLineEdit(self.settings.get("twilio_sid", ""))
        fv.addWidget(self.s_twilio_sid)
        fv.addWidget(QLabel("Auth Token"))
        self.s_twilio_auth = QLineEdit(self.settings.get("twilio_auth", ""))
        self.s_twilio_auth.setEchoMode(QLineEdit.Password)
        fv.addWidget(self.s_twilio_auth)
        fv.addWidget(QLabel("Twilio Number (from_)"))
        self.s_twilio_from = QLineEdit(self.settings.get("twilio_from", ""))
        fv.addWidget(self.s_twilio_from)
        fv.addWidget(QLabel("My Phone (to)"))
        self.s_my_phone = QLineEdit(self.settings.get("my_phone", ""))
        fv.addWidget(self.s_my_phone)

        # --- Save / Test ---
        save_btn = QPushButton("  SAVE SETTINGS  "); save_btn.clicked.connect(self._save_settings)
        fv.addWidget(save_btn)
        test_btn = QPushButton("  TEST CONNECTION  "); test_btn.clicked.connect(self._test_connection)
        fv.addWidget(test_btn)

        v.addWidget(f)
        self.s_status = QLabel("")
        self.s_status.setStyleSheet("color:#5ac8ff;padding:6px;"); self.s_status.setWordWrap(True)
        v.addWidget(self.s_status); v.addStretch()
        self._apply_provider_ui(current, keep_current=True)
        return w

    def _on_provider_changed(self, _index):
        provider_key = self.s_provider.currentData()
        self._apply_provider_ui(provider_key, keep_current=False)

    def _apply_provider_ui(self, provider_key, keep_current: bool):
        preset = PROVIDERS.get(provider_key)
        if not preset: return
        self.s_baseurl.setText(preset["base_url"])
        self.s_model.blockSignals(True)
        self.s_model.clear()
        self.s_model.addItems(preset["models"])
        if keep_current:
            saved_model = self.settings.get("model")
            if saved_model and saved_model in preset["models"]:
                self.s_model.setCurrentText(saved_model)
            elif saved_model:
                self.s_model.setEditText(saved_model)
            else:
                self.s_model.setCurrentIndex(0)
        else:
            self.s_model.setCurrentIndex(0)
        self.s_model.blockSignals(False)
        self.s_apikey.setPlaceholderText(preset["key_hint"])

    def _save_settings(self):
        provider_key = self.s_provider.currentData() or "ollama"
        model = self.s_model.currentText().strip() or PROVIDERS[provider_key]["models"][0]
        api_key = self.s_apikey.text().strip()
        base_url = self.s_baseurl.text().strip() or PROVIDERS[provider_key]["base_url"]

        self.settings.set("provider", provider_key)
        self.settings.set("model", model)
        self.settings.set("api_key", api_key)
        self.settings.set("base_url", base_url)
        # Twilio
        self.settings.set("twilio_sid", self.s_twilio_sid.text().strip())
        self.settings.set("twilio_auth", self.s_twilio_auth.text().strip())
        self.settings.set("twilio_from", self.s_twilio_from.text().strip())
        self.settings.set("my_phone", self.s_my_phone.text().strip())
        self.settings.save()
        self.orch.brain.history.clear()
        self.s_status.setText("✔ Settings saved.")

    def _test_connection(self):
        self._save_settings()
        self.s_status.setText("Testing connection…")
        def _run():
            try:
                self.orch.brain.chat("Say OK.")
                self.s_status.setText("✔ Connection OK — AI is live")
            except Exception as e:
                self.s_status.setText(f"✗ Failed: {e}")
        threading.Thread(target=_run, daemon=True).start()


# ─────────────────────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────────────────────
def main():
    app = QApplication(sys.argv)
    app.setApplicationName("JARVIS")
    w = MainWindow(); w.show()
    def _shutdown():
        try: w.monitor.stop()
        except Exception: pass
        try: w.orch.scheduler.stop()
        except Exception: pass
    app.aboutToQuit.connect(_shutdown)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
