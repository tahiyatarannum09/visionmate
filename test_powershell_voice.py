import winsound
import time
import os

def speak(text):
    print(f"BEEP: {text}")
    # Simple beep to prove code is running
    winsound.Beep(1000, 200) # 1000Hz, 200ms
    # Windows native TTS via command line (Last Resort)
    os.system(f'PowerShell -Command "Add-Type –AssemblyName System.Speech; (New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak(\'{text}\');"')

if __name__ == "__main__":
    speak("System voice test")
