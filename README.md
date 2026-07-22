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

### 3. Add the Groq key

Copy `.env.example` to a new file named `.env`, then replace `put_your_key_here` with your key from [Groq Console](https://console.groq.com/keys).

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
GROQ_API_KEY = "your_real_key_here"
```

4. Save the secret and reboot the app.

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

This app reads text that YouTube makes available. If a video has no readable captions, is private, is age-restricted, or is blocked in the server's region, the app may not be able to analyse it. It should now explain that problem instead of showing a technical error.

## Test the link checker

```bash
python -m unittest discover -s tests -v
```

## Built with

[Streamlit](https://streamlit.io), [Agno](https://www.agno.com), and [Groq](https://groq.com).
