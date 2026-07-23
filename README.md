# YouTube Video Analyser

Turn a public YouTube video into an easy-to-scan report with an overview, timestamps, key ideas, and practical takeaways.

**Live app:** [youtube-video-analyser.streamlit.app](https://youtube-video-analyser.streamlit.app)

## What the app can do

- Accept regular YouTube, Shorts, Live, Embed, and `youtu.be` links.
- Reject broken or non-YouTube links before using the AI service.
- Create a quick summary, detailed notes, or a study guide.
- Show the source video beside the result.
- Keep the report on screen when Streamlit reruns the page.
- Download the finished report as a Markdown notes file.
- Explain common caption, privacy, timeout, and rate-limit problems in plain language.

## Run it on your computer

Think of this as giving the project four things: a clean room, its tools, its key, and a start button.
You need Python 3.10 or newer.

### 1. Make a clean room

```bash
python -m venv .venv
source .venv/bin/activate
```

On Windows, use `.venv\Scripts\activate` for the second command.

### 2. Install the tools

```bash
pip install -r requirements.txt
```

### 3. Add the direct-video key (recommended)

Copy `.env.example` to a new file named `.env`, then replace `put_your_key_here` with a key from [Google AI Studio](https://aistudio.google.com/app/apikey):

```text
GEMINI_API_KEY=your_key_here
```

This is the important new piece: Gemini can read a public YouTube link directly, so the app no longer needs YouTube to expose captions before it can create a report. The project uses Gemini first.

`GROQ_API_KEY` is optional now. If you keep it, the app can use the older captions-and-Groq route as a backup if the direct-video service is unavailable.

Never upload `.env` or `.streamlit/secrets.toml` to GitHub. They are already listed in `.gitignore`, which acts like a “do not pack these files” note for Git.

### 4. Start the app

```bash
streamlit run ui.py
```

## Deploy on Streamlit Community Cloud

1. Open your app in Streamlit Community Cloud.
2. Open **Settings → Secrets**.
3. Add this line, using your real key:

```toml
GEMINI_API_KEY = "your_real_key_here"
```

4. Keep your existing `GROQ_API_KEY` there too if you have one. It is an optional backup.
5. Save the secret and reboot the app.

The main file is `ui.py`. Streamlit reads `requirements.txt`, installs the tools, and then runs that file.

## Project map

```text
YouTube-video-analyser/
├── ui.py                     # Everything the visitor sees and clicks
├── youtube_analyzer.py       # URL checking and the AI analyst instructions
├── requirements.txt          # Python tools the app needs
├── .streamlit/config.toml    # Streamlit colours and theme settings
├── .env.example              # Safe example of the secret-key file
└── tests/                    # Small checks for supported YouTube links
```

## A useful limitation

With `GEMINI_API_KEY`, this app reads a public YouTube video directly; captions are not required. Public videos can still fail if YouTube or the video owner restricts access, or if the AI provider is temporarily busy. The optional caption backup can help when that happens.

## Test the link checker

```bash
python -m unittest discover -s tests -v
```

## Built with

[Streamlit](https://streamlit.io), [Agno](https://www.agno.com), and [Groq](https://groq.com).
