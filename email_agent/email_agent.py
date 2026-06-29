"""Email drafting agent: analyzes an incoming email and drafts a reply using OpenAI's API."""

import json
import os
from dataclasses import dataclass

from openai import OpenAI

MODEL = "gpt-4o-mini"


@dataclass
class EmailAnalysis:
    summary: str
    sentiment: str
    intent: str
    urgency: str
    action_items: list[str]


def _client() -> OpenAI:
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("Set the OPENAI_API_KEY environment variable before running.")
    return OpenAI(api_key=api_key)


def analyze_email(client: OpenAI, email_body: str) -> EmailAnalysis:
    """Extract summary, sentiment, intent, urgency, and action items from an email."""
    response = client.chat.completions.create(
        model=MODEL,
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": (
                    "You analyze incoming emails. Respond with JSON matching this schema: "
                    '{"summary": str, "sentiment": "positive"|"neutral"|"negative", '
                    '"intent": str, "urgency": "low"|"medium"|"high", "action_items": [str]}'
                ),
            },
            {"role": "user", "content": email_body},
        ],
    )
    data = json.loads(response.choices[0].message.content)
    return EmailAnalysis(
        summary=data["summary"],
        sentiment=data["sentiment"],
        intent=data["intent"],
        urgency=data["urgency"],
        action_items=data.get("action_items", []),
    )


def generate_draft_response(
    client: OpenAI,
    email_body: str,
    analysis: EmailAnalysis,
    tone: str = "professional",
) -> str:
    """Generate a draft reply to an email, informed by its analysis."""
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    f"You draft email replies in a {tone} tone. Write only the email body "
                    "text, with no subject line and no commentary."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Original email:\n{email_body}\n\n"
                    f"Analysis:\n"
                    f"- Intent: {analysis.intent}\n"
                    f"- Sentiment: {analysis.sentiment}\n"
                    f"- Urgency: {analysis.urgency}\n"
                    f"- Action items: {', '.join(analysis.action_items) or 'none'}\n\n"
                    "Draft a reply that addresses the action items and matches the "
                    "appropriate tone given the sentiment and urgency."
                ),
            },
        ],
    )
    return response.choices[0].message.content.strip()


def process_email(email_body: str, tone: str = "professional") -> dict:
    """Analyze an email and produce a draft response. Returns both for review."""
    client = _client()
    analysis = analyze_email(client, email_body)
    draft = generate_draft_response(client, email_body, analysis, tone=tone)
    return {"analysis": analysis, "draft": draft}


if __name__ == "__main__":
    sample_email = """
    Hi team,

    I noticed the staging deployment has been failing since this morning. Could
    someone take a look today? We have a client demo tomorrow at 10am and need
    this resolved before then.

    Thanks,
    Jordan
    """

    result = process_email(sample_email)
    analysis = result["analysis"]

    print("=== Analysis ===")
    print(f"Summary: {analysis.summary}")
    print(f"Sentiment: {analysis.sentiment}")
    print(f"Intent: {analysis.intent}")
    print(f"Urgency: {analysis.urgency}")
    print(f"Action items: {analysis.action_items}")
    print("\n=== Draft Response ===")
    print(result["draft"])
