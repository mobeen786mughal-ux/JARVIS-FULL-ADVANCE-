<div align="center">

<!-- WINDOWS APP SECTION -->
<img src="./jarvis-windows_icon.jpeg" alt="JARVIS Windows Icon" width="150" style="border-radius: 20px;" />
<br>
<b style="font-size: 1.2em;">Windows Desktop App</b>
<br>
<span style="color: gray;">The core JARVIS AI system featuring a native PySide6 UI, real-time PC automation, voice control, and AI vision.</span>

<br><br><br><br>

<!-- ANDROID APP SECTION -->
<img src="./jarvis-android_icon.jpeg" alt="JARVIS Android Icon" width="150" style="border-radius: 20px;" />
<br>
<b style="font-size: 1.2em;">Android Remote App</b>
<br>
<span style="color: gray;">Control your PC remotely from your phone, manage emails on the go, and receive automated urgent phone calls.</span>

<br><br><br>

# 🤖 J.A.R.V.I.S.
### Just A Rather Very Intelligent System
**The Ultimate Native Windows AI Assistant + Android Remote Control**

[![Build & Release](https://github.com/mobeen786mughal-ux/JARVIS-FULL-ADVANCE-/actions/workflows/build.yml/badge.svg)](https://github.com/mobeen786mughal-ux/JARVIS-FULL-ADVANCE-/actions)
[![Python Version](https://img.shields.io/badge/Python-3.12%2B-blue.svg?style=flat-square&logo=python)](https://www.python.org/)
[![Flutter Version](https://img.shields.io/badge/Flutter-3.22%2B-02569B.svg?style=flat-square&logo=flutter)](https://flutter.dev/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)

<br>

<!-- DOWNLOAD BUTTONS -->
[![Download Windows](https://img.shields.io/badge/⬇_Download_Windows_EXE-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/mobeen786mughal-ux/JARVIS-FULL-ADVANCE-/releases/latest)
&nbsp;&nbsp;
[![Download Android](https://img.shields.io/badge/⬇_Download_Android_APK-3DDC84?style=for-the-badge&logo=android&logoColor=white)](https://github.com/mobeen786mughal-ux/JARVIS-FULL-ADVANCE-/releases/latest)

<br>
</div>

---

## 📖 Introduction

**JARVIS** is a fully functional, native Windows desktop application inspired by Iron Man's AI system. It is not just a chatbot; it is a complete PC automation suite powered by advanced AI, real-time voice control, vision capabilities, and a secure Android mobile bridge.

Control your PC from your phone, manage emails, get automated urgent phone calls, and automate daily tasks with an aesthetically pleasing, native PySide6 user interface.

---

## ✨ Features (100+ Commands Supported)

### 🧠 Advanced AI Brain
- **Multi-Provider Support:** Seamlessly connect with **OpenAI** (GPT-5.6/6), **Groq** (Llama 4), **Google Gemini** 4, **Anthropic Claude**, **DeepSeek**, or local **Ollama** models.
- **In-App API Manager:** Just paste your API key in the SETTINGS tab. No coding required.
- **Persistent Memory:** Uses SQLite to remember your conversations, preferences, and notes.

### 🎙️ Voice & Vision
- **Voice Control:** Speak to JARVIS and get real-time voice responses (TTS & STT).
- **AI Vision:** Take screenshots, analyze your screen, and ask the AI what it sees (Requires Vision-capable model).

### 🖥️ Full Windows Control
- **App Management:** `open notepad`, `close chrome`, `force kill vscode`.
- **System Control:** `lock pc`, `sleep pc`, `shutdown`, `volume up/down/mute`, `brightness 50`, `empty recycle bin`.
- **Media:** `media play`, `media next`, `media pause`.
- **Files:** `search files for pdf in D:`, `organize downloads`, `create file`, `delete file`.

### 📱 Android Remote Control
- Send commands to your PC from anywhere in your house.
- Real-time terminal output on your phone.
- Fetch unread emails directly from your mobile device.

### 📧 Gmail & Urgent Call Alerts (Twilio)
- **Email Management:** Check and manage unread emails.
- **Urgent Alerts:** If an email arrives with keywords like "Urgent", "ASAP", or "Critical", JARVIS will automatically trigger a **Phone Call** to you using the Twilio API!

---

## 🚀 Installation & Setup

### 🖥️ PC Setup (Windows)
1. Go to the **[Releases](https://github.com/mobeen786mughal-ux/JARVIS-FULL-ADVANCE-/releases/latest)** page and download `JARVIS-Windows.zip`.
2. Extract the ZIP file and run `JARVIS.exe`. *(If Windows Defender flags it, click "More info" -> "Run anyway").*
3. Open the **SETTINGS** tab in JARVIS and enter your AI API Key (e.g., Groq or OpenAI).
4. Open the **MOBILE** tab and click **START SERVER**. Note down the **Token** and your **PC's IP Address**.

*(Optional)* For Gmail features, place your `credentials.json` in the same folder as `JARVIS.exe`.

### 📱 Android Setup
1. Download `JARVIS-Android.apk` from the Releases page.
2. Install the APK on your phone.
3. Ensure your phone and PC are connected to the **same Wi-Fi network**.
4. Open the app, tap the ⚙️ **Settings** icon, and enter your **PC's IP Address** and the **Token**.
5. Tap **SAVE & CONNECT**. The status indicator will turn green!

---

## 🛠️ Tech Stack

| Component | Technology |
| :--- | :--- |
| **Desktop App** | Python, PySide6 (Qt), PyInstaller |
| **Android App** | Flutter (Dart) |
| **Backend/Server** | FastAPI, Uvicorn, WebSockets |
| **AI Integration** | REST APIs (OpenAI-compatible), Ollama |
| **Automation** | PyAutoGUI, psutil, ctypes |
| **APIs Used** | Google Gmail API, Twilio API, OpenWeather |

---

## ⚠️ Important Security Note
This application allows remote control of your PC. **Never expose your PC's port (8765) to the public internet** without proper authentication and a secure VPN. The mobile bridge is designed to work securely within your local home Wi-Fi network.

---

## 🤝 Contributing
Contributions, issues, and feature requests are welcome! 
Feel free to check the [issues page](https://github.com/mobeen786mughal-ux/JARVIS-FULL-ADVANCE-/issues).

## 📝 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---
<div align="center">
  <i>Developed by <b>Mobeen Mughal</b></i><br>
  "Sometimes you gotta run before you can walk." — Tony Stark
</div>
