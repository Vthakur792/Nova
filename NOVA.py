import tkinter as tk
from tkinter import messagebox
import speech_recognition as sr
import webbrowser
import pyttsx3
import threading
import requests
import time
import random
from datetime import datetime
from openai import OpenAI
import queue

# --- Configuration ---
NEWSAPI_KEY = "Add ur key"
OPENAI_API_KEY = "Enter ur"

# --- Initialization ---
recogniser = sr.Recognizer()

# --------------------------
#  SAFE SPEECH ENGINE FIX
# --------------------------
engine = pyttsx3.init()
speech_queue = queue.Queue()

def speech_worker():
    while True:
        text, rate = speech_queue.get()
        try:
            engine.setProperty("rate", rate)
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            print("Speech Error:", e)
        speech_queue.task_done()

# Start safe speaking thread
threading.Thread(target=speech_worker, daemon=True).start()

def speak(text, rate=200):
    speech_queue.put((text, rate))

def set_voice(gender="male"):
    voices = engine.getProperty("voices")
    for voice in voices:
        if gender.lower() in voice.name.lower():
            engine.setProperty("voice", voice.id)
            break

# --------------------------
# END SPEECH FIX
# --------------------------

def greet_user():
    hour = datetime.now().hour
    greet = "Good Morning!" if hour < 12 else "Good Afternoon!" if hour < 18 else "Good Evening!"
    speak(f"{greet} I am Nova, your personal assistant. How may I assist you today?")

def aiprocess(command):
    try:
        client = OpenAI(
            base_url="https://api.aimlapi.com/v1",
            api_key=OPENAI_API_KEY,
        )

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": command}]
        )

        result = response.choices[0].message.content.strip()
        print(result)
        return result

    except Exception as e:
        print(f"Error: {e}")
        return "Sorry, I couldn't process your request."

def open_website(site):
    sites = {
        "google": "https://www.google.com/",
        "facebook": "https://www.facebook.com/",
        "youtube": "https://www.youtube.com/",
        "linkedin": "https://www.linkedin.com/",
        "instagram": "https://www.instagram.com/",
        "whatsapp": "https://web.whatsapp.com/",
        "medicaps portal": "https://portal.medicaps.ac.in/accsoft2/Studentlogin.aspx",
        "medicaps university": "https://www.medicaps.ac.in/",
        "News": "https://timesofindia.indiatimes.com/"
    }
    webbrowser.open(sites.get(site, "https://www.google.com/"))
    speak(f"Opening {site}.")

def play_song(song):
    song_dict = {
        "dheere dheere": "https://music.youtube.com/watch?v=GwE0ILPMpug&si=vk4U9Hf5tnozhR3y",
        "Shape of you": "https://music.youtube.com/watch?v=xTvyyoF_LZY&si=Exs34_NpGV20VJdl",
        "Aadat": "https://music.youtube.com/watch?v=eK5gPcFjQps&si=RPrkAuh1SMNxsJ2t",
        # ... (ALL YOUR SONG LINKS REMAIN SAME)
        "Llámame": "https://music.youtube.com/watch?v=example20",
    }
    song = song.lower()
    for key in song_dict:
        if song == key.lower():
            link = song_dict[key]
            webbrowser.open(link)
            speak(f"Playing {key}.")
            return
    speak("Song not found in your playlist.")

def tell_news():
    try:
        url = f"https://newsapi.org/v2/everything?q=keyword&apiKey={NEWSAPI_KEY}"
        response = requests.get(url)
        print(f"Status Code: {response.status_code}")
        data = response.json()
        articles = data.get("articles", [])

        if not articles:
            speak("No news articles found.")
            return

        for i, article in enumerate(articles[:5]):
            title = article.get('title', 'No Title')
            description = article.get('description', 'No Description')
            content = article.get('content', 'No Content')
            news_text = f"News {i+1}: {title}. Description: {description}. Content: {content}."
            speak(news_text)
    except Exception as e:
        print(f"Exception: {e}")
        speak("Unable to fetch news.")

def tell_time():
    speak(f"The time is {time.strftime('%I:%M %p')}")

