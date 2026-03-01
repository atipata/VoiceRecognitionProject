import sounddevice as sd
from vosk import Model, KaldiRecognizer
import json


class VoskSystemAudio:
    def __init__(self, model_path):
        self.device = 13  # Speakers WASAPI

        device_info = sd.query_devices(self.device)
        self.sample_rate = int(device_info['default_samplerate'])

        self.model = Model(model_path)
        self.recognizer = KaldiRecognizer(self.model, self.sample_rate)

        self.stream = None

    def start(self):
        self.stream = sd.RawInputStream(
            samplerate=self.sample_rate,
            blocksize=8000,
            dtype='int16',
            channels=2,
            device=self.device,
            callback=self._audio_callback
        )
        self.stream.start()
        print("Listening WASAPI at", self.sample_rate)

    def _audio_callback(self, indata, frames, time, status):
        if status:
            print(status)

        mono = indata[::2]

        if self.recognizer.AcceptWaveform(mono):
            result = json.loads(self.recognizer.Result())
            text = result.get("text", "")
            if text:
                print("Final:", text)

    def stop(self):
        if self.stream:
            self.stream.stop()
            self.stream.close()