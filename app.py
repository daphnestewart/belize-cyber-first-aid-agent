"""
Dorothy AI
The Belize Cyber First Aid Agent

Authenticated cybersecurity incident response assistant.
"""

import logging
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
    get_config,
)


# =====================================================
# CONFIGURATION
# =====================================================

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent
LOGO = BASE_DIR / "assets" / "LogoOnly.png"

st.set_page_config(
    page_title="Dorothy AI",
    page_icon=str(LOGO) if LOGO.exists() else "🛡️",
    layout="wide",
)


# =====================================================
# WELCOME MESSAGE
# =====================================================

WELCOME_MESSAGE = """
Hello! 👋 I'm Dorothy.

I'm here to help you investigate cybersecurity incidents
affecting your business.

Tell me what's happening in your own words.

I'll ask questions and help you understand what actions
may be needed.

**What seems to be the problem today?**
"""


def fresh_conversation():
    return [
        {
            "role": "assistant",
            "content": WELCOME_MESSAGE
        }
    ]


def safe_limit(secret_name, default):
    """
    Read monthly usage limits safely.
    """

    try:
        return max(
            1,
            int(get_config(secret_name, default))
        )

    except (TypeError, ValueError):
        return default


# =====================================================
# GOOGLE AUTHENTICATION
# =====================================================

if not st.user.is_logged_in:

    if LOGO.exists():
        st.image(
            str(LOGO),
            width=160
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

    if st.button(
        "Sign in with Google",
        type="primary"
    ):
        st.login()

    st.stop()


# =====================================================
# INITIALIZE USER ACCOUNT
# =====================================================

try:

    user_id = get_user_id()

    usage = get_usage(user_id)

except Exception:

    logger.exception(
        "Dorothy authentication or usage initialization failed."
    )

    st.error(
        "Dorothy cannot access the account or usage service. "
        "Please contact the administrator."
    )

    st.stop()


# =====================================================
# MONTHLY USAGE
# =====================================================

user_limit = safe_limit(
    "DOROTHY_USER_MONTHLY_LIMIT",
    20
)

messages_used = int(
    usage.get("messages_used") or 0
)

remaining = max(
    0,
    user_limit - messages_used
)

current_cost = ticks_to_usd(
    usage.get("cost_ticks") or 0
)

admin = is_admin()


# =====================================================
# SESSION STATE
# =====================================================

# Prevent one account's conversation from appearing
# when another Google account signs in.

if st.session_state.get("dorothy_user_id") != user_id:

    st.session_state.dorothy_user_id = user_id

    st.session_state.dorothy_messages = (
        fresh_conversation()
    )


if "dorothy_messages" not in st.session_state:

    st.session_state.dorothy_messages = (
        fresh_conversation()
    )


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
            width=120
        )


with header_text:

    st.title("Dorothy AI")

    st.subheader(
        "The Belize Cyber First Aid Agent"
    )

    st.caption(
        "Inspired by Dorothy Mae Bradley."
    )


