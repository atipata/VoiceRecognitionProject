from vosk import Model, KaldiRecognizer
import sounddevice as sd
import json
import queue
#try to listen from computer not mic (not finish)
model = Model("model/vosk-model-ja-0.22")
recognizer = KaldiRecognizer(model, 16000)

q = queue.Queue()

def callback(indata, frames, time, status):
    q.put(bytes(indata))

# ใช้ default loopback
with sd.RawInputStream(
        samplerate=16000,
        blocksize=8000,
        dtype='int16',
        channels=1,
        callback=callback):

    print("Listening system audio...")

    while True:
        data = q.get()
        if recognizer.AcceptWaveform(data):
            result = json.loads(recognizer.Result())
            print(result.get("text", ""))