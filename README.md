# AI-Model Agents

Open source local AI Agents that track new AI model releases from Anthropic, OpenAI and Google, and send them to you on Telegram.

**Status:** in progress. It can send alerts and answer questions, but does not check on a schedule yet.

## What you need
- Python
- [Ollama](https://ollama.com) with `qwen3.5:4b`
- A Telegram bot (create one with BotFather)

## Set up
1. Install the packages
```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
copy .env.example .env
```
2. Send `/newbot` to [@BotFather](https://t.me/BotFather) and put the token in `.env` as `BOT_TOKEN`
3. Run `.venv\Scripts\python main.py` and send `/start` to your bot. Your chat ID shows on the screen
4. Put it in `.env` as `OWNER_CHAT_ID` and restart

## Use it
```powershell
.venv\Scripts\python main.py           # start the bot, then send it: Anthropic Opus
.venv\Scripts\python main.py --check   # look for new models and send alerts
.venv\Scripts\python main.py --list    # show the newest models
```

## Docs
- [About](docs/about.md): what the project does
- [Architecture](docs/architecture.md): stack, flow and folder structure
