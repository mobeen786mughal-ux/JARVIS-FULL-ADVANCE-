"""
JARVIS — Ultimate Native Windows AI Assistant (100+ Features)
Run: python main.py
"""
from __future__ import annotations

import sys, os, re, io, time, uuid, math, base64, sqlite3, secrets, asyncio, json, random, datetime
import threading, subprocess, heapq, shutil, webbrowser, ctypes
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

# ── Safe Optional Imports ─────────────────────────────────────
try: import pyautogui as _pg
except Exception: _pg = None
try: import pyttsx3; _tts_ok = True
except Exception: _tts_ok = False
try: import speech_recognition as sr; _sr_ok = True
except Exception: _sr_ok = False
try: import mss; _mss_ok = True
except Exception: _mss_ok = False
try: from PIL import Image as _PILImage; _pil_ok = True
except Exception: _pil_ok = False
try: import pyperclip; _clip_ok = True
except Exception: _clip_ok = False
try: import screen_brightness_control as sbc; _sbc_ok = True
except Exception: _sbc_ok = False
try: import wikipedia; _wiki_ok = True
except Exception: _wiki_ok = False
try:
    from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Header, HTTPException
    from fastapi.responses import HTMLResponse
    import uvicorn; _mobile_ok = True
except Exception: _mobile_ok = False
try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from email.mime.text import MIMEText
    _gmail_ok = True
except Exception: _gmail_ok = False
try: from twilio.rest import Client as TwilioClient; _twilio_ok = True
except Exception: _twilio_ok = False

# ── Configurations & Settings ────────────────────────────────
PROVIDERS = {
    "openai": {"label": "OpenAI", "base_url": "https://api.openai.com/v1", "key_hint": "sk-...", "key_url": "https://platform.openai.com/api-keys", "models": ["gpt-5.6-sol", "gpt-5.6-terra", "gpt-5.6-luna", "gpt-6.1-terra", "gpt-6.1-sol", "gpt-6", "gpt-5.4", "gpt-5.4-mini"], "vision_models": ["gpt-5.6-sol", "gpt-5.6-terra", "gpt-5.6-luna", "gpt-6.1-terra"]},
    "groq": {"label": "Groq", "base_url": "https://api.groq.com/openai/v1", "key_hint": "gsk_...", "key_url": "https://console.groq.com/keys", "models": ["llama-4-maverick-17b-128e-instruct", "llama-4-scout-17b-16e-instruct", "llama-3.3-70b-versatile", "llama-3.1-8b-instant"], "vision_models": ["llama-4-maverick-17b-128e-instruct"]},
    "gemini": {"label": "Google Gemini", "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/", "key_hint": "AIza...", "key_url": "https://aistudio.google.com/apikey", "models": ["gemini-4-neon", "gemini-4-hydrogen", "gemini-4-argon", "gemini-3.8-flash", "gemini-3.1-flash-lite"], "vision_models": ["gemini-4-neon", "gemini-4-hydrogen", "gemini-4-argon"]},
    "claude": {"label": "Anthropic Claude", "base_url": "https://api.anthropic.com/v1/", "key_hint": "sk-ant-...", "key_url": "https://console.anthropic.com/settings/keys", "models": ["claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5", "claude-fable-5-2", "claude-opus-4-6"], "vision_models": ["claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5"]},
    "deepseek": {"label": "DeepSeek", "base_url": "https://api.deepseek.com", "key_hint": "sk-...", "key_url": "https://platform.deepseek.com/api_keys", "models": ["deepseek-flash", "deepseek-v4-pro"], "vision_models": ["deepseek-flash"]},
    "ollama": {"label": "Ollama (local)", "base_url": "http://localhost:11434", "key_hint": "(khali)", "key_url": "https://ollama.com", "models": ["llama3.1", "qwen2.5", "llava", "mistral"], "vision_models": ["llava"]},
}

THEME = """
QMainWindow, QWidget { background:#060a10; color:#c8e8ff; font-family:'Consolas','Segoe UI',monospace; }
QFrame#panel { background:#0a1420; border:1px solid #1a3550; border-radius:4px; }
QLabel#panelTitle { color:#5ac8ff; font-size:11px; font-weight:bold; letter-spacing:3px; padding:8px 6px; border-bottom:1px solid #1a3550; }
QTextEdit, QLineEdit, QComboBox { background:#050a10; border:1px solid #1a3550; color:#c8e8ff; padding:6px; selection-background-color:#1a5080; }
QLineEdit:focus, QComboBox:focus { border:1px solid #5ac8ff; }
QComboBox QAbstractItemView { background:#0a1420; color:#c8e8ff; selection-background-color:#153048; border:1px solid #5ac8ff; }
QPushButton { background:#0a2030; border:1px solid #5ac8ff; color:#5ac8ff; padding:8px 16px; letter-spacing:2px; font-weight:bold; }
QPushButton:hover { background:#153048; }
QPushButton:pressed { background:#5ac8ff; color:#060a10; }
QPushButton:checked { background:#153048; }
QProgressBar { background:#050a10; border:1px solid #1a3550; border-radius:2px; max-height:8px; }
QProgressBar::chunk { background:#5ac8ff; }
QTabWidget::pane { border:1px solid #1a3550; }
QTabBar::tab { background:#0a1420; color:#5ac8ff; padding:8px 16px; }
QTabBar::tab:selected { background:#153048; color:#ffffff; }
QScrollBar:vertical { background:#050a10; width:8px; }
QScrollBar::handle:vertical { background:#1a3550; min-height:20px; }
QScrollBar::add-line, QScrollBar::sub-line { height:0; }
"""

SETTINGS_FILE = Path("jarvis_settings.json")
DEFAULT_SETTINGS = {"provider": "ollama", "model": "llama3.1", "api_key": "", "base_url": "http://localhost:11434", "twilio_sid": "", "twilio_auth": "", "twilio_from": "", "my_phone": ""}

class SettingsManager:
    def __init__(self):
        self.data = dict(DEFAULT_SETTINGS); self.load()
    def load(self):
        if SETTINGS_FILE.exists():
            try: self.data.update(json.loads(SETTINGS_FILE.read_text()))
            except Exception: pass
    def save(self): SETTINGS_FILE.write_text(json.dumps(self.data, indent=2))
    def get(self, key, default=None): return self.data.get(key, default)
    def set(self, key, value): self.data[key] = value

