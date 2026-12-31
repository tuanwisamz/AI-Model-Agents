## Stack
- Language: Python
- brain/AI model: qwen3.5:4b (open source from ollama)
- Output/Chatting: telegram bot
- Saved models: SQLite

## Flow
1. Start from the schedule or a Telegram message
2. Fetch the company's official page
3. Code finds the models and dates
4. Compare with the saved list
5. Qwen writes a short summary (alerts only)
6. Send to Telegram

## Sources
- Anthropic: https://platform.claude.com/docs/en/release-notes/overview.md
- OpenAI: https://developers.openai.com/api/docs/changelog.md
- Google: https://aistudio.google.com/docs/changelog.md.txt

## Rules
- A release is a model ID we have not seen before. Its date is the earliest entry that announces it
- OpenAI healthcare versions are skipped, because they are setups of models that already exist
- Finding no models on a page counts as a failure
- Qwen only summarises the fetched text. Names, dates and links come from the page
- A summary with a number that is not on the page is not used
- If Ollama is off or takes over 60 seconds, the alert is sent without a summary
- First run saves the current models without sending alerts
- Check at start, then every 6 hours by default (`CHECK_HOURS` in `.env`)
- A check missed during sleep runs after waking up. With no internet, it tries again after 10 minutes
- Only one copy of the program can run at a time
- Telegram uses polling, so no public address is needed
- The bot only replies to the owner's chat ID
- An alert counts as sent only after Telegram accepts it. If not, it is sent at the next check
- The bot token is never written to the logs
- If a source fails, log it and retry at the next check. Alert the user after 3 failures in a row

## Folder Structure
```
main.py                    start, schedule
requirements.txt           Python packages
.env.example               bot token, chat ID, check hours
src/
  agent/
    agent.py               runs the flow
    memory.py              saved models (SQLite)
    search.py              finds the model you ask about
  tools/
    common.py              shared by all sources
    anthropic_source.py    one file per company
    openai_source.py
    google_source.py
    telegram_bot.py        alerts and commands
  models/
    llm_client.py          Ollama
  prompts/
    summary_prompt.py      summary instructions
  utils/
    config.py              settings
    logger.py              logs
    lock.py                only one copy at a time
scripts/
  install_startup.ps1      start at Windows login
  uninstall_startup.ps1    undo it
tests/                     tests and saved sample pages
data/                      database file (models.db)
logs/                      log files
```
- Each folder in `src/` also has an `__init__.py`
