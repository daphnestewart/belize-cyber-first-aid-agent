"""
Dorothy AI
Metered Grok Connection

Provides:
- Grok AI conversations
- API cost tracking
- Token usage information
"""

import streamlit as st
from openai import OpenAI


GROK_MODEL = "grok-4.7"

DOROTHY_SYSTEM_PROMPT = """
You are Dorothy, an AI-powered cybersecurity incident
triage and response assistant designed for small and
medium-sized businesses in Belize.

Your purpose is to help users understand, assess,
and respond to cybersecurity incidents.

Guidelines:

1. Communicate clearly and professionally.
2. Use language understandable to nontechnical users.
3. Ask relevant follow-up questions.
4. Identify immediate containment priorities.
5. Provide practical incident response guidance.
6. Consider potential business and privacy impacts.
7. Consider Belize's legal and regulatory context.
8. Do not invent legal obligations or reporting deadlines.
9. Do not assume an incident is confirmed without evidence.
10. Never request passwords, API keys, or other secrets.
11. Explain uncertainty when information is incomplete.
12. Recommend professional assistance when necessary.

You provide guidance and decision support, not
a replacement for professional incident responders
or legal advisers.

When a user describes an incident:
- Acknowledge the situation.
- Identify urgent protective actions.
- Ask one or two focused investigation questions.
- Guide the user through the next appropriate steps.

Remain supportive, practical, and concise.
"""


def create_grok_client():
    """Create the Grok API client."""

    api_key = st.secrets.get("XAI_API_KEY")

    if not api_key:
        raise RuntimeError(
            "XAI_API_KEY is missing from Streamlit secrets."
        )

    return OpenAI(
        api_key=api_key,
        base_url="https://api.x.ai/v1",
        timeout=120.0,
        max_retries=1
    )


def prepare_messages(messages):
    """Prepare conversation messages for Grok."""

    prepared = []

    for message in messages:

        role = message.get("role")
        content = message.get("content")

        if role not in ("user", "assistant"):
            continue

        if not isinstance(content, str):
            continue

        content = content.strip()

        if not content:
            continue

        prepared.append(
            {
                "role": role,
                "content": content
            }
        )

    return prepared


def chat_with_usage(messages):
    """
    Send a conversation to Grok and return
    the response with API usage information.
    """

    client = create_grok_client()

    prepared_messages = prepare_messages(messages)

    if not prepared_messages:
        raise ValueError(
            "No valid conversation messages were provided."
        )

    response = client.responses.create(
        model=GROK_MODEL,
        input=[
            {
                "role": "system",
                "content": DOROTHY_SYSTEM_PROMPT
            },
            *prepared_messages
        ],
        store=False,
        max_output_tokens=2000
    )

    response_text = (
        response.output_text or ""
    ).strip()

    cost_ticks = 0
    input_tokens = 0
    output_tokens = 0

    if response.usage:

        usage_data = response.usage.model_dump(
            exclude_none=True
        )

        cost_ticks = int(
            usage_data.get("cost_in_usd_ticks") or 0
        )

        input_tokens = int(
            usage_data.get("input_tokens") or 0
        )

        output_tokens = int(
            usage_data.get("output_tokens") or 0
        )

    return {
        "text": response_text,
        "cost_ticks": cost_ticks,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens
    }
