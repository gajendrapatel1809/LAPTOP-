#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Saathi for Laptop - a voice assistant that controls your computer.

Run:
    python saathi.py              voice mode, say "Saathi ..." before each command
    python saathi.py --no-wake    voice mode, no wake word needed
    python saathi.py --text       type commands instead of speaking (good for testing)
    python saathi.py --dry        only PRINT what would be done (no real clicks/keys)

Safety: move the mouse to any screen corner to emergency-stop pyautogui.
"""
import argparse
import datetime
import os
import platform
import re
import subprocess
import sys
import time
import unicodedata
import urllib.parse
import webbrowser

OS = platform.system()  # "Windows", "Darwin" (mac) or "Linux"
MOD = "command" if OS == "Darwin" else "ctrl"
WAKE_WORDS = ["saathi", "sathi", "साथी", "सारथी"]  # edit to change the wake word
FOLLOW_UP_SECONDS = 15
LANG = "hi-IN"  # "hi-IN" understands Hindi + Hinglish, "en-IN" for English
DRY = False
QUIET = False

OPEN_WORDS = {"open", "kholo", "khol", "kholna", "launch", "start", "ओपन", "खोलो", "खोल", "खोलना"}

FILLERS = {
    "ko", "ka", "ki", "ke", "karo", "kro", "kar", "do", "de", "dena", "please", "plz", "pls", "zara",
    "jara", "mujhe", "mere", "liye", "se", "ek", "ji", "pe", "par", "mein", "me", "jao", "jaao",
    "को", "का", "की", "के", "करो", "कर", "दो", "दे", "देना", "प्लीज", "ज़रा", "जरा", "मुझे", "मेरे",
    "लिए", "से", "एक", "जी", "पे", "पर", "में", "जाओ",
}
CANCEL = {"cancel", "stop", "rehne do", "chhodo", "bas rehne do", "रहने दो", "छोड़ो", "कैंसिल"}
YES = {"yes", "haan", "han", "ha", "haa", "ok", "okay", "kar do", "हाँ", "हां", "हा", "ठीक है", "कर दो"}
TYPE_WORDS = {"type", "typing", "likho", "likh", "likhna", "टाइप", "लिखो", "लिख", "लिखना"}
DOWN = ("down", "neeche", "niche", "नीचे", "निचे")
UP = ("up", "upar", "ऊपर", "uper")

KEYMAP = {
    "enter": "enter", "एंटर": "enter", "tab": "tab", "escape": "esc", "esc": "esc", "space": "space",
    "स्पेस": "space", "backspace": "backspace", "delete": "delete", "up": "up", "down": "down",
    "left": "left", "right": "right", "home": "home", "end": "end", "pageup": "pageup",
    "pagedown": "pagedown", "ctrl": "ctrl", "control": "ctrl", "alt": "alt", "shift": "shift",
    "windows": "win", "win": "win", "command": "command",
}

SITES = {
    "youtube": "https://www.youtube.com", "यूट्यूब": "https://www.youtube.com",
    "google maps": "https://www.google.com/maps", "maps": "https://www.google.com/maps",
    "google drive": "https://drive.google.com", "drive": "https://drive.google.com",
    "google docs": "https://docs.google.com", "google sheets": "https://sheets.google.com",
    "google meet": "https://meet.google.com", "google translate": "https://translate.google.com",
    "translate": "https://translate.google.com",
    "google": "https://www.google.com", "गूगल": "https://www.google.com",
    "gmail": "https://mail.google.com", "जीमेल": "https://mail.google.com",
    "whatsapp web": "https://web.whatsapp.com",
    "facebook": "https://www.facebook.com", "फेसबुक": "https://www.facebook.com",
    "instagram": "https://www.instagram.com", "इंस्टाग्राम": "https://www.instagram.com",
    "twitter": "https://x.com", "linkedin": "https://www.linkedin.com", "github": "https://github.com",
    "chatgpt": "https://chatgpt.com", "claude": "https://claude.ai",
    "amazon": "https://www.amazon.in", "अमेज़न": "https://www.amazon.in",
    "flipkart": "https://www.flipkart.com", "फ्लिपकार्ट": "https://www.flipkart.com",
    "netflix": "https://www.netflix.com", "hotstar": "https://www.hotstar.com",
    "prime video": "https://www.primevideo.com", "spotify": "https://open.spotify.com",
    "wikipedia": "https://www.wikipedia.org", "news": "https://news.google.com",
    "zomato": "https://www.zomato.com", "swiggy": "https://www.swiggy.com",
    "irctc": "https://www.irctc.co.in", "stackoverflow": "https://stackoverflow.com",
}

APP_ALIASES = {
    "क्रोम": "chrome", "नोटपैड": "notepad", "कैलकुलेटर": "calculator", "एक्सेल": "excel",
    "वर्ड": "word", "पावरपॉइंट": "powerpoint", "कैमरा": "camera", "सेटिंग": "settings",
    "पेंट": "paint", "व्हाट्सएप": "whatsapp", "व्हाट्सऐप": "whatsapp", "टेलीग्राम": "telegram",
    "स्पॉटिफाई": "spotify", "एज": "edge", "फाइल्स": "file explorer", "टास्क मैनेजर": "task manager",
}

HELP = (
    "Main websites aur apps khol sakta hoon, YouTube par kuch bhi chala sakta hoon, scroll, click, "
    "double click, mouse move, type, copy paste, tab aur window control, volume aur media control, "
    "screenshot, aur time battery jaisi jaankari bhi de sakta hoon."
)


# ---------------------------------------------------------------- helpers

def norm(s):
    out = []
    for ch in s.lower():
        if ch.isalnum() or ch == ":" or unicodedata.category(ch).startswith("M"):
            out.append(ch)
        else:
            out.append(" ")
    return re.sub(r"\s+", " ", "".join(out)).strip()


def strip_words(text, extra=()):
    extra = set(extra)
    keep = []
    for tok in text.split():
        n = norm(tok)
        if n and n not in FILLERS and n not in extra:
            keep.append(tok)
    return " ".join(keep)


def nap(sec):
    if not DRY:
        time.sleep(sec)


class DryPA:
    """Stand-in for pyautogui in --dry mode: prints instead of acting."""

    def size(self):
        return (1920, 1080)

    def getActiveWindowTitle(self):
        return "Google Chrome"

    def __getattr__(self, name):
        def f(*a, **k):
            print(f"   [dry] pyautogui.{name}{a}{k if k else ''}")
        return f


_pa = None


def pa():
    global _pa
    if _pa is None:
        if DRY:
            _pa = DryPA()
        else:
            import pyautogui
            pyautogui.FAILSAFE = True
            pyautogui.PAUSE = 0.05
            _pa = pyautogui
    return _pa


def open_url(url):
    if DRY:
        print("   [dry] open url", url)
    else:
        webbrowser.open(url)


def run_cmd(args):
    if DRY:
        print("   [dry] run", args)
    else:
        subprocess.Popen(args)


def paste_text(text):
    """Types text using the clipboard so Hindi/unicode works too."""
    try:
        if DRY:
            print("   [dry] clipboard paste:", text)
            return
        import pyperclip
        pyperclip.copy(text)
        pa().hotkey(MOD, "v")
    except Exception:
        pa().write(text, interval=0.02)


def active_title():
    try:
        return (pa().getActiveWindowTitle() or "")
    except Exception:
        return ""


def in_browser():
    t = active_title().lower()
    return any(b in t for b in ("chrome", "edge", "firefox", "brave", "opera", "safari", "chromium"))


def click_uia(label, max_seconds=8.0):
    """Windows only: find a control in the active window by its name and click it."""
    if OS != "Windows" or DRY:
        return False
    try:
        from pywinauto import Desktop
        win = Desktop(backend="uia").window(active_only=True).wrapper_object()
        start = time.time()
        want = label.lower()
        for c in win.descendants():
            if time.time() - start > max_seconds:
                break
            try:
                name = (c.window_text() or "").lower()
                if name and want in name and c.is_visible() and c.is_enabled():
                    c.click_input()
                    return True
            except Exception:
                continue
    except Exception:
        pass
    return False


def click_via_find(label):
    """Browser trick: Ctrl+F the text, Esc keeps focus on the match, Enter activates links."""
    if not in_browser():
        return False
    p = pa()
    p.hotkey(MOD, "f")
    nap(0.4)
    paste_text(label)
    nap(0.4)
    p.press("enter")
    nap(0.2)
    p.press("esc")
    nap(0.2)
    p.press("enter")
    return True


def to_url(text):
    t = text.strip().lower()
    for a, b in ((" dot com", ".com"), (" डॉट कॉम", ".com"), (" dot in", ".in"), (" डॉट इन", ".in"),
                 (" dot ", "."), (" डॉट ", ".")):
        t = t.replace(a, b)
    t = t.replace(" ", "")
    if t.startswith("http"):
        return t
    if "." not in t:
        t += ".com"
    return "https://" + t


# ---------------------------------------------------------------- the brain

class Assistant:
    def __init__(self, say):
        self.say = say
        self.pending = None
        self.should_quit = False

    @property
    def awaiting(self):
        return self.pending is not None

    def handle(self, raw):
        original = raw.strip()
        if self.pending:
            p, self.pending = self.pending, None
            if norm(original) in CANCEL:
                self.say("Theek hai, cancel kar diya")
            else:
                p(original)
            return
        t = norm(original)
        if not t:
            self.say("Maine suna nahi, dobara boliye")
            return
        try:
            self.route(original, t, t.split())
        except SystemExit:
            raise
        except Exception as e:  # noqa
            self.say("Kuch gadbad ho gayi: " + str(e)[:80])

    def ask(self, question, fn):
        self.pending = fn
        self.say(question)

    # ------------------------------------------------------------ routing
    def route(self, original, t, tk):
        global LANG
        say = self.say
        p_ = lambda: pa()  # noqa

        def w(*k):
            return any(x in tk for x in k)

        def s(*k):
            return any(x in t for x in k)

        is_open = any(x in OPEN_WORDS for x in tk)

        # ---- small talk, help, quit, language ----
        if t in {"hello", "hi", "hey", "namaste", "नमस्ते", "हेलो", "हैलो", "हाय"}:
            return say("Namaste! Main Saathi hoon. Bataiye, kya karun?")
        if s("what can you do", "kya kar sakte", "kya kya kar", "madad", "मदद", "क्या कर सकते") or t == "help":
            return say(HELP)
        if s("thank", "shukriya", "dhanyavad", "धन्यवाद", "शुक्रिया"):
            return say("Koi baat nahi!")
        if s("band ho jao", "band ho jaao", "exit", "quit", "goodbye", "alvida", "बंद हो जाओ", "सुनना बंद", "stop listening"):
            self.should_quit = True
            return say("Theek hai, alvida")
        if s("english mode", "english me bolo", "इंग्लिश मोड"):
            LANG = "en-IN"
            return say("English mode on")
        if s("hindi mode", "hindi me bolo", "हिंदी मोड"):
            LANG = "hi-IN"
            return say("Hindi mode on")

        # ---- power (always asks first) ----
        if s("shutdown", "shut down", "restart", "reboot", "laptop band", "computer band", "लैपटॉप बंद",
             "कंप्यूटर बंद", "रीस्टार्ट", "sleep mode"):
            action = "restart" if s("restart", "reboot", "रीस्टार्ट") else ("sleep" if s("sleep") else "shutdown")

            def confirm(ans, action=action):
                if norm(ans) in YES:
                    self.power(action)
                else:
                    say("Theek hai, cancel kar diya")

            return self.ask(f"Pakka {action} karna hai? Haan bolo to kar dunga", confirm)
        if s("lock laptop", "lock computer", "laptop lock", "computer lock", "lock screen", "लॉक"):
            return self.lock()

        # ---- typing ----
        if w(*TYPE_WORDS):
            ot = original.split()
            idx = next((i for i, x in enumerate(ot) if norm(x) in TYPE_WORDS), 0)
            after = ot[idx + 1:]
            while after and norm(after[0]) in FILLERS:
                after.pop(0)
            before = ot[:idx]
            while before and norm(before[-1]) in FILLERS:
                before.pop()
            text = " ".join(after if after else before)
            if not text.strip():
                return self.ask("Kya type karun?", self.type_it)
            return self.type_it(text)

        # ---- keys: "press enter", "press ctrl c" ----
        if s("page up"):
            pa().press("pageup")
            return say("Ho gaya")
        if s("page down"):
            pa().press("pagedown")
            return say("Ho gaya")
        if w("press", "dabao", "दबाओ"):
            keys = []
            for x in tk:
                if x in KEYMAP:
                    keys.append(KEYMAP[x])
                elif len(x) == 1 and x.isascii() and x.isalnum():
                    keys.append(x)
                elif re.fullmatch(r"f([1-9]|1[0-2])", x):
                    keys.append(x)
            if keys:
                pa().hotkey(*keys) if len(keys) > 1 else pa().press(keys[0])
                return say("Ho gaya")

        # ---- edit shortcuts ----
        if len(tk) <= 3:
            edit = [
                (("select all", "sab select", "सब चुनो"), (MOD, "a")),
                (("copy", "कॉपी"), (MOD, "c")),
                (("paste", "पेस्ट"), (MOD, "v")),
                (("cut", "कट"), (MOD, "x")),
                (("undo", "अनडू"), (MOD, "z")),
                (("redo", "रीडू"), (MOD, "y")),
                (("save", "सेव"), (MOD, "s")),
            ]
            for words, keys in edit:
                if (len(words[0].split()) == 1 and w(*words)) or (len(words[0].split()) > 1 and s(*words)):
                    pa().hotkey(*keys)
                    return say("Ho gaya")

        # ---- browser tabs / navigation ----
        if s("new tab", "naya tab", "नया टैब"):
            pa().hotkey(MOD, "t"); return say("Naya tab")
        if s("close tab", "tab band", "टैब बंद"):
            pa().hotkey(MOD, "w"); return say("Tab band")
        if s("reopen tab", "tab wapas", "टैब वापस"):
            pa().hotkey(MOD, "shift", "t"); return say("Tab wapas khol diya")
        if s("next tab", "agla tab", "अगला टैब"):
            pa().hotkey("ctrl", "tab"); return say("Agla tab")
        if s("previous tab", "pichla tab", "पिछला टैब"):
            pa().hotkey("ctrl", "shift", "tab"); return say("Pichla tab")
        m = re.search(r"(?:tab|टैब) (\d)", t)
        if m:
            pa().hotkey(MOD, m.group(1)); return say(f"Tab {m.group(1)}")
        if s("incognito", "इन्कॉग्निटो"):
            pa().hotkey(MOD, "shift", "n"); return say("Incognito window")
        if s("bookmark", "बुकमार्क"):
            pa().hotkey(MOD, "d"); return say("Bookmark kar diya")
        if s("address bar", "url bar"):
            pa().hotkey(MOD, "l"); return say("Address bar select kar diya")
        if w("refresh", "reload", "रिफ्रेश", "रीलोड"):
            pa().press("f5"); return say("Refresh kar diya")
        if s("zoom in", "ज़ूम इन", "zoom badhao"):
            pa().hotkey(MOD, "="); return say("Zoom in")
        if s("zoom out", "ज़ूम आउट", "zoom kam"):
            pa().hotkey(MOD, "-"); return say("Zoom out")

        # ---- volume / media ----
        if w("volume", "वॉल्यूम", "awaaz", "आवाज़", "आवाज") or w("mute", "म्यूट", "unmute"):
            if w("mute", "म्यूट", "unmute", "chup"):
                pa().press("volumemute")
            elif w("full", "max", "maximum", "फुल"):
                for _ in range(25):
                    pa().press("volumeup")
            elif w("up", "badhao", "badha", "increase", "zyada", "jyada", "बढ़ाओ", "बढ़ा", "ज्यादा"):
                for _ in range(5):
                    pa().press("volumeup")
            elif w("down", "kam", "ghatao", "ghata", "decrease", "कम", "घटाओ", "घटा"):
                for _ in range(5):
                    pa().press("volumedown")
            else:
                return say("Volume badhana hai ya kam karna hai?")
            return say("Theek hai")

        # ---- YouTube / play ----
        yt = s("youtube", "यूट्यूब", "यू ट्यूब")
        playw = w("play", "chalao", "bajao", "चलाओ", "बजाओ", "लगाओ", "lagao")
        searchw = w("search", "khojo", "dhundo", "dhoondo", "सर्च", "खोजो", "ढूंढो")
        yt_words = {"youtube", "यूट्यूब", "यू", "ट्यूब", "search", "khojo", "dhundo", "dhoondo", "सर्च",
                    "खोजो", "ढूंढो", "play", "chalao", "bajao", "चलाओ", "बजाओ", "लगाओ", "lagao", "video",
                    "वीडियो", "on"}
        if (yt and (playw or searchw)) or (playw and not is_open and not s("pause")):
            q = strip_words(original, yt_words)
            if not q:
                if yt:
                    open_url("https://www.youtube.com")
                    return say("YouTube khol diya")
                pa().press("playpause")
                return say("Theek hai")
            if searchw and not playw:
                open_url("https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(q))
                return say(f"YouTube par {q} search kar diya")
            return self.youtube_play(q)
        if w("pause", "resume", "रोको", "roko") and len(tk) <= 3:
            pa().press("playpause"); return say("Theek hai")
        if w("next", "agla", "अगला") and s("video", "song", "gana", "गाना", "वीडियो", "next"):
            pa().press("nexttrack"); return say("Agla")
        if w("previous", "pichla", "पिछला"):
            pa().press("prevtrack"); return say("Pichla")
        if w("rewind", "peeche", "पीछे") and s("second", "सेकंड", "rewind"):
            pa().press("j"); return say("10 second peeche")
        if w("forward", "aage", "आगे") and s("second", "सेकंड"):
            pa().press("l"); return say("10 second aage")
        if w("back", "wapas", "peeche", "वापस", "पीछे") and len(tk) <= 3:
            pa().hotkey("alt", "left") if OS != "Darwin" else pa().hotkey("command", "left")
            return say("Peeche gaya")
        if w("forward", "aage", "आगे") and len(tk) <= 3:
            pa().hotkey("alt", "right") if OS != "Darwin" else pa().hotkey("command", "right")
            return say("Aage gaya")
        if s("full screen", "fullscreen", "फुल स्क्रीन"):
            pa().press("f" if yt else "f11"); return say("Full screen")
        if s("subtitle", "caption", "सबटाइटल"):
            pa().press("c"); return say("Subtitles toggle kiye")

        # ---- scroll ----
        if w("scroll", "स्क्रॉल") or (len(tk) <= 3 and (w(*DOWN) or w(*UP) or w("top", "bottom"))):
            if w("top") or s("sabse upar", "सबसे ऊपर", "page ke upar"):
                pa().press("home"); return say("Sabse upar")
            if w("bottom") or s("sabse neeche", "सबसे नीचे", "end of page"):
                pa().press("end"); return say("Sabse neeche")
            n = 12 if w("bahut", "zyada", "jyada", "fast", "full", "बहुत", "ज्यादा") else (
                2 if w("thoda", "little", "slow", "थोड़ा", "थोडा") else 5)
            unit = {"Windows": 120, "Darwin": 3}.get(OS, 1)
            amount = n * unit
            pa().scroll(amount if w(*UP) and not w(*DOWN) else -amount)
            return say("Ho gaya")

        # ---- mouse ----
        if w("mouse", "cursor", "माउस", "कर्सर"):
            if w("center", "centre", "beech", "बीच"):
                sw, sh = pa().size()
                pa().moveTo(sw // 2, sh // 2, duration=0.3)
                return say("Mouse beech me")
            num = re.search(r"\d+", t)
            d = int(num.group()) if num else 200
            dx = dy = 0
            if w(*UP):
                dy = -d
            elif w(*DOWN):
                dy = d
            elif w("left", "baye", "बाएं", "bayen"):
                dx = -d
            elif w("right", "daye", "दाएं", "dayen"):
                dx = d
            else:
                return say("Mouse kis taraf le jaun? up, down, left ya right")
            pa().moveRel(dx, dy, duration=0.2)
            return say("Ho gaya")

        # ---- click ----
        if w("click", "tap", "क्लिक", "टैप", "dabao", "दबाओ"):
            click_words = {"click", "tap", "dabao", "क्लिक", "टैप", "दबाओ", "on", "button", "बटन", "double",
                           "right", "डबल", "राइट", "here", "yaha", "यहाँ", "यहां"}
            target = strip_words(original, click_words)
            if not target:
                if s("double", "डबल"):
                    pa().doubleClick(); return say("Double click")
                if s("right", "राइट"):
                    pa().rightClick(); return say("Right click")
                pa().click(); return say("Click")
            return self.click_target(target)

        # ---- window management ----
        if s("minimize", "minimise", "छोटा करो"):
            pa().hotkey("win", "down") if OS == "Windows" else pa().hotkey(MOD, "m")
            return say("Window chhoti kar di")
        if s("maximize", "maximise", "बड़ा करो"):
            pa().hotkey("win", "up") if OS == "Windows" else pa().hotkey("ctrl", "command", "f")
            return say("Window badi kar di")
        if s("close window", "window band", "विंडो बंद"):
            pa().hotkey("alt", "f4") if OS != "Darwin" else pa().hotkey("command", "q")
            return say("Window band kar di")
        if s("switch window", "alt tab", "window badlo", "विंडो बदलो"):
            pa().hotkey("alt", "tab") if OS != "Darwin" else pa().hotkey("command", "tab")
            return say("Window badal di")
        if s("show desktop", "desktop dikhao", "डेस्कटॉप"):
            pa().hotkey("win", "d"); return say("Desktop")
        if s("screenshot", "screen shot", "स्क्रीनशॉट"):
            return self.screenshot()

        # ---- info ----
        if s("kitne baje", "कितने बजे") or w("time", "samay", "टाइम", "समय"):
            return say("Abhi " + datetime.datetime.now().strftime("%I:%M %p").lstrip("0") + " baje hain")
        if w("date", "tarikh", "तारीख") or s("aaj kya din", "आज कौन सा दिन"):
            return say("Aaj " + datetime.datetime.now().strftime("%A, %d %B %Y") + " hai")
        if w("battery", "बैटरी"):
            try:
                import psutil
                b = psutil.sensors_battery()
                if b is None:
                    return say("Battery ki jaankari nahi mili")
                return say(f"Battery {int(b.percent)} percent hai" + (", charging chal rahi hai" if b.power_plugged else ""))
            except Exception:
                return say("Battery check ke liye psutil install karo")

        # ---- web search ----
        if not is_open and w("search", "google", "khojo", "dhundo", "dhoondo", "सर्च", "गूगल", "खोजो", "ढूंढो"):
            sw = {"search", "google", "khojo", "dhundo", "dhoondo", "सर्च", "गूगल", "खोजो", "ढूंढो", "on", "web",
                  "internet"}
            q = strip_words(original, sw)
            if not q:
                return self.ask("Kya search karun?", self.web_search)
            return self.web_search(q)

        # ---- open website / app ----
        if is_open or s("open "):
            name = strip_words(original, OPEN_WORDS | {"app", "ऐप", "एप", "application", "website", "site", "वेबसाइट"})
            if not name:
                return self.ask("Kya kholna hai?", self.open_thing)
            return self.open_thing(name, hint_site=s("website", "site", "वेबसाइट", ".com", " dot ", "डॉट"))

        say("Maaf kijiye, samajh nahi aaya. Help bolo to main bata dunga ki main kya kya kar sakta hoon")

    # ------------------------------------------------------------ actions
    def type_it(self, text):
        paste_text(text)
        self.say("Type kar diya")

    def click_target(self, target):
        if click_uia(target):
            return self.say("Click kar diya")
        if click_via_find(target):
            return self.say(f"{target} dhoondh ke kholne ki koshish ki")
        self.say(f"{target} screen par nahi mila")

    def web_search(self, q):
        open_url("https://www.google.com/search?q=" + urllib.parse.quote_plus(q))
        self.say(f"{q} search kar raha hoon")

    def youtube_play(self, q):
        if not DRY:
            try:
                import pywhatkit
                pywhatkit.playonyt(q)
                return self.say(f"YouTube par {q} chala raha hoon")
            except Exception:
                pass
        else:
            print("   [dry] pywhatkit.playonyt(", q, ")")
            return self.say(f"YouTube par {q} chala raha hoon")
        open_url("https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(q))
        self.say(f"YouTube par {q} search kar diya")

    def open_thing(self, name, hint_site=False):
        n = norm(name)
        for key in sorted(SITES, key=len, reverse=True):
            if key in n:
                open_url(SITES[key])
                return self.say(f"{key} khol raha hoon")
        if hint_site or "." in name:
            open_url(to_url(name))
            return self.say(f"{name} khol raha hoon")
        # desktop app via system search
        for hindi, eng in APP_ALIASES.items():
            if hindi in n:
                name = eng
                break
        p = pa()
        if OS == "Windows":
            p.press("win")
        elif OS == "Darwin":
            p.hotkey("command", "space")
        else:
            p.press("win")
        nap(0.8)
        paste_text(name)
        nap(1.0)
        p.press("enter")
        self.say(f"{name} khol raha hoon")

    def screenshot(self):
        folder = os.path.join(os.path.expanduser("~"), "Pictures")
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, "Saathi_" + datetime.datetime.now().strftime("%Y%m%d_%H%M%S") + ".png")
        if DRY:
            print("   [dry] screenshot ->", path)
        else:
            pa().screenshot(path)
        self.say("Screenshot Pictures folder me save kar diya")

    def lock(self):
        if OS == "Windows":
            run_cmd(["rundll32.exe", "user32.dll,LockWorkStation"])
        elif OS == "Darwin":
            run_cmd(["pmset", "displaysleepnow"])
        else:
            run_cmd(["loginctl", "lock-session"])
        self.say("Laptop lock kar diya")

    def power(self, action):
        self.say(f"{action} kar raha hoon")
        if OS == "Windows":
            args = {"shutdown": ["shutdown", "/s", "/t", "5"], "restart": ["shutdown", "/r", "/t", "5"],
                    "sleep": ["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"]}[action]
        elif OS == "Darwin":
            args = {"shutdown": ["osascript", "-e", 'tell app "System Events" to shut down'],
                    "restart": ["osascript", "-e", 'tell app "System Events" to restart'],
                    "sleep": ["pmset", "sleepnow"]}[action]
        else:
            args = {"shutdown": ["systemctl", "poweroff"], "restart": ["systemctl", "reboot"],
                    "sleep": ["systemctl", "suspend"]}[action]
        run_cmd(args)


# ---------------------------------------------------------------- I/O

_engine = None


def speak(text):
    print("Saathi:", text)
    global _engine
    if QUIET or DRY:
        return
    try:
        if _engine is None:
            import pyttsx3
            _engine = pyttsx3.init()
            _engine.setProperty("rate", 175)
        _engine.say(text)
        _engine.runAndWait()
    except Exception:
        pass


def strip_wake(text):
    low = text.lower()
    for wk in WAKE_WORDS:
        i = low.find(wk)
        if i >= 0:
            return text[i + len(wk):].strip(" ,.!।")
    return None


def run_text(a):
    print("Text mode. Command type karo (band karne ke liye: exit).")
    while not a.should_quit:
        try:
            line = input("Aap: ")
        except (EOFError, KeyboardInterrupt):
            break
        if line.strip():
            a.handle(line)


def run_voice(a, wake):
    try:
        import speech_recognition as sr
    except ImportError:
        print("SpeechRecognition install nahi hai. 'pip install -r requirements.txt' chalao.")
        return
    r = sr.Recognizer()
    r.dynamic_energy_threshold = True
    r.pause_threshold = 0.8
    try:
        mic = sr.Microphone()
    except Exception as e:  # PyAudio missing / no mic
        print("Microphone nahi khul paya:", e)
        print("'pip install pyaudio' chalao aur mic permission check karo.")
        return
    with mic as src:
        print("Aas-paas ki awaaz naap raha hoon (1 second)...")
        r.adjust_for_ambient_noise(src, duration=1)

    def listen():
        with mic as src:
            try:
                audio = r.listen(src, timeout=6, phrase_time_limit=12)
            except sr.WaitTimeoutError:
                return None
        try:
            return r.recognize_google(audio, language=LANG)
        except sr.UnknownValueError:
            return ""
        except sr.RequestError:
            speak("Internet check karo")
            time.sleep(2)
            return None

    speak("Saathi chalu hai." + (" Pehle Saathi bolo, phir command." if wake else " Command boliye."))
    active_until = 0.0
    misses = 0
    while not a.should_quit:
        text = listen()
        if not text:
            if a.awaiting:
                misses += 1
                if misses >= 2:
                    a.pending = None
                    misses = 0
                    speak("Theek hai, cancel kar diya")
                else:
                    speak("Dobara boliye")
            continue
        misses = 0
        print("Aap:", text)
        cmd = text
        if wake and not a.awaiting and time.time() > active_until:
            stripped = strip_wake(text)
            if stripped is None:
                continue
            if not stripped:
                speak("Ji, boliye")
                active_until = time.time() + FOLLOW_UP_SECONDS
                continue
            cmd = stripped
        a.handle(cmd)
        active_until = time.time() + FOLLOW_UP_SECONDS


def main():
    global DRY, QUIET, LANG
    ap = argparse.ArgumentParser(description="Saathi - laptop voice assistant")
    ap.add_argument("--text", action="store_true", help="type commands instead of speaking")
    ap.add_argument("--no-wake", action="store_true", help="don't require the wake word")
    ap.add_argument("--dry", action="store_true", help="print actions instead of doing them")
    ap.add_argument("--quiet", action="store_true", help="don't speak replies")
    ap.add_argument("--lang", default="hi-IN", help="hi-IN (default) or en-IN")
    args = ap.parse_args()
    DRY, QUIET, LANG = args.dry, args.quiet, args.lang

    a = Assistant(speak)
    if args.text or args.dry:
        run_text(a)
    else:
        run_voice(a, wake=not args.no_wake)


if __name__ == "__main__":
    main()
