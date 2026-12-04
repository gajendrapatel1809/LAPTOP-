# Saathi for Laptop – Voice Assistant

Awaaz se laptop control karo: websites kholo, YouTube par kuch bhi chalao, scroll, click, type, tabs, volume, screenshot aur bahut kuch.
Windows par sabse achha chalta hai (Mac/Linux par bhi zyada-tar commands chalte hain).

## Install (Windows)
1. **Python 3.11 ya 3.12** install karo: python.org/downloads. Install karte waqt **"Add Python to PATH"** tick karna zaruri hai. (Python 3.13 par microphone package kabhi-kabhi install nahi hota.)
2. Is zip ko extract karo.
3. **run.bat** par double click karo. Pehli baar 5-10 minute lagenge (internet chahiye), baad me turant khulega.
4. Windows mic permission maange to Allow karo.
5. Jab "Saathi chalu hai" bole, **"Saathi"** bolo aur phir command, jaise *"Saathi YouTube par arijit singh ke gaane chalao"*.

Mac/Linux: terminal me
```
pip install -r requirements.txt
pip install pyaudio
python3 saathi.py
```

## Modes
| Command | Matlab |
|---|---|
| `run.bat` | Voice mode, har command se pehle "Saathi" bolo |
| `run.bat --no-wake` | Bina wake word ke, seedha command bolo |
| `run.bat --text` | Bolne ki jagah type karke commands do (mic na ho to) |
| `run.bat --dry` | Sirf dikhata hai ki kya karega, asli me kuch nahi karta (test ke liye) |
| `run.bat --lang en-IN` | English me bolne ke liye (ya bolo "English mode") |

Command ke baad 15 second tak bina "Saathi" bole agla command de sakte ho. Band karne ke liye bolo **"Saathi band ho jao"**.

## Commands
| Kaam | Bolo |
|---|---|
| YouTube chalana | "YouTube par arijit singh songs chalao", "play despacito" |
| YouTube search | "YouTube par python tutorial search karo" |
| YouTube control | "pause", "resume", "next video", "forward 10 seconds", "rewind 10 seconds", "youtube fullscreen", "subtitles" |
| Website kholna | "open flipkart", "open github", "open vit.ac.in website", "open gmail" |
| Google search | "google par weather search karo", "search karo cricket score" |
| App kholna | "open notepad", "open chrome", "ओपन कैलकुलेटर" |
| Scroll | "scroll down", "thoda upar scroll karo", "bahut neeche", "sabse upar", "sabse neeche" |
| Click | "click", "double click", "right click", "click login", "click sign in" |
| Mouse | "mouse up 300", "mouse left", "mouse center" |
| Type | "type karo" → "Kya type karun?" → jo bologe type hoga. Ya "type karo hello kaise ho". Hindi bhi chalta hai |
| Keys | "press enter", "press ctrl c", "press alt tab", "press f5" |
| Edit | "select all", "copy", "paste", "cut", "undo", "save" |
| Browser | "new tab", "close tab", "next tab", "tab 3", "refresh", "back", "forward", "zoom in", "incognito", "bookmark" |
| Window | "minimize", "maximize", "close window", "switch window", "show desktop" |
| Sound | "volume badhao", "volume kam karo", "mute", "volume full" |
| Info | "time kya hai", "aaj ki date", "battery" |
| System | "screenshot", "laptop lock karo", "shutdown / restart / sleep" (pehle "haan" se confirm puchta hai) |

## Dhyan rakho
- **Emergency stop:** mouse ko screen ke kisi bhi corner me le jao, Saathi ke mouse/keyboard actions ruk jayenge. Ya terminal me Ctrl + C.
- **"click <naam>"** best-effort hai. Windows me window ke button/link naam se dhoondhta hai; browser me Ctrl+F wali trick use karta hai (links ke liye achhi chalti hai). Sabhi websites par pakka nahi chalega. Bina naam ke "click" bologe to jahan mouse hai wahi click hoga, to pehle "mouse ..." se sahi jagah le jao.
- Awaaz ko text me badalne ke liye Google ki service use hoti hai, to **internet chahiye**.
- "YouTube par X chalao" pehla matching video seedha chala deta hai. Agar na chale to search results khul jate hain.
- Typing ke liye Saathi clipboard use karta hai (taaki Hindi bhi chale), to type ke time clipboard me jo tha wo badal jata hai.
- Naye commands `saathi.py` ke `route()` function me add kar sakte ho. Wake word `WAKE_WORDS` me badlo.
