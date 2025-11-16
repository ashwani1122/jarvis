import speech_recognition as sr
import pyttsx3
import pywhatkit
import webbrowser
import subprocess
import os
import requests
from bs4 import BeautifulSoup
import time

# ---------- Text-to-speech ----------
engine = pyttsx3.init()
engine.setProperty('rate', 160)  # speaking rate
engine.setProperty('volume', 1.0)

def speak(text):
    print("JARVIS:", text)
    engine.say(text)
    engine.runAndWait()

# ---------- Speech-to-text ----------
recognizer = sr.Recognizer()

def listen(timeout=5, phrase_time_limit=7):
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.4)
        print("Listening...")
        try:
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
            command = recognizer.recognize_google(audio)
            print("You:", command)
            return command.lower()
        except sr.WaitTimeoutError:
            return ""
        except sr.UnknownValueError:
            return ""
        except sr.RequestError:
            speak("Sorry, speech service is unavailable.")
            return ""

# ---------- Helpers / Commands ----------
def play_song_on_yt(query):
    speak(f"Playing {query} on YouTube")
    pywhatkit.playonyt(query)  # opens browser to play top result

def open_app(app_name):
    # Basic mapping; expand with full paths for reliability
    app_name = app_name.lower()
    mapping = {
        "chrome": {"windows": r"C:\Program Files\Google\Chrome\Application\chrome.exe", "mac": "open -a 'Google Chrome'"},
        "notepad": {"windows": "notepad.exe"},
        "vscode": {"windows": r"C:\Users\\%USERNAME%\\AppData\\Local\Programs\\Microsoft VS Code\\Code.exe", "mac":"open -a 'Visual Studio Code'"},
        "calculator": {"windows":"calc.exe"}
    }
    if app_name in mapping:
        info = mapping[app_name]
        if os.name == "nt":  # windows
            try:
                path = info.get("windows")
                if path:
                    os.startfile(path)
                    speak(f"Opening {app_name}")
                    return
            except Exception as e:
                speak(f"Could not open {app_name}: {e}")
        else:
            cmd = info.get("mac") or info.get("linux")
            if cmd:
                subprocess.Popen(cmd, shell=True)
                speak(f"Opening {app_name}")
                return
    speak(f"I don't have a shortcut for {app_name}. You can add it in the mapping.")

def get_iphone_price():
    # Example naive scraper - replace URL with a reliable retailer API for production
    try:
        # Example: search a retailer or Apple's store page (this is illustrative)
        url = "https://www.apple.com/in/shop/buy-iphone/iphone-16"  # may change over time
        resp = requests.get(url, timeout=6, headers={"User-Agent":"Mozilla/5.0"})
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, "html.parser")
            # This is highly site-dependent; show the user how to find a price element
            price_tag = soup.find(text=lambda t: "₹" in t or "INR" in t)
            if price_tag:
                price = price_tag.strip()
                speak(f"The iPhone 16 price appears to be {price}. Check the store for the most accurate price.")
                return
        speak("Couldn't fetch price from Apple store page reliably. I'll open the store page for you.")
        webbrowser.open(url)
    except Exception as e:
        speak("I couldn't fetch the price automatically. I'll open the Apple website for you.")
        webbrowser.open("https://www.apple.com/in/")

def answer_question(query):
    # simple fallback: open browser search (or integrate OpenAI API for direct answers)
    speak(f"Searching the web for {query}")
    webbrowser.open(f"https://www.google.com/search?q={query.replace(' ', '+')}")

# ---------- Command dispatcher ----------
def handle_command(command):
    if not command:
        return
    if "play" in command and ("youtube" in command or "song" in command or "play" in command):
        # try to extract song name
        song = command.replace("play", "").replace("on youtube", "").strip()
        if song:
            play_song_on_yt(song)
        else:
            speak("What would you like me to play?")
    elif command.startswith("open "):
        app = command.replace("open ", "").strip()
        open_app(app)
    elif "iphone 16 price" in command or "iphone 16" in command and "price" in command:
        get_iphone_price()
    elif "search for" in command or command.startswith("find "):
        query = command.replace("search for", "").replace("find", "").strip()
        answer_question(query)
    elif "stop" in command or "exit" in command or "quit" in command:
        speak("Goodbye.")
        raise SystemExit
    else:
        # fallback
        answer_question(command)

# ---------- Main loop ----------
def main():
    speak("Hello, I am Jarvis. How can I help you?")
    while True:
        cmd = listen()
        if cmd:
            try:
                handle_command(cmd)
            except SystemExit:
                break
        else:
            # small prompt; continue listening
            time.sleep(0.4)

if __name__ == "__main__":
    main()
