import pyttsx3
print("Initializing TTS...")
try:
    engine = pyttsx3.init()
    print("Speaking...")
    engine.say("Testing voice system. Can you hear this?")
    engine.runAndWait()
    print("Done.")
except Exception as e:
    print(f"Error: {e}")
