# Email Drafting Agent

A small agent that reads an incoming email, analyzes it (summary, sentiment,
intent, urgency, action items), and drafts a reply using OpenAI's API.

## Setup

1. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Set your OpenAI API key as an environment variable:

   ```bash
   # macOS/Linux
   export OPENAI_API_KEY="sk-..."

   # Windows PowerShell
   $env:OPENAI_API_KEY = "sk-..."
   ```

3. Run the sample script:

   ```bash
   python email_agent.py
   ```

   This analyzes a built-in sample email and prints the analysis plus a
   drafted reply.

## Usage in your own code

```python
from email_agent import process_email

result = process_email(email_body, tone="professional")
print(result["analysis"])  # EmailAnalysis(summary=..., sentiment=..., ...)
print(result["draft"])     # drafted reply text
```

`tone` can be any descriptive string (e.g. `"friendly"`, `"formal"`, `"brief"`).

## How it works

- `analyze_email(client, email_body)` calls the model with a JSON-mode prompt
  to extract structured fields: summary, sentiment, intent, urgency, and
  action items.
- `generate_draft_response(client, email_body, analysis, tone)` uses that
  analysis to draft a reply matching the appropriate tone and addressing the
  action items.
- `process_email(email_body, tone)` ties both steps together and returns the
  analysis and draft.

## Notes

- Default model is `gpt-4o-mini`; change the `MODEL` constant in
  `email_agent.py` if you want a different model.
- This script only drafts replies — it does not send email or connect to an
  inbox. Wire it into your mail provider's API (Gmail, Outlook, etc.) to read
  incoming messages and save drafts automatically.