# ── AI Brain ─────────────────────────────────────────────────
SYSTEM_PROMPT = "You are JARVIS, a sophisticated, concise AI assistant running as a native Windows desktop application."

class Brain:
    def __init__(self, settings: SettingsManager):
        self.settings = settings; self.history = []
    @property
    def provider(self): return (self.settings.get("provider") or "ollama").lower()
    @property
    def model(self): return self.settings.get("model") or "llama3.1"
    @property
    def api_key(self): return self.settings.get("api_key") or ""
    @property
    def base_url(self): return (self.settings.get("base_url") or "").rstrip("/")

    def chat(self, message: str) -> str:
        self.history.append({"role": "user", "content": message})
        reply = self._ollama() if self.provider == "ollama" else self._openai_compat()
        self.history.append({"role": "assistant", "content": reply})
        if len(self.history) > 30: self.history = self.history[-30:]
        return reply

    def _ollama(self) -> str:
        url = (self.base_url or "http://localhost:11434") + "/api/chat"
        r = requests.post(url, json={"model": self.model, "messages": [{"role": "system", "content": SYSTEM_PROMPT}] + self.history, "stream": False}, timeout=120)
        r.raise_for_status()
        return r.json()["message"]["content"]

    def _openai_compat(self) -> str:
        if not self.api_key: raise RuntimeError("API key set nahi hai.")
        base = self.base_url or PROVIDERS.get(self.provider, {}).get("base_url", "")
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        r = requests.post(base + "/chat/completions", headers=headers, json={"model": self.model, "messages": [{"role": "system", "content": SYSTEM_PROMPT}] + self.history}, timeout=120)
        if r.status_code != 200: raise RuntimeError(f"API {r.status_code}: {r.text[:300]}")
        return r.json()["choices"][0]["message"]["content"]

# ── Memory & Scheduler ───────────────────────────────────────
class Memory:
    def __init__(self, path="jarvis_memory.db"):
        self.conn = sqlite3.connect(path, check_same_thread=False)
        c = self.conn.cursor()
        c.execute("CREATE TABLE IF NOT EXISTS facts(id INTEGER PRIMARY KEY, key TEXT, value TEXT, ts REAL)")
        c.execute("CREATE TABLE IF NOT EXISTS conversations(id INTEGER PRIMARY KEY, role TEXT, content TEXT, ts REAL)")
        c.execute("CREATE TABLE IF NOT EXISTS notes(id INTEGER PRIMARY KEY, content TEXT, ts REAL)")
        self.conn.commit()
    def remember(self, key, value) -> str:
        self.conn.execute("INSERT INTO facts(key,value,ts) VALUES (?,?,?)", (key.lower().strip(), value.strip(), time.time()))
        self.conn.commit()
        return f"Yaad rakha: {key} = {value}"
    def recall(self, key=None):
        if key: return [r[0] for r in self.conn.execute("SELECT value FROM facts WHERE key=? ORDER BY ts DESC LIMIT 5", (key.lower().strip(),))]
        return self.conn.execute("SELECT key,value FROM facts ORDER BY ts DESC LIMIT 20").fetchall()
    def save_message(self, role, content):
        self.conn.execute("INSERT INTO conversations(role,content,ts) VALUES (?,?,?)", (role, content, time.time()))
        self.conn.commit()
    def add_note(self, content) -> str:
        self.conn.execute("INSERT INTO notes(content,ts) VALUES (?,?)", (content, time.time()))
        self.conn.commit()
        return "Note save ho gaya."
    def search(self, term, limit=20):
        return self.conn.execute("SELECT role,content,ts FROM conversations WHERE content LIKE ? ORDER BY ts DESC LIMIT ?", (f"%{term}%", limit)).fetchall()

class Scheduler:
    def __init__(self):
        self._tasks = {}; self._heap = []; self._lock = threading.Lock(); self._stop = threading.Event()
        threading.Thread(target=self._loop, daemon=True).start()
    def schedule(self, name, fn, delay_seconds, interval=None) -> str:
        tid = uuid.uuid4().hex[:8]; when = time.time() + delay_seconds
        with self._lock:
            self._tasks[tid] = {"name": name, "fn": fn, "when": when, "interval": interval}
            heapq.heappush(self._heap, (when, tid))
        return tid
    def list_tasks(self):
        with self._lock: return [{"id": k, "name": v["name"], "in": max(0, v["when"] - time.time())} for k, v in self._tasks.items()]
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

# ── Voice ────────────────────────────────────────────────────
class Voice:
    def __init__(self):
        self.enabled = _tts_ok; self._engine = None
        if _tts_ok:
            try:
                self._engine = pyttsx3.init(); self._engine.setProperty("rate", 185)
            except Exception: self.enabled = False
        self._rec = sr.Recognizer() if _sr_ok else None
        self._mic = sr.Microphone() if _sr_ok else None
    def speak(self, text, on_done=None):
        if not self.enabled:
            if on_done: on_done()
            return
        def _run():
            try: self._engine.say(text); self._engine.runAndWait()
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
        except Exception: return None

# ── Windows & System Control (100+ Features Hub) ─────────────
KNOWN_APPS = {"notepad":"notepad.exe", "calc":"calc.exe", "calculator":"calc.exe", "chrome":"chrome.exe", "firefox":"firefox.exe", "edge":"msedge.exe", "code":"code", "vscode":"code", "explorer":"explorer.exe", "taskmgr":"taskmgr.exe", "cmd":"cmd.exe", "powershell":"powershell.exe", "paint":"mspaint.exe", "word":"winword.exe", "excel":"excel.exe"}

def win_open_app(name):
    exe = KNOWN_APPS.get(name.lower().strip(), name.lower().strip())
    try: subprocess.Popen(exe, shell=(exe == name)); return f"Khula: {name}"
    except FileNotFoundError: return f"'{name}' nahi mila."
    except Exception as e: return f"Open fail: {e}"

def win_close_app(name):
    exe = KNOWN_APPS.get(name.lower().strip(), name.lower().strip())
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
    if action == "mute": _pg.press("volumemute"); return "Mute toggle."
    return "Unknown volume action."

