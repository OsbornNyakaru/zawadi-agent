# Zawadi Agent - Workshop Starter

Built during **Build Agents. Ship Tools** at GDGoC Chuka University, April 22, 2026.

A freelance business agent for Zawadi, a Kenyan gig-worker who does design work on the side. It turns messy client WhatsApp briefs into clean proposal drafts, can search the web for context, and can send email once approved.

## What's in this repo

- `zawadi_agent/` - the active ADK package with proposal, web search, and email tools
- `03 zawadi agent build1.py` - the earlier single-file workshop build
- `.env` - local API and SMTP settings used by the agent runtime
- `.venv/` - local virtual environment for this checkout

## Run it

```bash
# One-time setup
python -m venv .venv 
source .venv/bin/activate        # Windows: source .venv/Scripts/Activate.ps1
pip install google-adk duckduckgo-search

# Add your Gemini and SMTP settings to .env:
#   GOOGLE_GENAI_USE_VERTEXAI=FALSE
#   GOOGLE_API_KEY=your-key-here
#   SENDER_EMAIL=your-email@example.com
#   SENDER_APP_PASSWORD=your-app-password

# Launch the dev UI from the repo root
adk web .
```

Open `http://127.0.0.1:8000`, select `zawadi_agent`, and try:

> "Hi I need a logo for my new nyama choma spot in Nairobi CBD, budget around 15k, want it by end of the month"

## Model note

The project is now aligned on `gemini-2.5-flash`. Google lists `gemini-2.0-flash` as deprecated, with `gemini-2.5-flash` as the recommended replacement.

## What I learned

*Fill this in - this is your portfolio piece.*

## Next steps

- [ ] Add a tool that emails the proposal via Gmail API
- [ ] Deploy to Cloud Run so it runs 24/7
- [ ] Add a follow-up agent that checks if the client replied

Built with [Google's Agent Development Kit](https://google.github.io/adk-docs/).
