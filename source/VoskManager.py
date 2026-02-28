from vosk import Model, KaldiRecognizer
import pyaudio
import json


class VoskMicRecognizer:
    def __init__(self, model_path, sample_rate=16000):
        self.sample_rate = sample_rate

        self.model = Model(model_path)
        self.recognizer = KaldiRecognizer(self.model, sample_rate)

        self.audio = pyaudio.PyAudio()
        self.stream = None

    # Start mic
    def start(self):
        self.stream = self.audio.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=self.sample_rate,
            input=True,
            frames_per_buffer=8192
        )
        self.stream.start_stream()

    # Process one audio chunk
    def listen_once(self):

        data = self.stream.read(4096, exception_on_overflow=False)
        
        
        if self.recognizer.AcceptWaveform(data):
            result = json.loads(self.recognizer.Result())
            print(result)
            return result.get("text", "")

        # else:
        #     partial = json.loads(self.recognizer.PartialResult())
        #     return partial.get("partial", "")

    # Stop mic
    def stop(self):
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()

        self.audio.terminate()