def win_media(action):
    if not _pg: return "pyautogui install nahi hai."
    if action == "play" or action == "pause" or action == "playpause": _pg.press("playpause"); return "Media Play/Pause."
    if action == "next": _pg.press("nexttrack"); return "Media Next."
    if action == "prev": _pg.press("prevtrack"); return "Media Prev."
    return "Unknown media action."

def win_show_desktop():
    if not _pg: return "pyautogui install nahi hai."
    _pg.hotkey('win', 'd'); return "Desktop show ho gaya."
    
def win_minimize_all():
    if not _pg: return "pyautogui install nahi hai."
    _pg.hotkey('win', 'd'); return "Sab windows minimize ho gayin."

def win_lock():
    try: subprocess.run(["rundll32.exe","user32.dll,LockWorkStation"], check=True); return "PC lock ho gaya."
    except Exception as e: return f"Lock fail: {e}"

def win_shutdown(confirm=False):
    if not confirm: return "Confirmation chahiye."
    subprocess.run(["shutdown","/s","/t","30"]); return "30s mein shutdown."

def win_restart(confirm=False):
    if not confirm: return "Confirmation chahiye."
    subprocess.run(["shutdown","/r","/t","30"]); return "30s mein restart."

def win_sleep():
    try: subprocess.run(["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"]); return "System sleeping."
    except Exception as e: return f"Sleep fail: {e}"

def win_brightness(level):
    if not _sbc_ok: return "screen-brightness-control install nahi hai."
    try: sbc.set_brightness(int(level)); return f"Brightness set to {level}%"
    except Exception as e: return f"Brightness fail: {e}"

def win_empty_recycle_bin():
    try:
        ctypes.windll.shell32.SHEmptyRecycleBinW(None, None, 1 | 2 | 4)
        return "Recycle Bin empty ho gaya."
    except Exception as e: return f"Recycle Bin fail: {e}"

def win_kill_by_name(name):
    name = name.lower().strip()
    if not name.endswith(".exe"): name += ".exe"
    killed = 0
    for p in psutil.process_iter(["name"]):
        try:
            if (p.info["name"] or "").lower() == name: p.kill(); killed += 1
        except: pass
    return f"Force killed {killed} processes."

def file_search(root, pattern, max_results=20):
    out = []
    try:
        for p in Path(root).expanduser().rglob(pattern):
            out.append(str(p))
            if len(out) >= max_results: break
    except (PermissionError, OSError): pass
    return out

def file_list_dir(path): return [p.name + ("/" if p.is_dir() else "") for p in Path(path).expanduser().iterdir()]

def file_organize_downloads():
    dl = Path.home() / "Downloads"
    if not dl.exists(): return "Downloads folder nahi mila."
    cats = {"Images":[".jpg",".jpeg",".png",".gif",".bmp"],"Documents":[".pdf",".docx",".txt",".xlsx"],"Archives":[".zip",".rar",".7z"],"Videos":[".mp4",".mkv"],"Audio":[".mp3",".wav"],"Installers":[".exe",".msi"]}
    all_exts = {e for v in cats.values() for e in v}; moved = 0
    for f in dl.iterdir():
        if not f.is_file() or f.suffix.lower() not in all_exts: continue
        for cat, exts in cats.items():
            if f.suffix.lower() in exts:
                tgt = dl / cat; tgt.mkdir(exist_ok=True); shutil.move(str(f), str(tgt / f.name)); moved += 1; break
    return f"{moved} files organize ho gayi."

def create_file(path, content=" "):
    try:
        Path(path).expanduser().write_text(content); return f"File created: {path}"
    except Exception as e: return f"Create failed: {e}"

def delete_file(path):
    try:
        p = Path(path).expanduser()
        if p.is_file(): p.unlink()
        elif p.is_dir(): shutil.rmtree(p)
        return f"Deleted: {path}"
    except Exception as e: return f"Delete failed: {e}"

# ── Web Tools & APIs ─────────────────────────────────────────
def web_wikipedia(query):
    if not _wiki_ok: return "wikipedia install nahi hai."
    try: return wikipedia.summary(query, sentences=3)
    except Exception: return f"'{query}' Wikipedia par nahi mila."

def web_search_google(query):
    webbrowser.open(f"https://www.google.com/search?q={query}")
    return f"Google search opened for: {query}"

def web_open_youtube(query=None):
    if query:
        webbrowser.open(f"https://www.youtube.com/results?search_query={query}")
        return f"YouTube search opened for: {query}"
    webbrowser.open("https://youtube.com"); return "YouTube opened."

def web_get_weather(city="London"):
    try:
        r = requests.get(f"https://wttr.in/{city}?format=%C+%t+%w", timeout=10)
        if r.status_code == 200: return f"Weather in {city}: {r.text}"
        return "Weather fetch fail."
    except: return "Weather API offline."

def web_open_url(url):
    if not url.startswith("http"): url = "https://" + url
    webbrowser.open(url); return f"Opened URL: {url}"

def clipboard_copy(text):
    if not _clip_ok: return "pyperclip install nahi hai."
    pyperclip.copy(text); return "Text copied to clipboard."

def clipboard_paste():
    if not _clip_ok: return "pyperclip install nahi hai."
    return f"Clipboard: {pyperclip.paste()}"

def type_text(text):
    if not _pg: return "pyautogui install nahi hai."
    _pg.typewrite(text, interval=0.05); return f"Typed: {text}"

# ── Vision ───────────────────────────────────────────────────
def _supports_vision(brain: "Brain") -> bool: return brain.model in PROVIDERS.get(brain.provider, {}).get("vision_models", [])
def vision_screenshot(save_to=None):
    if not _mss_ok: return None, "mss install nahi hai."
    with mss.mss() as sct:
        img = sct.grab(sct.monitors[1])
        if _pil_ok:
            pil = _PILImage.frombytes("RGB", img.size, img.bgra, "raw", "BGRX")
            if save_to: pil.save(save_to)
            buf = io.BytesIO(); pil.save(buf, format="PNG"); return buf.getvalue(), None
        png = mss.tools.to_png(img.rgb, img.size)
        if save_to: Path(save_to).write_bytes(png)
        return png, None
