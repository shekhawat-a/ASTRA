Markdown# ASTRA — AI Voice Assistant

A voice-activated personal assistant built in Python. Say **"Orion"** or **"EVA"** to wake it, speak a command, and it answers out loud. ASTRA routes each command between two LLMs — Groq (Llama 3.3 70B) for fast intent classification and casual chat, and Google Gemini for knowledge answers, summarisation, and email drafting — alongside live APIs for weather and news.

## Features

- **Two wake-word personas** — "Orion" and "EVA", mapped to the first two text-to-speech voices on the system (EVA falls back to the only voice on single-voice systems). Switching persona clears conversation memory.
- **LLM intent routing** — Groq classifies every command into `play`, `weather`, `news`, `search`, `chat`, `knowledge`, or `email`, extracting fields such as the city, song, search query/platform, or email recipient/subject as JSON.
- **Live weather** — OpenWeatherMap data interpreted conversationally by Gemini instead of read out as raw numbers.
- **News summaries** — top US headlines from NewsAPI, summarised by Gemini in a few spoken sentences.
- **Music playback** — finds a song on YouTube with `yt-dlp` and opens it in the browser.
- **Web search and website launcher** — searches Google or YouTube, and opens a fixed list of sites (YouTube, Google, LinkedIn, Gmail, Outlook, Zoho Mail, HackerRank, LeetCode, Netflix, Spotify, Prime Video).
- **Voice-commanded email** — Groq extracts the recipient and a subject line, Gemini writes the HTML body, and the message is sent over Gmail SMTP (`smtplib`, STARTTLS).
- **Session memory** — keeps the last 10 exchanges in memory so follow-up questions ("how many centuries does *he* have?") keep their context. Memory clears when the session ends or the persona switches; nothing is persisted to disk.

## How routing works

Every command goes to Groq for classification first. The command is then translated to English (`deep-translator`, auto-detect → English) so the `"open <website>"` check still works if the command was spoken in another language; that check takes precedence over the classified intent.

```mermaid
flowchart TD
    A["Wake word: Orion / EVA<br/>(Google speech recognition)"] --> B["Listen for command"]
    B --> C["Groq llama-3.3-70b-versatile<br/>classify intent + extract fields"]
    C --> D["Translate command to English<br/>(for the open-website check)"]
    D --> E{"Contains 'open'?"}
    E -->|yes| F["Open matching website<br/>(fixed list)"]
    E -->|no| G{"Classified intent"}
    G -->|search| H["Google / YouTube search<br/>in browser"]
    G -->|play| I["yt-dlp YouTube search,<br/>open first result"]
    G -->|weather| J["OpenWeatherMap →<br/>Gemini interprets"]
    G -->|news| K["NewsAPI headlines →<br/>Gemini summarises"]
    G -->|knowledge| L["Gemini answers<br/>with recent history"]
    G -->|chat| M["Groq replies<br/>with session history"]
    G -->|email| N["Groq: recipient + subject<br/>Gemini: HTML body<br/>Gmail SMTP: send"]
    F --> O["Speak response, stay in session"]
    H --> O
    I --> O
    J --> O
    K --> O
    L --> O
    M --> O
    N --> O
    O -->|"stop / bye / exit / quit /<br/>goodbye / shutdown"| A
    O -->|next command| B
Why two LLMs?TaskModelWhyIntent classification + field extractionGroq llama-3.3-70b-versatileFast, structured JSON outputCasual conversationGroq llama-3.3-70b-versatileLow latencyKnowledge answersGemini gemini-3.1-flash-liteAnswer qualityWeather interpretation, news summaryGemini gemini-3.1-flash-liteNatural spoken phrasingEmail body writingGemini gemini-3.1-flash-liteHTML copywritingModel names live in api.py as GROQ_MODEL / GEMINI_MODEL constants.Tech stackComponentTechnologyLanguagePython 3.11+Speech recognitionSpeechRecognition + Google Web Speech APIText to speechpyttsx3 (offline, OS voices)Fast LLM (routing + chat)Groq API — Llama 3.3 70BSmart LLM (knowledge, summaries, email)Google Gemini API — Gemini 3.1 Flash LiteWeather / NewsOpenWeatherMap API / NewsAPIMusicyt-dlp + webbrowserEmailGmail SMTP via smtplibTranslationdeep-translatorConfigpython-dotenvProject structureASTRA/
├── main.py              # wake-word loop, persona/session management
├── voice.py             # speech recognition + text to speech
├── command.py           # command routing + action handlers
├── api.py               # Groq, Gemini, weather, news, email, translation
├── memory.py            # in-session conversation history (last 10 exchanges)
├── tests/               # 30 offline unit tests (all external services mocked)
├── .env.example         # required environment variable names
├── requirements.txt     # runtime dependencies
└── requirements-dev.txt
Setup1. Clone and create a virtual environmentBashgit clone [https://github.com/shekhawat-a/ASTRA.git](https://github.com/shekhawat-a/ASTRA.git)
cd ASTRA
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # macOS/Linux
2. Install dependenciesBashpip install -r requirements.txt
PyAudio (microphone input) may require system audio libraries on Linux/macOS — e.g. sudo apt install portaudio19-dev on Debian/Ubuntu — before pip install succeeds.3. Configure environment variablesBashcp .env.example .env   # then fill in your own values
VariableUsed forWhere to get itGEMINI_API_KEYGemini knowledge/summaries/email bodyaistudio.google.comGROQ_API_KEYGroq intent classification + chatconsole.groq.comNEWS_API_KEYNewsAPI headlinesnewsapi.orgWEATHER_API_KEYOpenWeatherMap weatheropenweathermap.org/apiEMAIL_ADDRESSGmail address emails are sent fromYour Gmail accountEMAIL_PASSWORDGmail App Password (not your account password)Google Account → Security → App Passwords (requires 2-Step Verification).env is git-ignored; never commit real keys.4. RunBashpython main.py
Say "Orion" or "EVA", then speak a command. Say "stop", "bye", "exit", "quit", "goodbye", or "shutdown" to end the session and return to wake-word listening.Example commandsPlaintext"What's the weather in Jaipur?"
"Play Believer by Imagine Dragons"
"Open LinkedIn"
"Search Python tutorials on YouTube"
"Who is APJ Abdul Kalam?"
"What's happening in the news today?"
"Send an email to rahul@example.com about tomorrow's meeting"
"How are you?"
For email, the recipient's full email address has to be part of the spoken command — ASTRA does not look up contacts.Testing30 offline unit tests mock every external service and audio hardware dependency, so they run with no API keys, network, or microphone:Bashpip install -r requirements-dev.txt
python -m pytest -q
# or, with no extra installs:
python -m unittest discover -s tests -t .
The suite covers session memory, news/weather success and error paths, intent JSON parsing (including markdown-fenced or invalid model output), email generation/sending hand-off, command routing precedence, search URL encoding, and exit-word matching.Limitations & notesSpeech recognition, both LLMs, weather, news, translation, and email depend on live APIs and free-tier quotas; only text-to-speech (pyttsx3) runs offline.Conversation history is kept in memory only (last 10 exchanges) and resets when exiting or switching personas.Website launching uses a fixed site list, and news currently fetches top US headlines.