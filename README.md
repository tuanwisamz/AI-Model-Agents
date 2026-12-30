# AI-Model Agents

Open source local AI Agents that track new AI model releases from Anthropic, OpenAI and Google, and send them to you on Telegram.

**Status:** in progress. It can find and remember new models, but not send alerts yet. See [Phases](docs/phases.md).

## What you need
- Python
- [Ollama](https://ollama.com) with `qwen3.5:4b`
- A Telegram bot (create one with BotFather)

## Try it
```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python main.py --list    # show the newest models
.venv\Scripts\python main.py --check   # find and save new models
```

## Docs
- [About](docs/about.md): what the project does
- [Architecture](docs/architecture.md): stack, flow and folder structure
- [Phases](docs/phases.md): what is done and what is next
