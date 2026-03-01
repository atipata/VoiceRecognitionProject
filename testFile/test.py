import sounddevice as sd

info = sd.query_devices(27)
print(info)