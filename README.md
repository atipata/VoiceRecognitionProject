# VoiceRecognitionProject

Simple **Japanese Speech → English Text** tool designed for anime or Japanese audio.

This project listens to **Japanese speech from a microphone or system audio**, converts it to text using **Vosk**, and then translates it into English using **Marian (HuggingFace transformers)**.

---

# Features

*  **Real-time Japanese speech recognition**
*  **Speech-to-text using Vosk**
*  **Japanese → English translation**
*  **Output shown directly in terminal (CMD)**
*  Can be extended to capture **system audio (anime, video, etc.)**

---

# Tech Stack

| Tool                  | Purpose                              |
| --------------------- | ------------------------------------ |
| Vosk                  | Offline speech recognition           |
| PyAudio / SoundDevice | Microphone audio input               |
| Transformers          | Translation model                    |
| MarianMT              | Japanese → English translation       |
| PyTorch               | Model inference                      |
| MoviePy / FFmpeg      | Optional audio extraction from video |

---

# Installation

## 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/VoiceRecognitionProject.git
cd VoiceRecognitionProject
```

---

## 2. Create environment

Using **conda**:

```bash
conda create -n voiceRecProj python=3.11
conda activate voiceRecProj
```

---

## 3. Install dependencies

```bash
pip install -r requirements.txt
```

or install manually:

```bash
pip install vosk pyaudio sounddevice transformers torch sentencepiece
```

---

# Download Vosk Model

Download a Japanese model from:

https://alphacephei.com/vosk/models

Example:

```
vosk-model-small-ja-0.22
```

Extract it into:

```
/model/vosk-model-small-ja-0.22
```

⚠️ The model folder is ignored by Git because it is large.

`.gitignore`

```
model/
```

---

# Usage

Run the program:

```bash
python test.py
```

Then speak Japanese into the microphone.

Example output:

```
Japanese: こんにちは
English: Hello
```

---

# Listening From Computer Audio (Anime / Video)

By default, the program listens to **microphone input**.

To capture **system audio**, you can:

* Use **Stereo Mix** (Windows audio device)
* Use **virtual audio cable**
* Use **soundcard library**

Example devices:

```
Stereo Mix
VB-Audio Virtual Cable
```

---

# Memory Usage

Memory usage depends mainly on the **models**:

| Component                | Approx Memory |
| ------------------------ | ------------- |
| Vosk small model         | ~50 MB        |
| Marian translation model | ~300-700 MB   |
| PyTorch runtime          | ~200 MB       |

Typical total usage:

```
~500MB – 1GB RAM
```

Using **CPU only**.

To reduce memory usage:

* Use **vosk small models**
* Use **smaller translation models**
* Disable GPU loading if unnecessary

---

# Project Structure

```
VoiceRecognitionProject
│
├─ testVosk
│   ├─ test.py
│
├─ model
│   └─ vosk-model-small-ja-0.22
│
├─ .gitignore
└─ README.md
```

---

# Future Improvements

* 🎬 Direct **anime/video audio capture**
* 📜 **Auto subtitle generator**
* 🧠 Context-aware translation
* ⏱ Timestamp support
* 🖥 Overlay subtitles on screen

---

# Notes

* Works **offline** once models are downloaded.
* Japanese recognition accuracy depends on audio quality.
* Anime audio may require **noise filtering**.

---

# License

Educational / personal use project.