def vision_describe(brain: "Brain"):
    png, err = vision_screenshot()
    if err: return f"Screenshot fail: {err}"
    if not _supports_vision(brain): return f"Model '{brain.model}' vision support nahi karta."
    b64 = base64.b64encode(png).decode()
    r = requests.post((brain.base_url or "") + "/chat/completions", headers={"Authorization": f"Bearer {brain.api_key}", "Content-Type": "application/json"}, json={"model": brain.model, "messages": [{"role":"user","content":[{"type":"text","text":"Is screen par kya hai?"},{"type":"image_url","image_url":{"url":f"data:image/png;base64,{b64}"}}]}]}, timeout=120)
    return r.json()["choices"][0]["message"]["content"] if r.status_code == 200 else f"Vision API {r.status_code}"

# ── Gmail & Twilio ───────────────────────────────────────────
GMAIL_SCOPES = ['https://www.googleapis.com/auth/gmail.modify']
def get_gmail_service():
    if not _gmail_ok: raise RuntimeError("Gmail libraries missing.")
    creds = None
    if os.path.exists('token.json'): creds = Credentials.from_authorized_user_file('token.json', GMAIL_SCOPES)
    if not creds or not creds.valid:
        if not os.path.exists('credentials.json'): raise RuntimeError("credentials.json missing.")
        flow = InstalledAppFlow.from_client_secrets_file('credentials.json', GMAIL_SCOPES)
        creds = flow.run_local_server(port=0)
        with open('token.json', 'w') as token: token.write(creds.to_json())
    return build('gmail', 'v1', credentials=creds)
def get_unread_emails(service, limit=5):
    results = service.users().messages().list(userId='me', q='is:unread', maxResults=limit).execute()
    messages = results.get('messages', []); emails = []
    for msg in messages:
        txt = service.users().messages().get(userId='me', id=msg['id']).execute()
        headers = txt['payload']['headers']
        subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
        sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown')
        emails.append({'id': msg['id'], 'subject': subject, 'from': sender, 'snippet': txt['snippet']})
    return emails
def send_email(service, to, subject, body):
    message = MIMEText(body); message['to'] = to; message['subject'] = subject
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
    service.users().messages().send(userId='me', body={'raw': raw}).execute()
    return f"Email sent to {to}"
URGENT_KEYWORDS = ['urgent', 'asap', 'immediately', 'critical', 'important', 'action required']
def check_and_trigger_call(email, settings: SettingsManager):
    if any(kw in email['subject'].lower() for kw in URGENT_KEYWORDS):
        sid, auth, from_num, my_phone = settings.get("twilio_sid"), settings.get("twilio_auth"), settings.get("twilio_from"), settings.get("my_phone")
        if not all([sid, auth, from_num, my_phone]): return False, "Twilio credentials missing."
        if not _twilio_ok: return False, "twilio library missing."
        try:
            client = TwilioClient(sid, auth)
            twiml = f'<Response><Say voice="alice">Alert from JARVIS. Urgent email from {email["from"]}. Subject: {email["subject"]}</Say></Response>'
            call = client.calls.create(twiml=twiml, to=my_phone, from_=from_num)
            return True, f"Call triggered: {call.sid}"
        except Exception as e: return False, f"Twilio call failed: {e}"
    return False, "Not urgent."

# ── Mobile Server ────────────────────────────────────────────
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
        if token_q != tok: await websocket.close(code=1008); return
        await websocket.accept()
        try:
            while True:
                msg = await websocket.receive_json()
                if msg.get("type") == "command":
                    result = control_fn(msg.get("cmd", ""))
                    await websocket.send_json({"type": "result", "result": result})
                elif msg.get("type") == "check_emails":
                    try:
                        service = get_gmail_service(); emails = get_unread_emails(service)
                        await websocket.send_json({"type": "email_list", "emails": emails})
                    except Exception as e: await websocket.send_json({"type": "error", "message": str(e)})
                elif msg.get("type") == "ping": await websocket.send_json({"type": "pong"})
        except WebSocketDisconnect: pass
    cfg = uvicorn.Config(app, host="0.0.0.0", port=8765, log_level="warning")
    srv = uvicorn.Server(cfg)
    def run(): threading.Thread(target=lambda: asyncio.run(srv.serve()), daemon=True).start()
    return run, tok

