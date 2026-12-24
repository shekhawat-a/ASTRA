import time

import speech_recognition as sr
import pyttsx3

r = sr.Recognizer()
engine = pyttsx3.init()
voices = engine.getProperty("voices") or []
cv = voices[0].id if voices else None  # cv = current voice

def speak(text):
    if cv:
        engine.setProperty("voice", cv)
    engine.say(text)
    print(text)
    engine.runAndWait()

def set_voice(name):
    global cv
    if not voices:
        cv = None
    elif "eva" in name.lower() and len(voices) > 1:
        cv = voices[1].id
    elif "orion" in name.lower() or "eva" in name.lower():
        # Single-voice systems: EVA falls back to the only voice available.
        cv = voices[0].id

def listen_for_wakeWord():
    while True:
        try:
            with sr.Microphone() as source:
                print("Waiting for wake word....")
                audio = r.listen(source, timeout=4, phrase_time_limit=2)
            text = r.recognize_google(audio)
            print(text)
            if "orion" in text.lower(): return "orion"
            elif "eva" in text.lower(): return "eva"
        
        except (sr.UnknownValueError, sr.WaitTimeoutError):
            pass

        except sr.RequestError:
            speak("No internet connection")
            time.sleep(2)

def listen_for_command(name):
    while True:
        try:
            with sr.Microphone() as source:
                print(f"{name.title()} active...")
                audio = r.listen(source,timeout=4, phrase_time_limit= 15)
            text = r.recognize_google(audio)
            return text
        
        except (sr.UnknownValueError, sr.WaitTimeoutError):
            print("Couldn't understand, listening again...")

        except sr.RequestError:
            speak("No internet connection")