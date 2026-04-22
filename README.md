# Zawadi Agent

Built during **Build Agents. Ship Tools** at GDGoC Chuka University on April 22, 2026.

This project packages an ADK agent for Zawadi, a freelance designer who wants help turning messy client briefs into polished proposal drafts, quick market research, downloadable pricing reports, and approved outbound emails.

## What is in the repo

- `zawadi_agent/` - the active ADK package
- `03 zawadi agent build1.py` - the original workshop prototype kept for reference
- `.env.example` - safe template for local secrets
- `generated_docs/` - runtime output for generated `.docx` files, ignored by Git

## Quick start

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Fill in `.env` with your API and SMTP credentials, then launch the ADK web UI:

```bash
adk web .
```

Open `http://127.0.0.1:8000`, select `zawadi_agent`, and try a brief like:

> Hi, I need a logo for my new nyama choma spot in Nairobi CBD. Budget is 15,000 KES and I need it by the end of the month.

## Environment variables

| Variable | Required | Purpose |
| --- | --- | --- |
| `GOOGLE_API_KEY` | Yes | Gemini access for ADK |
| `GOOGLE_GENAI_USE_VERTEXAI` | No | Keep `FALSE` for API-key auth |
| `SENDER_EMAIL` | For email only | Sender address used by SMTP |
| `SENDER_APP_PASSWORD` | For email only | App password for the sender inbox |
| `SMTP_HOST` | No | Defaults to `smtp.gmail.com` |
| `SMTP_PORT` | No | Defaults to `587` |
| `SMTP_USE_TLS` | No | Defaults to `true` |

## Project layout

The active code is split by responsibility:

- `agent.py` wires the ADK `root_agent`
- `tools.py` contains proposal, search, report, and email tools
- `documents.py` handles `.docx` generation
- `config.py` loads environment variables and runtime paths

## GitHub prep

This repo is ready for publication:

- local secrets are excluded through `.gitignore`
- generated documents and virtualenv files are ignored
- dependency metadata lives in `pyproject.toml`
- `requirements.txt` installs the package in editable mode

Suggested push flow:

```bash
git add .
git commit -m "Initial commit"
git push -u origin main
```

## Notes

- The workshop prototype file is not the runtime entrypoint; `zawadi_agent/` is.
- `gemini-2.5-flash` is the configured model for the packaged agent.
