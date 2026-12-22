"""
Dorothy AI
The Belize Cyber First Aid Agent

Authenticated AI Chatbot

Author: Daphne Stewart
Version: 3.1
"""

from pathlib import Path

import streamlit as st

from src.metered_grok import chat_with_usage

from src.usage_manager import (
    get_user_id,
    get_usage,
    reserve_message,
    record_cost,
    get_all_usage,
    ticks_to_usd,
    is_admin,
    get_config
)


# =====================================================
# PAGE CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent

LOGO = BASE_DIR / "assets" / "LogoOnly.png"

st.set_page_config(
    page_title="Dorothy AI",
    page_icon=str(LOGO) if LOGO.exists() else "🛡️",
    layout="wide"
)


# =====================================================
# LOGIN SCREEN
# =====================================================

if not st.user.is_logged_in:

    if LOGO.exists():
        st.image(
            str(LOGO),
            width=180
        )

    st.title("Dorothy AI")

    st.subheader(
        "The Belize Cyber First Aid Agent"
    )

    st.write(
        """
        Welcome to Dorothy.

        Sign in to receive guided cybersecurity
        incident response assistance.
        """
    )

    st.info(
        "Your account includes a monthly "
        "allowance of AI messages."
    )

    if st.button(
        "Sign in with Google",
        type="primary"
    ):

        st.login()

    st.stop()


# =====================================================
# USER INFORMATION
# =====================================================

try:

    user_id = get_user_id()

    usage = get_usage(user_id)

except Exception:

    st.error(
        "Dorothy's account or usage service "
        "is not configured correctly."
    )

    st.stop()


USER_LIMIT = int(
    get_config(
        "DOROTHY_USER_MONTHLY_LIMIT",
        20
    )
)

messages_used = int(
    usage.get(
        "messages_used",
        0
    )
)

remaining = max(
    0,
    USER_LIMIT - messages_used
)

current_cost = ticks_to_usd(
    usage.get(
        "cost_ticks",
        0
    )
)


# =====================================================
# SESSION STATE
# =====================================================

WELCOME_MESSAGE = """
Hello! 👋 I'm Dorothy.

I'm here to help you investigate cybersecurity
incidents affecting your business.

Tell me what's happening in your own words.

I'll ask questions and help you understand
what actions may be needed.

**What seems to be the problem today?**
"""


if "dorothy_messages" not in st.session_state:

    st.session_state.dorothy_messages = [
        {
            "role": "assistant",
            "content": WELCOME_MESSAGE
        }
    ]


# =====================================================
# HEADER
# =====================================================

header_logo, header_text = st.columns(
    [1, 4],
    vertical_alignment="center"
)

with header_logo:

    if LOGO.exists():

        st.image(
            str(LOGO),
            width=150
        )


with header_text:

    st.title("Dorothy AI")

    st.subheader(
        "The Belize Cyber First Aid Agent"
    )

    st.caption(
        "Inspired by Nurse Dorothy Mae Bradley."
    )


st.divider()


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    if LOGO.exists():

        st.image(
            str(LOGO),
            use_container_width=True
        )

    st.subheader("My Account")

    st.write(
        st.user.get(
            "name",
            "Dorothy User"
        )
    )

    st.write(
        st.user.get(
            "email",
            ""
        )
    )

    st.divider()

    st.subheader("Monthly Usage")

    st.metric(
        "AI Messages Used",
        messages_used
    )

    st.metric(
        "Messages Remaining",
        remaining
    )

    st.metric(
        "API Usage Cost",
        f"${current_cost:.4f}"
    )

    st.progress(
        min(
            messages_used / max(USER_LIMIT, 1),
            1.0
        )
    )

    st.caption(
        f"{messages_used} of {USER_LIMIT} "
        "monthly AI messages used."
    )

    st.divider()

    if st.button(
        "Start New Investigation",
        use_container_width=True
    ):

        st.session_state.dorothy_messages = [
            {
                "role": "assistant",
                "content": WELCOME_MESSAGE
            }
        ]

        st.rerun()

    if st.button(
        "Sign Out",
        use_container_width=True
    ):

        st.session_state.dorothy_messages = []

        st.logout()

    st.divider()

    st.warning(
        "Do not share passwords, API keys, "
        "or unredacted customer records."
    )


# =====================================================
# USER USAGE DASHBOARD
# =====================================================

