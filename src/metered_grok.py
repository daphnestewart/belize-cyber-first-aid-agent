"""
Dorothy AI
Metered Grok Connection

Author: Daphne Stewart

Provides:
- Grok conversations
- Per-request cost information
- Compatible with existing Grok engine
"""

from src.grok_engine import (
    create_grok_client,
    prepare_messages,
    DOROTHY_SYSTEM_PROMPT,
    GROK_MODEL
)


def chat_with_usage(messages):

    client = create_grok_client()

    prepared_messages = prepare_messages(
        messages
    )

    if not prepared_messages:

        raise ValueError(
            "No valid conversation messages."
        )

    response = client.responses.create(
        model=GROK_MODEL,
        input=[
            {
                "role": "system",
                "content": DOROTHY_SYSTEM_PROMPT
            }
        ] + prepared_messages,
        store=False,
        max_output_tokens=700
    )

    response_text = (
        response.output_text or ""
    ).strip()

    usage = response.usage

    cost_ticks = 0

    input_tokens = 0

    output_tokens = 0

    if usage:

        usage_data = usage.model_dump(
            exclude_none=True
        )

        cost_ticks = int(
            usage_data.get(
                "cost_in_usd_ticks",
                0
            )
        )

        input_tokens = int(
            usage_data.get(
                "input_tokens",
                0
            )
        )

        output_tokens = int(
            usage_data.get(
                "output_tokens",
                0
            )
        )

    return {
        "text": response_text,
        "cost_ticks": cost_ticks,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens
    }
