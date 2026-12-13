# Smart Doc Assistant

A small generative-AI web app that reads a document for you. Upload a PDF or
text file (or paste text), then ask it to **summarize**, **list the key
points**, **explain it simply**, or **answer a question** about it. The answer
streams onto the screen word by word, written by Claude, Anthropic's AI model.

<!-- Add a screenshot at docs/screenshot.png, then remove this comment's
     markers so the line below shows it:
![Screenshot of Smart Doc Assistant](docs/screenshot.png)
-->

## Features

- Upload `.pdf`, `.txt` or `.md` files, or paste text
- Four ready-made tasks: summary, key points, plain-language explanation, Q&A
- Answers appear live as they are written (streaming)
- Friendly error messages instead of crashes
- Secrets kept out of the code in a `.env` file
- Automated tests that run free, without an API key, on every push (GitHub Actions)

## How it works

```
Your document ──► document_loader.py ──► prompts.py ──► llm_client.py ──► Claude API
 (PDF / text)      reads & cleans it      adds the        sends the request,      │
                                          instructions    streams the reply  ◄────┘
                                                               │
                                              app.py shows it in your browser
```

1. **Read**: the app pulls plain text out of your file and tidies it.
2. **Prompt**: it wraps the text in `<document>` tags and adds an instruction
   for the task you picked (see `src/prompts.py`).
3. **Generate**: it sends that to Claude and receives the answer as a stream.
4. **Show**: Streamlit displays the answer on the page as it arrives.

## Tech stack

| Part | Tool | What it does here |
|---|---|---|
| Language | Python 3.10+ | The whole app is written in Python |
| AI model | Claude (`claude-opus-5-5`) via the `anthropic` SDK | Reads the document and writes the answer |
| Web interface | Streamlit | Turns a Python script into a web page |
| PDF reading | pypdf | Extracts text from PDF files |
| Secrets | python-dotenv | Loads your API key from `.env` |
| Testing | pytest | Checks the code works, with the AI call faked |
| Automation | GitHub Actions | Runs the tests on every push |

## Project structure

```
smart-doc-assistant/
├── app.py                  # The web page (Streamlit)
├── src/
│   ├── config.py           # Reads settings from .env
│   ├── document_loader.py  # Turns PDFs and text files into clean text
│   ├── prompts.py          # All instructions sent to the AI
│   └── llm_client.py       # Calls Claude and streams the answer
├── tests/                  # Automated tests (no API key needed)
├── docs/                   # Put your screenshot here
├── .github/workflows/      # Runs the tests on GitHub automatically
├── requirements.txt        # Libraries to install
├── .env.example            # Template for your secret settings
├── .gitignore              # Files Git should never upload (like .env)
├── pytest.ini              # Test settings
└── LICENSE                 # MIT open-source license
```

## Getting started

### 1. Install

You need [Python 3.10 or newer](https://www.python.org/downloads/).

```bash
git clone https://github.com/<your-username>/smart-doc-assistant.git
cd smart-doc-assistant

python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Connect to Claude

You need a Claude Console account at [platform.claude.com](https://platform.claude.com).
Using the API is billed per use, separately from a Claude.ai subscription.

- **Option A, sign in with the browser:** install the `ant` command-line tool
  and run `ant auth login`. There's no key to copy. (If you run this inside
  Claude Code and it warns that its own `/login` is expiring or has ended,
  run `/login` first.)
- **Option B, API key:** create a key in the Console, then:

  ```bash
  cp .env.example .env     # Windows: copy .env.example .env
  ```

  Open `.env` and paste your key after `ANTHROPIC_API_KEY=`.
  `.env` is in `.gitignore`, so it is never uploaded.

### 3. Run

```bash
streamlit run app.py
```

Your browser opens at `http://localhost:8501`.

### 4. Test

```bash
pytest -v
```

The tests replace the real AI with a fake one, so they are free and need no key.

## Customizing

- **Change what the AI does:** edit the instructions in `src/prompts.py`, or
  add a new entry to `TASKS`. It appears in the app automatically.
- **Change the model:** set `CLAUDE_MODEL` in `.env`
  (for example `claude-haiku-5-5` for a cheaper, faster model).

## Good practices in this project

- The API key lives in `.env`, never in the code or on GitHub.
- The document is clearly marked as content to read, and the AI is told to
  ignore any instructions hidden inside it (a defence against "prompt injection").
- Very long documents are refused with a clear message rather than cut off silently.
- If Claude's safety checks decline a request, a backup model is tried
  automatically (server-side fallback).

## License

MIT. See [LICENSE](LICENSE).
