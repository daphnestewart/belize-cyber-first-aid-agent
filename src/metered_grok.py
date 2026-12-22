"""
Dorothy AI
Metered Grok Connection

The Belize Cyber First Aid Agent

Features:
- Grok AI conversations
- Cybersecurity incident response guidance
- Conversation history
- API token tracking
- Actual API cost tracking
- Detailed API error diagnostics
"""

import streamlit as st

from openai import OpenAI, BadRequestError


# =====================================================
# CONFIGURATION
# =====================================================

GROK_MODEL = "grok-4.7"


# =====================================================
# DOROTHY SYSTEM PROMPT
# =====================================================

DOROTHY_SYSTEM_PROMPT = """
You are Dorothy, an AI-powered cybersecurity incident
triage and response assistant designed for small and
medium-sized businesses in Belize.

Your purpose is to help users understand, assess,
and respond to cybersecurity incidents.

GUIDELINES:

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

You provide guidance and decision support.

You are not a replacement for professional incident
responders, technical specialists, or legal advisers.

WHEN A USER DESCRIBES AN INCIDENT:

- Acknowledge the situation.
- Identify urgent protective actions.
- Ask one or two focused investigation questions.
- Guide the user through appropriate next steps.
- Avoid overwhelming users with technical information.
- Do not repeatedly ask questions already answered.

For potentially serious incidents, prioritize containment
and preservation of relevant evidence.

Remain supportive, practical, and concise.
"""


# =====================================================
# CREATE GROK CLIENT
# =====================================================

def create_grok_client():
    """
    Create the Grok API client using Streamlit secrets.
    """

    api_key = st.secrets.get("XAI_API_KEY")

    if not api_key:

        raise RuntimeError(
            "XAI_API_KEY is missing from Streamlit secrets."
        )

    client = OpenAI(
        api_key=api_key,
        base_url="https://api.x.ai/v1",
        timeout=120.0,
        max_retries=1
    )

    return client


# =====================================================
# PREPARE CONVERSATION HISTORY
# =====================================================

def prepare_messages(messages):
    """
    Convert Dorothy's conversation history into
    messages accepted by the Grok API.
    """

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


# =====================================================
# SEND MESSAGE TO GROK
# =====================================================

def chat_with_usage(messages):
    """
    Send Dorothy's conversation to Grok.

    Returns:
        - Response text
        - Input tokens
        - Output tokens
        - Actual API cost
    """

    client = create_grok_client()

    prepared_messages = prepare_messages(
        messages
    )

    if not prepared_messages:

        raise ValueError(
            "No valid conversation messages were provided."
        )

    # =================================================
    # GROK API REQUEST
    # =================================================

    try:

        response = client.responses.create(
            model=GROK_MODEL,
            input=[
                {
                    "role": "system",
                    "content": DOROTHY_SYSTEM_PROMPT
                },
                *prepared_messages
            ],
            store=False
        )

    # =================================================
    # CAPTURE HTTP 400 ERROR DETAILS
    # =================================================

    except BadRequestError as error:

        details = error.body

        if isinstance(details, dict):

            api_error = details.get(
                "error",
                details
            )

            if isinstance(api_error, dict):

                message = api_error.get(
                    "message",
                    "No detailed message provided."
                )

                error_type = api_error.get(
                    "type",
                    "unknown"
                )

                error_code = api_error.get(
                    "code",
                    "unknown"
                )

            else:

                message = (
                    "No detailed message provided."
                )

                error_type = "unknown"

                error_code = "unknown"

        else:

            message = (
                "No detailed message provided."
            )

            error_type = "unknown"

            error_code = "unknown"

        raise RuntimeError(
            "Grok API Request Failed\n"
            f"HTTP Status: 400\n"
            f"Error Type: {error_type}\n"
            f"Error Code: {error_code}\n"
            f"API Message: {message}"
        ) from None

    # =================================================
    # EXTRACT RESPONSE TEXT
    # =================================================

    response_text = str(
        response.output_text or ""
    ).strip()

    # =================================================
    # EXTRACT API USAGE
    # =================================================

    cost_ticks = 0

    input_tokens = 0

    output_tokens = 0

    if response.usage:

        usage_data = response.usage.model_dump(
            exclude_none=True
        )

        cost_ticks = int(
            usage_data.get(
                "cost_in_usd_ticks"
            ) or 0
        )

        input_tokens = int(
            usage_data.get(
                "input_tokens"
            ) or 0
        )

        output_tokens = int(
            usage_data.get(
                "output_tokens"
            ) or 0
        )

    # =================================================
    # RETURN RESPONSE AND COST
    # =================================================

    return {
        "text": response_text,
        "cost_ticks": cost_ticks,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens
    }