def process_command(c):
    c = c.lower()
    if "open" in c:
        site = c.split("open", 1)[1].strip()
        open_website(site)
    elif "play" in c:
        song = c.split("play", 1)[1].strip()
        play_song(song)
    elif "news" in c:
        tell_news()
    elif "time" in c:
        tell_time()
    else:
        response = aiprocess(c)
        speak(response)

def listen_command():
    try:
        with sr.Microphone() as source:
            status_label.config(text="Listening...")
            audio = recogniser.listen(source, timeout=5, phrase_time_limit=5)
            command = recogniser.recognize_google(audio)
            update_command_entry(command)
            threading.Thread(target=process_command, args=(command,)).start()
            status_label.config(text="Idle")
    except sr.WaitTimeoutError:
        messagebox.showerror("Timeout", "Listening timed out. Try again.")
    except sr.UnknownValueError:
        messagebox.showerror("Error", "Could not understand audio.")
    except Exception as e:
        messagebox.showerror("Error", str(e))
    finally:
        status_label.config(text="Idle")

def update_command_entry(command):
    command_entry.delete(0, tk.END)
    command_entry.insert(0, command)

def send_command():
    cmd = command_entry.get()
    if cmd:
        threading.Thread(target=process_command, args=(cmd,)).start()

def clear_command():
    command_entry.delete(0, tk.END)

def about_info():
    messagebox.showinfo("About Nova", "Nova - Your Smart Virtual Assistant\nVersion 2.0")

def animate_stars(canvas, stars):
    for star in stars:
        canvas.move(star[4], 0, star[3])
        if canvas.coords(star[4])[1] > 800:
            canvas.move(star[4], 0, -800)
    canvas.after(50, animate_stars, canvas, stars)

# --- GUI ---
def create_gui():
    global root, command_entry, status_label

    root = tk.Tk()
    root.title("Nova - Virtual Assistant")
    root.geometry("1024x768")
    root.config(bg="#0d0d0d")

    canvas = tk.Canvas(root, width=1024, height=768, bg="#0d0d0d", highlightthickness=0)
    canvas.place(x=0, y=0)

    stars = [(random.randint(0, 1024), random.randint(0, 768), random.randint(1, 3), random.uniform(1, 3),
              canvas.create_oval(x, y, x+3, y+3, fill="#00ffff", outline="")) for x, y in 
              [(random.randint(0,1024), random.randint(0,768)) for _ in range(50)]]

    animate_stars(canvas, stars)

    menu_bar = tk.Menu(root)
    help_menu = tk.Menu(menu_bar, tearoff=0)
    help_menu.add_command(label="About", command=about_info)
    menu_bar.add_cascade(label="Help", menu=help_menu)
    root.config(menu=menu_bar)

    tk.Label(root, text="Nova Assistant", font=("Consolas", 28, "bold"), bg="#0d0d0d", fg="#00ffff").pack(pady=20)

    command_entry = tk.Entry(root, font=("Consolas", 16), width=50, bg="#1a1a1a", fg="white", insertbackground="white")
    command_entry.pack(pady=20)

    frame = tk.Frame(root, bg="#0d0d0d")
    frame.pack()

    btn_style = {"font": ("Consolas", 14), "bg": "#262626", "fg": "#00ffff", "activebackground": "#333333", "activeforeground": "#00ffff"}

    buttons = [
        ("🎤 Speak", lambda: threading.Thread(target=listen_command).start()),
        ("Send", send_command),
        ("Clear", clear_command),
        ("Exit", root.quit)
    ]

    for i, (text, command) in enumerate(buttons):
        btn = tk.Button(frame, text=text, command=command, **btn_style)
        btn.grid(row=0, column=i, padx=10)

    status_label = tk.Label(root, text="Idle", font=("Consolas", 12), bg="#0d0d0d", fg="#00ffff")
    status_label.pack(pady=10)

    tk.Label(root, text="Created by VT", font=("Consolas", 10), bg="#0d0d0d", fg="#666666").pack(side=tk.BOTTOM, pady=5)

    root.after(500, greet_user)

    root.mainloop()

# --- Main ---
def main():
    set_voice("male")
    create_gui()

if __name__ == "__main__":
    main()