with st.expander(
    "📊 My Usage Dashboard"
):

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Monthly Allowance",
            USER_LIMIT
        )

    with col2:

        st.metric(
            "Messages Used",
            messages_used
        )

    with col3:

        st.metric(
            "Messages Remaining",
            remaining
        )

    st.write(
        f"Recorded API usage this month: "
        f"${current_cost:.6f}"
    )

    st.caption(
        "Usage allowances reset monthly "
        "based on UTC calendar months."
    )


# =====================================================
# CHAT HISTORY
# =====================================================

st.subheader("Chat with Dorothy")

for message in st.session_state.dorothy_messages:

    with st.chat_message(
        message["role"]
    ):

        st.markdown(
            message["content"]
        )


# =====================================================
# MESSAGE LIMIT
# =====================================================

if remaining <= 0:

    st.warning(
        "You have reached your monthly "
        "AI message allowance."
    )

    st.info(
        "You can review your existing "
        "conversation without using "
        "additional API credits."
    )


# =====================================================
# CHAT INPUT
# =====================================================

user_prompt = st.chat_input(
    "Describe the incident or answer Dorothy...",
    disabled=remaining <= 0,
    max_chars=2000
)


# =====================================================
# PROCESS MESSAGE
# =====================================================

if user_prompt and remaining > 0:

    user_prompt = user_prompt.strip()

    if user_prompt:

        try:

            allowed = reserve_message(
                user_id
            )

        except Exception:

            st.error(
                "Dorothy couldn't verify the "
                "remaining usage allowance."
            )

            st.stop()

        if not allowed:

            st.warning(
                "Your account or Dorothy's "
                "overall monthly usage limit "
                "has been reached."
            )

            st.stop()

        st.session_state.dorothy_messages.append(
            {
                "role": "user",
                "content": user_prompt
            }
        )

        with st.chat_message("user"):

            st.write(user_prompt)

        conversation = (
            st.session_state.dorothy_messages[1:]
        )

        with st.chat_message("assistant"):

            try:

                with st.spinner(
                    "Dorothy is reviewing your message..."
                ):

                    result = chat_with_usage(
                        conversation
                    )

                reply = result["text"]

                if not reply:

                    reply = (
                        "I couldn't generate a "
                        "useful response. Please "
                        "try describing the issue "
                        "another way."
                    )

                st.markdown(reply)

                st.session_state.dorothy_messages.append(
                    {
                        "role": "assistant",
                        "content": reply
                    }
                )

                try:

                    record_cost(
                        user_id,
                        result["cost_ticks"]
                    )

                except Exception:

                    st.warning(
                        "The response was generated, "
                        "but its cost could not be "
                        "recorded in the dashboard."
                    )

            except Exception as e:

    st.error(
        "Dorothy encountered an error while "
        "processing your message."
    )

    st.exception(e)

    st.stop()

                st.info(
                    "The request was counted "
                    "against the monthly allowance. "
                    "Please avoid repeatedly "
                    "submitting the same message."
                )

        st.rerun()


# =====================================================
# ADMIN DASHBOARD
# =====================================================

if is_admin():

    st.divider()

    with st.expander(
        "🔐 Dorothy Administrator Dashboard"
    ):

        st.subheader(
            "Monthly Platform Usage"
        )

        try:

            records = get_all_usage()

            global_record = next(
                (
                    record
                    for record in records
                    if record["user_id"]
                    == "__global__"
                ),
                None
            )

            user_records = [
                record
                for record in records
                if record["user_id"]
                != "__global__"
            ]

            global_messages = (
                global_record["messages_used"]
                if global_record
                else 0
            )

            global_cost = (
                ticks_to_usd(
                    global_record["cost_ticks"]
                )
                if global_record
                else 0
            )

            admin1, admin2, admin3 = (
                st.columns(3)
            )

            with admin1:

                st.metric(
                    "Active Users",
                    len(user_records)
                )

            with admin2:

                st.metric(
                    "AI Requests",
                    global_messages
                )

            with admin3:

                st.metric(
                    "Recorded API Cost",
                    f"${global_cost:.4f}"
                )

            st.subheader(
                "User Usage"
            )

            for record in user_records:

                st.write(
                    f"User: "
                    f"{record['user_id'][:12]}..."
                )

                st.write(
                    f"Messages: "
                    f"{record['messages_used']}"
                )

                st.write(
                    f"API Cost: "
                    f"${ticks_to_usd(record['cost_ticks']):.6f}"
                )

                st.divider()

        except Exception:

            st.error(
                "The admin dashboard could "
                "not retrieve usage records."
            )


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.caption(
    """
    Dorothy AI v3.1

    The Belize Cyber First Aid Agent

    AI-assisted incident response guidance
    with authenticated access and usage tracking.
    """
)