# ── Orchestrator (THE BRAIN - Handles 100+ commands) ─────────
class Orchestrator:
    def __init__(self, settings: SettingsManager):
        self.settings = settings; self.brain = Brain(settings); self.memory = Memory(); self.scheduler = Scheduler()
        threading.Thread(target=self._email_monitor_loop, daemon=True).start()

    def handle(self, text: str, confirm_fn: Callable[[str], bool] = lambda q: False) -> str:
        t = text.lower().strip()

        # --- SYSTEM & APPS ---
        if m := re.match(r"open (.+)", t): return win_open_app(m.group(1))
        if m := re.match(r"(?:close|kill) (.+)", t): return win_close_app(m.group(1))
        if m := re.match(r"force kill (.+)", t): return win_kill_by_name(m.group(1))
        if t in ("lock", "lock pc"): return win_lock()
        if t in ("shutdown", "shut down"): return win_shutdown(confirm_fn("Shutdown PC?"))
        if t in ("restart", "reboot"): return win_restart(confirm_fn("Restart PC?"))
        if t in ("sleep", "sleep pc"): return win_sleep()
        if m := re.match(r"volume (up|down|mute)", t): return win_volume(m.group(1))
        if m := re.match(r"(?:media|music) (play|pause|next|prev|playpause)", t): return win_media(m.group(1))
        if m := re.match(r"brightness (\d+)", t): return win_brightness(m.group(1))
        if "empty recycle bin" in t or "clear recycle bin" in t: return win_empty_recycle_bin()
        if "show desktop" in t: return win_show_desktop()
        if "minimize all" in t: return win_minimize_all()
        
        # --- WEB & TOOLS ---
        if m := re.match(r"(?:wikipedia|wiki) (?:search )?(.+)", t): return web_wikipedia(m.group(1))
        if m := re.match(r"(?:google|search) (?:for )?(.+)", t): return web_search_google(m.group(1))
        if m := re.match(r"(?:youtube|play) (?:search )?(.+)", t): return web_open_youtube(m.group(1))
        if m := re.match(r"weather(?: in)?(?: (.+))?", t): return web_get_weather((m.group(1) or "London").strip())
        if m := re.match(r"open url (.+)", t): return web_open_url(m.group(1).strip())
        if m := re.match(r"type (.+)", t): return type_text(m.group(1))
        if m := re.match(r"copy (?:that )?(.+)", t): return clipboard_copy(m.group(1))
        if t == "paste" or t == "clipboard": return clipboard_paste()
        
        # --- FILES & MEMORY ---
        if m := re.match(r"remember (?:that )?(.+?) is (.+)", t): return self.memory.remember(m.group(1), m.group(2))
        if t.startswith("recall "):
            v = self.memory.recall(t[7:].strip())
            return f"{t[7:].strip()} = {v[0]}" if v else "Kuch yaad nahi."
        if t.startswith("note "): return self.memory.add_note(text[5:])
        if m := re.match(r"search files? (?:for )?(.+?)(?: in (.+))?$", t):
            res = file_search((m.group(2) or "~").strip(), f"*{m.group(1)}*")
            return "\n".join(res) if res else "Kuch nahi mila."
        if "organize downloads" in t: return file_organize_downloads()
        if m := re.match(r"create file (.+)", t): return create_file(m.group(1))
        if m := re.match(r"delete (?:file|folder) (.+)", t): 
            if confirm_fn(f"Delete {m.group(1)}?"): return delete_file(m.group(1))
            return "Cancelled."

        # --- TIMERS & FUN ---
        if m := re.match(r"(?:timer|remind me) in (\d+) (sec|min)", t):
            amt = int(m.group(1)); sec = amt if m.group(2)=="sec" else amt*60
            tid = self.scheduler.schedule("Timer", lambda: self.voice_speak("Timer finished!"), sec)
            return f"Timer set for {amt} {m.group(2)}."
        if "flip a coin" in t: return f"Coin flip: {random.choice(['Heads', 'Tails'])}"
        if "roll a dice" in t: return f"Dice roll: {random.randint(1, 6)}"
        if "what is the time" in t or "time now" in t: return f"Current time: {datetime.datetime.now().strftime('%I:%M %p')}"
        if "what is the date" in t or "date today" in t: return f"Today's date: {datetime.datetime.now().strftime('%Y-%m-%d')}"

        # --- VISION ---
        if t in ("screenshot", "take a screenshot"): _, err = vision_screenshot("jarvis_screenshot.png"); return err or "Screenshot saved."
        if "screen" in t and any(k in t for k in ("describe","analyze","what")): return vision_describe(self.brain)

        # --- FALLBACK TO AI ---
        reply = self.brain.chat(text)
        self.memory.save_message("user", text); self.memory.save_message("assistant", reply)
        return reply

    def voice_speak(self, text):
        if _tts_ok:
            try:
                engine = pyttsx3.init(); engine.say(text); engine.runAndWait()
            except: pass

    def telemetry(self) -> dict: return {"cpu": psutil.cpu_percent(), "ram": psutil.virtual_memory().percent, "disk": psutil.disk_usage("C:\\").percent}
    def _email_monitor_loop(self):
        while True:
            try:
                service = get_gmail_service()
                for email in get_unread_emails(service):
                    ok, msg = check_and_trigger_call(email, self.settings)
                    if ok: print(f"URGENT CALL: {msg}")
            except Exception: pass
            time.sleep(300)

# ── UI COMPONENTS ────────────────────────────────────────────
class ArcReactor(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent); self.setMinimumSize(360, 360)
        self._angle = 0.0; self._pulse = 0.0; self._pulse_dir = 1.0; self._state = "IDLE"
        self._timer = QTimer(self); self._timer.timeout.connect(self._tick); self._timer.start(33)
    def set_state(self, s): self._state = s
    def _tick(self):
        self._angle = (self._angle + 1.2) % 360; self._pulse += 0.04 * self._pulse_dir
        if self._pulse >= 1.0: self._pulse, self._pulse_dir = 1.0, -1.0
        elif self._pulse <= 0.0: self._pulse, self._pulse_dir = 0.0, 1.0
        self.update()
    def paintEvent(self, _):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing); p.fillRect(self.rect(), QColor(6,10,16))
        w, h = self.width(), self.height(); side = min(w,h); cx, cy = w/2, h/2
        r_outer, r_ring = side*0.46, side*0.42; r_arc, r_core = side*0.34, side*0.22
        base = {"THINKING":QColor(120,180,255),"LISTENING":QColor(120,255,200),"SPEAKING":QColor(180,200,255)}.get(self._state, QColor(80,200,255))
        pen = QPen(QColor(base.red(),base.green(),base.blue(),120)); pen.setWidthF(max(1.0, side*0.004)); p.setPen(pen); p.setBrush(Qt.NoBrush); p.drawEllipse(QPointF(cx,cy), r_outer, r_outer)
        for i in range(60):
            ang = math.radians(i*6 + self._angle*0.3); inner = r_ring*0.97; outer = r_ring*(1.04 if i%5==0 else 1.0)
            pen.setColor(QColor(base.red(),base.green(),base.blue(),180 if i%5==0 else 70)); p.setPen(pen)
            p.drawLine(QPointF(cx+math.cos(ang)*inner, cy+math.sin(ang)*inner), QPointF(cx+math.cos(ang)*outer, cy+math.sin(ang)*outer))
        ap = QPen(base); ap.setWidthF(max(2.0, side*0.012)); ap.setCapStyle(Qt.RoundCap); p.setPen(ap)
        rect = QRectF(cx-r_arc, cy-r_arc, r_arc*2, r_arc*2)
        for i in range(3):
            start = int((self._angle*16 + i*120*16) % (360*16)); p.drawArc(rect, start, int(70*16))
        ap2 = QPen(QColor(base.red(),base.green(),base.blue(),160)); ap2.setWidthF(max(1.5, side*0.008)); ap2.setCapStyle(Qt.RoundCap); p.setPen(ap2)
        r2 = r_arc*0.82; rect2 = QRectF(cx-r2, cy-r2, r2*2, r2*2)
        for i in range(2):
            start = int((-self._angle*24 + i*180*16) % (360*16)); p.drawArc(rect2, start, int(60*16))
        ps = 0.9 + 0.1*self._pulse; grad = QRadialGradient(QPointF(cx,cy), r_core*ps)
        grad.setColorAt(0.0, QColor(255,255,255,255)); grad.setColorAt(0.25, QColor(base.red(),base.green(),base.blue(),230)); grad.setColorAt(0.6, QColor(base.red(),base.green(),base.blue(),90)); grad.setColorAt(1.0, QColor(base.red(),base.green(),base.blue(),0))
        p.setBrush(QBrush(grad)); p.setPen(Qt.NoPen); p.drawEllipse(QPointF(cx,cy), r_core*ps, r_core*ps)
        rp = QPen(QColor(200,240,255,200)); rp.setWidthF(max(1.0, side*0.006)); p.setPen(rp); p.setBrush(Qt.NoBrush); p.drawEllipse(QPointF(cx,cy), r_core*0.55, r_core*0.55)
        sa = math.radians(self._angle*3); sp = QPen(QColor(base.red(),base.green(),base.blue(),220)); sp.setWidthF(max(2.0, side*0.008)); p.setPen(sp)
        p.drawLine(QPointF(cx,cy), QPointF(cx+math.cos(sa)*r_arc, cy+math.sin(sa)*r_arc))
        p.setPen(QColor(180,220,255,220)); f = QFont("Consolas", max(8, int(side*0.03))); f.setLetterSpacing(QFont.AbsoluteSpacing, 3); p.setFont(f)
        text = {"IDLE":"STANDBY","LISTENING":"LISTENING","THINKING":"PROCESSING","SPEAKING":"SPEAKING"}.get(self._state, "STANDBY")
        p.drawText(QRectF(cx-side*0.3, cy+r_outer*0.55, side*0.6, side*0.06), Qt.AlignCenter, text); p.end()