st.divider()


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    if LOGO.exists():

        st.image(
            str(LOGO),
            width="stretch"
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
        "Recorded API Cost",
        f"${current_cost:.4f}"
    )

    st.progress(
        min(
            messages_used / user_limit,
            1.0
        )
    )

    st.caption(
        f"{messages_used} of {user_limit} "
        "monthly AI messages used."
    )

    st.divider()

    if st.button(
        "Start New Investigation",
        width="stretch"
    ):

        st.session_state.dorothy_messages = (
            fresh_conversation()
        )

        st.rerun()

    if st.button(
        "Sign Out",
        width="stretch"
    ):

        st.session_state.dorothy_messages = (
            fresh_conversation()
        )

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
            user_limit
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
        f"Recorded monthly API cost: "
        f"${current_cost:.6f}"
    )

    st.caption(
        "Allowances are measured by UTC calendar month. "
        "Counts include reserved attempts."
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

if remaining == 0:

    st.warning(
        "You have reached your monthly "
        "AI message allowance."
    )


# =====================================================
# CHAT INPUT
# =====================================================

user_prompt = st.chat_input(
    "Describe the incident or answer Dorothy...",
    disabled=remaining == 0,
    max_chars=2000
)


# =====================================================
# PROCESS USER MESSAGE
# =====================================================

if user_prompt and user_prompt.strip():

    user_prompt = user_prompt.strip()

    # Check and reserve monthly allowance.

    try:

        allowed = reserve_message(
            user_id
        )

    except Exception:

        logger.exception(
            "Could not reserve Dorothy message quota."
        )

        st.error(
            "Dorothy couldn't verify your remaining "
            "usage allowance. No AI request was sent."
        )

        st.stop()

    if not allowed:

        st.warning(
            "Your account or Dorothy's overall "
            "monthly request limit has been reached."
        )

        st.stop()

    # Save the user's message.

    st.session_state.dorothy_messages.append(
        {
            "role": "user",
            "content": user_prompt
        }
    )

    with st.chat_message("user"):

        st.markdown(
            user_prompt
        )

    # Remove the locally generated welcome message
    # from the API conversation history.

    conversation = (
        st.session_state.dorothy_messages[1:]
    )

    # =================================================
    # GROK AI RESPONSE
    # =================================================

    with st.chat_message("assistant"):

        try:

            with st.spinner(
                "Dorothy is reviewing your message..."
            ):

                result = chat_with_usage(
                    conversation
                )

            reply = str(
                result.get("text") or ""
            ).strip()

            if not reply:

                raise RuntimeError(
                    "Grok returned an empty reply."
                )

            st.markdown(
                reply
            )

            # Save Dorothy's response.

            st.session_state.dorothy_messages.append(
                {
                    "role": "assistant",
                    "content": reply
                }
            )

        except Exception as error:

            logger.exception(
                "Dorothy Grok request failed."
            )

            st.error(
                "Dorothy couldn't complete this AI request. "
                "The request was counted toward your allowance."
            )

            # Display detailed errors only to the admin.
            # This helps us diagnose the current issue.

            if admin:
                st.exception(error)

            # Important:
            # Stop here instead of rerunning immediately.

            st.stop()

        # =============================================
        # RECORD API COST
        # =============================================

        try:

            record_cost(
                user_id,
                int(
                    result.get("cost_ticks") or 0
                )
            )

        except Exception:

            logger.exception(
                "Dorothy Grok cost could not be recorded."
            )

            st.warning(
                "Dorothy replied, but the dashboard "
                "could not record the API cost."
            )

            st.stop()

    # Only refresh after successful response processing.

    st.rerun()


# =====================================================
# ADMINISTRATOR DASHBOARD
# =====================================================

if admin:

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
                    if record.get("user_id")
                    == "__global__"
                ),
                None
            )

            user_records = [
                record
                for record in records
                if record.get("user_id")
                != "__global__"
            ]

            global_messages = int(
                (global_record or {}).get(
                    "messages_used"
                ) or 0
            )

            global_cost = ticks_to_usd(
                (global_record or {}).get(
                    "cost_ticks"
                ) or 0
            )

            admin1, admin2, admin3 = (
                st.columns(3)
            )

            with admin1:

                st.metric(
                    "Active Users This Month",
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

                user_label = str(
                    record.get(
                        "user_id",
                        "Unknown user"
                    )
                )[:12]

                cost = ticks_to_usd(
                    record.get(
                        "cost_ticks"
                    ) or 0
                )

                st.write(
                    f"User: {user_label}..."
                )

                st.write(
                    f"Messages: "
                    f"{record.get('messages_used', 0)}"
                )

                st.write(
                    f"API Cost: ${cost:.6f}"
                )

                st.divider()

        except Exception:

            logger.exception(
                "Unable to load administrator dashboard."
            )

            st.error(
                "Unable to retrieve the administrator "
                "usage report."
            )


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.caption(
    """
    Dorothy AI

    The Belize Cyber First Aid Agent

    AI-assisted cybersecurity incident response guidance.

    Dorothy does not replace professional incident
    responders or legal advisers.
    """
)
