from vosk import Model, KaldiRecognizer
import wave
import json

# Read from wave file ? i dont this this is best idea?
#-----------------
model = Model("model/vosk-model-ja-0.22")

#  wav
filename="videoplayback"
fileAudioPath="audio/"+filename+".wav"
wf = wave.open(fileAudioPath, "rb")

# # \ format
# if wf.getnchannels() != 1 or wf.getsampwidth() != 2 or wf.getframerate() != 16000:
#     print("Audio must be WAV format mono PCM 16bit 16000Hz")
#     exit(1)

recognizer = KaldiRecognizer(model, wf.getframerate())

while True:
    data = wf.readframes(4000)
    if len(data) == 0:
        break

    if recognizer.AcceptWaveform(data):
        result = json.loads(recognizer.Result())
        print(result.get("text", ""))

#  final result
final_result = json.loads(recognizer.FinalResult())
print("Final:", final_result.get("text", ""))