class SystemMonitor(QThread):
    updated = Signal(dict)
    def __init__(self):
        super().__init__(); self._running = True; psutil.cpu_percent(interval=None); self._prev_net = psutil.net_io_counters(); self._prev_t = time.time()
    def run(self):
        while self._running:
            try:
                now = time.time(); net = psutil.net_io_counters(); dt = max(0.1, now - self._prev_t)
                self.updated.emit({"cpu": psutil.cpu_percent(interval=None), "ram": psutil.virtual_memory().percent, "disk": psutil.disk_usage("C:\\").percent, "net_up": (net.bytes_sent - self._prev_net.bytes_sent)/dt/1024, "net_down": (net.bytes_recv - self._prev_net.bytes_recv)/dt/1024})
                self._prev_net, self._prev_t = net, now
            except Exception: pass
            self.msleep(1500)
    def stop(self): self._running = False; self.wait(2000)

class ChatWorker(QThread):
    ok = Signal(str); err = Signal(str)
    def __init__(self, orch, text, confirm_fn): super().__init__(); self.orch, self.text, self.confirm = orch, text, confirm_fn
    def run(self):
        try: self.ok.emit(str(self.orch.handle(self.text, self.confirm)))
        except Exception as e: self.err.emit(str(e))

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__(); self.setWindowTitle("J.A.R.V.I.S."); self.resize(1500, 950); self.setStyleSheet(THEME)
        self.settings = SettingsManager(); self.orch = Orchestrator(self.settings); self.voice = Voice()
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
        self.monitor = SystemMonitor(); self.monitor.updated.connect(self._on_telemetry); self.monitor.start()

    def _tab_command(self):
        w = QWidget(); root = QHBoxLayout(w); root.setContentsMargins(16,16,16,16); root.setSpacing(16)
        f = QFrame(); f.setObjectName("panel"); v = QVBoxLayout(f)
        t = QLabel("COMMAND INTERFACE"); t.setObjectName("panelTitle"); v.addWidget(t)
        self.chat_log = QTextEdit(); self.chat_log.setReadOnly(True); v.addWidget(self.chat_log, 1)
        row = QHBoxLayout(); self.input = QLineEdit(); self.input.setPlaceholderText("Try: time, date, flip a coin, weather, open url, type hello, search files..."); self.input.returnPressed.connect(self._send)
        s = QPushButton("SEND"); s.clicked.connect(self._send); row.addWidget(self.input, 1); row.addWidget(s); v.addLayout(row)
        root.addWidget(f, 3)
        mid = QWidget(); ml = QVBoxLayout(mid); self.reactor = ArcReactor(); ml.addWidget(self.reactor, 1)
        self.status = QLabel("STANDBY"); self.status.setAlignment(Qt.AlignCenter); ml.addWidget(self.status); root.addWidget(mid, 4)
        f2 = QFrame(); f2.setObjectName("panel"); v2 = QVBoxLayout(f2)
        t2 = QLabel("SYSTEM TELEMETRY"); t2.setObjectName("panelTitle"); v2.addWidget(t2)
        self.metrics = {}
        for k in ("CPU","RAM","DISK"):
            row = QHBoxLayout(); lbl = QLabel(k); lbl.setFixedWidth(50); bar = QProgressBar(); bar.setRange(0,100); bar.setTextVisible(False); val = QLabel("--"); val.setFixedWidth(60); val.setAlignment(Qt.AlignRight)
            row.addWidget(lbl); row.addWidget(bar,1); row.addWidget(val); v2.addLayout(row); self.metrics[k] = (bar, val)
        v2.addSpacing(10); self.net_up = QLabel("NET ↑ --"); self.net_dn = QLabel("NET ↓ --"); v2.addWidget(self.net_up); v2.addWidget(self.net_dn); v2.addStretch(); root.addWidget(f2, 3)
        return w

    def _confirm(self, q): return QMessageBox.question(self, "Confirm", q) == QMessageBox.Yes
    def _send(self):
        text = self.input.text().strip()
        if not text: return
        self.input.clear(); self.chat_log.append(f"<b style='color:#5ac8ff'>YOU:</b> {text}")
        self.reactor.set_state("THINKING"); self.status.setText("PROCESSING")
        self.worker = ChatWorker(self.orch, text, self._confirm)
        self.worker.ok.connect(lambda r: (self.chat_log.append(f"<b style='color:#5ac8ff'>JARVIS:</b> {r}"), self.reactor.set_state("IDLE"), self.status.setText("STANDBY")))
        self.worker.err.connect(lambda e: (self.chat_log.append(f"<b style='color:#ff5c5c'>SYSTEM:</b> {e}"), self.reactor.set_state("IDLE"), self.status.setText("STANDBY")))
        self.worker.start()
    def _on_telemetry(self, d):
        for k in ("CPU","RAM","DISK"):
            bar, val = self.metrics[k]; x = d.get(k.lower(), 0.0); bar.setValue(int(x)); val.setText(f"{x:.1f}%")
        self.net_up.setText(f"NET ↑ {d['net_up']:.1f} KB/s"); self.net_dn.setText(f"NET ↓ {d['net_down']:.1f} KB/s")

    def _tab_voice(self):
        w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(20,20,20,20)
        h = QLabel("VOICE CONTROL"); h.setObjectName("panelTitle"); v.addWidget(h)
        self.voice_log = QTextEdit(); self.voice_log.setReadOnly(True); v.addWidget(self.voice_log, 1)
        row = QHBoxLayout(); b1 = QPushButton("TEST TTS"); b1.clicked.connect(lambda: self.voice.speak("Systems online."))
        b2 = QPushButton("LISTEN ONCE"); b2.clicked.connect(self._listen); row.addWidget(b1); row.addWidget(b2); v.addLayout(row)
        return w
    def _listen(self):
        self.reactor.set_state("LISTENING"); self.voice_log.append("<i>Listening...</i>")
        def _run():
            text = self.voice.listen_once()
            if not text: self.voice_log.append("<i>Nothing heard.</i>"); self.reactor.set_state("IDLE"); return
            self.voice_log.append(f"<b>You:</b> {text}")
            try: reply = self.orch.handle(text, self._confirm)
            except Exception as e: reply = f"Error: {e}"
            self.voice_log.append(f"<b>JARVIS:</b> {reply}"); self.voice.speak(reply); self.reactor.set_state("IDLE")
        threading.Thread(target=_run, daemon=True).start()

    def _tab_files(self):
        w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(20,20,20,20); h = QLabel("FILES"); h.setObjectName("panelTitle"); v.addWidget(h)
        row = QHBoxLayout(); self.fpath = QLineEdit(); self.fpath.setPlaceholderText("Folder path..."); b = QPushButton("BROWSE"); b.clicked.connect(lambda: self.fpath.setText(QFileDialog.getExistingDirectory(self, "Choose")))
        l = QPushButton("LIST"); l.clicked.connect(self._list_files); row.addWidget(self.fpath, 1); row.addWidget(b); row.addWidget(l); v.addLayout(row)
        self.flist = QListWidget(); v.addWidget(self.flist, 1); o = QPushButton("ORGANIZE DOWNLOADS"); o.clicked.connect(lambda: (self.flist.clear(), self.flist.addItem(file_organize_downloads()))); v.addWidget(o)
        return w
    def _list_files(self):
        p = self.fpath.text().strip()
        if not p: return
        self.flist.clear()
        try:
            for item in file_list_dir(p): self.flist.addItem(item)
        except Exception as e: self.flist.addItem(f"Error: {e}")

    def _tab_vision(self):
        w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(20,20,20,20); h = QLabel("VISION"); h.setObjectName("panelTitle"); v.addWidget(h)
        self.vlog = QTextEdit(); self.vlog.setReadOnly(True); v.addWidget(self.vlog, 1)
        row = QHBoxLayout(); a = QPushButton("SCREENSHOT"); a.clicked.connect(lambda: self.vlog.append(vision_screenshot("jarvis_screenshot.png")[1] or "Saved."))
        b = QPushButton("DESCRIBE"); b.clicked.connect(lambda: threading.Thread(target=lambda: self.vlog.append(f"<b>AI:</b> {vision_describe(self.orch.brain)}"), daemon=True).start())
        row.addWidget(a); row.addWidget(b); v.addLayout(row); return w

    def _tab_automation(self):
        w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(20,20,20,20); h = QLabel("AUTOMATION"); h.setObjectName("panelTitle"); v.addWidget(h)
        self.alist = QListWidget(); v.addWidget(self.alist, 1)
        row = QHBoxLayout(); r = QPushButton("REFRESH"); r.clicked.connect(self._refresh_tasks); s = QPushButton("+ TASK (5s)"); s.clicked.connect(self._add_task); row.addWidget(r); row.addWidget(s); v.addLayout(row); return w
    def _refresh_tasks(self):
        self.alist.clear()
        for t in self.orch.scheduler.list_tasks(): self.alist.addItem(f"{t['id']}  {t['name']}  in {t['in']:.0f}s")
    def _add_task(self):
        def fn(): self.voice.speak("Task fired")
        tid = self.orch.scheduler.schedule("Test Task", fn, 5); self.alist.addItem(f"{tid}  Test Task  in 5s")

    def _tab_memory(self):
        w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(20,20,20,20); h = QLabel("MEMORY"); h.setObjectName("panelTitle"); v.addWidget(h)
        self.mlist = QListWidget(); v.addWidget(self.mlist, 1)
        row = QHBoxLayout(); self.msearch = QLineEdit(); self.msearch.setPlaceholderText("Search..."); b = QPushButton("SEARCH"); b.clicked.connect(self._search_mem); row.addWidget(self.msearch, 1); row.addWidget(b); v.addLayout(row)
        self._search_mem(); return w
    def _search_mem(self):
        q = self.msearch.text().strip(); self.mlist.clear()
        if not q:
            for k, val in self.orch.memory.recall(): self.mlist.addItem(f"{k} = {val}")
        else:
            for role, content, _ in self.orch.memory.search(q): self.mlist.addItem(f"[{role}] {content[:100]}")

    def _tab_mobile(self):
        w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(20,20,20,20); h = QLabel("MOBILE BRIDGE"); h.setObjectName("panelTitle"); v.addWidget(h)
        self.moblog = QTextEdit(); self.moblog.setReadOnly(True); v.addWidget(self.moblog, 1)
        b = QPushButton("START SERVER"); b.clicked.connect(self._start_mobile); v.addWidget(b); return w
    def _start_mobile(self):
        if not _mobile_ok: self.moblog.append("FastAPI missing."); return
        try:
            run, tok = mobile_build(self.orch.telemetry, lambda cmd: self.orch.handle(cmd, lambda q: True), self.settings)
            run(); self.moblog.append("Server running on port 8765 (0.0.0.0)"); self.moblog.append(f"Token: {tok}")
        except Exception as e: self.moblog.append(f"Error: {e}")

    def _tab_settings(self):
        w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(20, 20, 20, 20); v.setSpacing(12); h = QLabel("SETTINGS"); h.setObjectName("panelTitle"); v.addWidget(h)
        f = QFrame(); f.setObjectName("panel"); fv = QVBoxLayout(f); fv.setSpacing(10); fv.setContentsMargins(16,16,16,16)
        def title(text): lbl = QLabel(text); lbl.setStyleSheet("color:#5ac8ff;font-weight:bold;"); return lbl

        fv.addWidget(title("AI PROVIDER")); self.s_provider = QComboBox()
        for key, p in PROVIDERS.items(): self.s_provider.addItem(p["label"], key)
        idx = self.s_provider.findData(self.settings.get("provider", "ollama"))
        if idx >= 0: self.s_provider.setCurrentIndex(idx)
        self.s_provider.currentIndexChanged.connect(self._on_provider_changed); fv.addWidget(self.s_provider)

        fv.addWidget(title("MODEL")); self.s_model = QComboBox(); self.s_model.setEditable(True); self.s_model.setInsertPolicy(QComboBox.NoInsert); fv.addWidget(self.s_model)

        fv.addWidget(title("API KEY")); key_row = QHBoxLayout(); self.s_apikey = QLineEdit(self.settings.get("api_key", "")); self.s_apikey.setEchoMode(QLineEdit.Password)
        self.s_show = QPushButton("SHOW"); self.s_show.setCheckable(True); self.s_show.setFixedWidth(80)
        self.s_show.clicked.connect(lambda: (self.s_apikey.setEchoMode(QLineEdit.Normal if self.s_show.isChecked() else QLineEdit.Password), self.s_show.setText("HIDE" if self.s_show.isChecked() else "SHOW")))
        key_row.addWidget(self.s_apikey, 1); key_row.addWidget(self.s_show); fv.addLayout(key_row)

        fv.addWidget(title("BASE URL")); self.s_baseurl = QLineEdit(self.settings.get("base_url", "")); fv.addWidget(self.s_baseurl)

        fv.addWidget(title("TWILIO (URGENT CALL)")); fv.addWidget(QLabel("SID")); self.s_twilio_sid = QLineEdit(self.settings.get("twilio_sid", "")); fv.addWidget(self.s_twilio_sid)
        fv.addWidget(QLabel("Auth Token")); self.s_twilio_auth = QLineEdit(self.settings.get("twilio_auth", "")); self.s_twilio_auth.setEchoMode(QLineEdit.Password); fv.addWidget(self.s_twilio_auth)
        fv.addWidget(QLabel("Twilio Number")); self.s_twilio_from = QLineEdit(self.settings.get("twilio_from", "")); fv.addWidget(self.s_twilio_from)
        fv.addWidget(QLabel("My Phone")); self.s_my_phone = QLineEdit(self.settings.get("my_phone", "")); fv.addWidget(self.s_my_phone)

        save_btn = QPushButton("SAVE SETTINGS"); save_btn.clicked.connect(self._save_settings); fv.addWidget(save_btn)
        test_btn = QPushButton("TEST CONNECTION"); test_btn.clicked.connect(self._test_connection); fv.addWidget(test_btn)

        v.addWidget(f); self.s_status = QLabel(""); self.s_status.setStyleSheet("color:#5ac8ff;padding:6px;"); self.s_status.setWordWrap(True); v.addWidget(self.s_status); v.addStretch()
        self._apply_provider_ui(self.settings.get("provider", "ollama"), keep_current=True); return w

    def _on_provider_changed(self, _index): self._apply_provider_ui(self.s_provider.currentData(), keep_current=False)
    def _apply_provider_ui(self, provider_key, keep_current: bool):
        preset = PROVIDERS.get(provider_key)
        if not preset: return
        self.s_baseurl.setText(preset["base_url"]); self.s_model.blockSignals(True); self.s_model.clear(); self.s_model.addItems(preset["models"])
        if keep_current:
            saved = self.settings.get("model")
            if saved and saved in preset["models"]: self.s_model.setCurrentText(saved)
            elif saved: self.s_model.setEditText(saved)
            else: self.s_model.setCurrentIndex(0)
        else: self.s_model.setCurrentIndex(0)
        self.s_model.blockSignals(False); self.s_apikey.setPlaceholderText(preset["key_hint"])

    def _save_settings(self):
        p = self.s_provider.currentData() or "ollama"; m = self.s_model.currentText().strip() or PROVIDERS[p]["models"][0]
        self.settings.set("provider", p); self.settings.set("model", m); self.settings.set("api_key", self.s_apikey.text().strip())
        self.settings.set("base_url", self.s_baseurl.text().strip() or PROVIDERS[p]["base_url"])
        self.settings.set("twilio_sid", self.s_twilio_sid.text().strip()); self.settings.set("twilio_auth", self.s_twilio_auth.text().strip())
        self.settings.set("twilio_from", self.s_twilio_from.text().strip()); self.settings.set("my_phone", self.s_my_phone.text().strip())
        self.settings.save(); self.orch.brain.history.clear(); self.s_status.setText("✔ Settings saved.")
    def _test_connection(self):
        self._save_settings(); self.s_status.setText("Testing...")
        def _run():
            try: self.orch.brain.chat("Say OK."); self.s_status.setText("✔ Connection OK")
            except Exception as e: self.s_status.setText(f"✗ Failed: {e}")
        threading.Thread(target=_run, daemon=True).start()

def main():
    app = QApplication(sys.argv); app.setApplicationName("JARVIS")
    w = MainWindow(); w.show()
    app.aboutToQuit.connect(lambda: (w.monitor.stop(), w.orch.scheduler.stop()))
    sys.exit(app.exec())
if __name__ == "__main__": main()
