"""
Dorothy AI
The Belize Cyber First Aid Agent

AI Chatbot Interface

Author: Daphne Stewart
Version: 1.0

Powered by Grok through the xAI API.
"""

import streamlit as st
from pathlib import Path

from src.grok_engine import chat_with_dorothy


# =====================================================
# PAGE CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent

LOGO_PATH = BASE_DIR / "assets" / "LogoOnly.png"

st.set_page_config(
    page_title="Dorothy AI | Cyber First Aid",
    page_icon=str(LOGO_PATH) if LOGO_PATH.exists() else "🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# SESSION STATE
# =====================================================

WELCOME_MESSAGE = """
Hello! 👋 I'm **Dorothy**, your Belize Cyber First Aid Assistant.

I'm here to help you understand and respond to cybersecurity
problems affecting your business.

You don't need to know technical terms.

Just tell me what's happening in your own words.

I'll ask questions, help you understand the situation,
and guide you through possible next steps.

**What seems to be the problem today?**
"""


def initialize_session():

    if "dorothy_ai_messages" not in st.session_state:

        st.session_state.dorothy_ai_messages = [
            {
                "role": "assistant",
                "content": WELCOME_MESSAGE
            }
        ]

    if "dorothy_ai_incident_started" not in st.session_state:

        st.session_state.dorothy_ai_incident_started = False

    if "dorothy_ai_message_count" not in st.session_state:

        st.session_state.dorothy_ai_message_count = 0

    if "dorothy_ai_pending_prompt" not in st.session_state:

        st.session_state.dorothy_ai_pending_prompt = None


initialize_session()


# =====================================================
# RESET CONVERSATION
# =====================================================

def reset_conversation():

    st.session_state.dorothy_ai_messages = [
        {
            "role": "assistant",
            "content": WELCOME_MESSAGE
        }
    ]

    st.session_state.dorothy_ai_incident_started = False

    st.session_state.dorothy_ai_message_count = 0

    st.session_state.dorothy_ai_pending_prompt = None


# =====================================================
# HEADER
# =====================================================

header_logo, header_text = st.columns(
    [1, 4],
    vertical_alignment="center"
)

with header_logo:

    if LOGO_PATH.exists():

        st.image(
            str(LOGO_PATH),
            width=170
        )

    else:

        st.markdown("## 🛡️")


with header_text:

    st.title("Dorothy AI")

    st.subheader(
        "The Belize Cyber First Aid Agent"
    )

    st.caption(
        "Cybersecurity guidance when Belizean businesses need it most."
    )

    st.write(
        "Inspired by Nurse Dorothy Mae Bradley."
    )


st.divider()


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    if LOGO_PATH.exists():

        st.image(
            str(LOGO_PATH),
            use_container_width=True
        )

    st.title("Dorothy AI")

    st.caption(
        "Your AI-powered cybersecurity first aid assistant."
    )

    st.divider()

    st.subheader("Investigation")

    if st.session_state.dorothy_ai_incident_started:

        st.success(
            "Investigation in progress"
        )

    else:

        st.info(
            "Ready to begin an investigation"
        )

    st.write(
        "Messages sent:",
        st.session_state.dorothy_ai_message_count
    )

    st.divider()

    if st.button(
        "🔄 Start New Investigation",
        use_container_width=True
    ):

        reset_conversation()

        st.rerun()

    st.divider()

    st.subheader("What Dorothy Can Help With")

    st.markdown(
        """
- Suspicious emails
- Compromised accounts
- Ransomware
- Data breaches
- Lost or stolen devices
- Malware
- Website problems
- Business email compromise
- Cybersecurity incident response
"""
    )

    st.divider()

    st.subheader("Frameworks")

    st.markdown(
        """
- NIST Cybersecurity Framework 2.0
- Belize Data Protection Act awareness
- Cybersecurity incident response practices
"""
    )

    st.divider()

    st.warning(
        "Never share passwords, API keys, "
        "banking credentials, or confidential "
        "customer records in this chat."
    )

    st.caption(
        "Dorothy AI provides preliminary guidance. "
        "Serious incidents should be reviewed by "
        "qualified cybersecurity professionals."
    )


# =====================================================
# INFORMATION BANNER
# =====================================================

st.info(
    """
    **Welcome to Dorothy AI**

    Describe your cybersecurity problem in everyday language.

    Dorothy will ask follow-up questions and provide
    practical guidance based on the information you share.
    """
)


# =====================================================
# EXAMPLE INCIDENT SCENARIOS
# =====================================================

if not st.session_state.dorothy_ai_incident_started:

    st.subheader("Not sure where to start?")

    st.write(
        "Choose an example below or describe your own problem."
    )

    example_col1, example_col2 = st.columns(2)

    with example_col1:

        if st.button(
            "🔒 Our computers are locked",
            use_container_width=True
        ):

            st.session_state.dorothy_ai_pending_prompt = (
                "Our computers are locked and "
                "we cannot open our files. "
                "There is a message asking us for money."
            )

        if st.button(
            "✉️ Suspicious email",
            use_container_width=True
        ):

            st.session_state.dorothy_ai_pending_prompt = (
                "An employee received a suspicious email "
                "and clicked a link. "
                "We are worried something may have happened."
            )

        if st.button(
            "💻 Missing business device",
            use_container_width=True
        ):

            st.session_state.dorothy_ai_pending_prompt = (
                "An employee has lost a company laptop. "
                "We are not sure whether business "
                "information is at risk."
            )

    with example_col2:

        if st.button(
            "🔐 Someone accessed our account",
            use_container_width=True
        ):

            st.session_state.dorothy_ai_pending_prompt = (
                "We think someone accessed one of "
                "our business email accounts "
                "without permission."
            )

        if st.button(
            "📂 Customer information exposed",
            use_container_width=True
        ):

            st.session_state.dorothy_ai_pending_prompt = (
                "We discovered that customer "
                "information may have been "
                "seen by someone who should "
                "not have access."
            )

        if st.button(
            "🌐 Our website is not working",
            use_container_width=True
        ):

            st.session_state.dorothy_ai_pending_prompt = (
                "Our business website has stopped working "
                "and customers cannot access it. "
                "We do not know why."
            )

    st.divider()


# =====================================================
# CHAT HISTORY
# =====================================================

st.subheader("Chat with Dorothy")

for message in st.session_state.dorothy_ai_messages:

    role = message["role"]

    content = message["content"]

    if role == "assistant":

        with st.chat_message(
            "assistant",
            avatar="🛡️"
        ):

            st.markdown(content)

    else:

        with st.chat_message("user"):

            st.write(content)


# =====================================================
# CHAT INPUT
# =====================================================

user_prompt = st.chat_input(
    "Tell Dorothy what happened or answer her question...",
    max_chars=3000
)


# =====================================================
# EXAMPLE PROMPT HANDLING
# =====================================================

if st.session_state.dorothy_ai_pending_prompt:

    user_prompt = (
        st.session_state.dorothy_ai_pending_prompt
    )

    st.session_state.dorothy_ai_pending_prompt = None


# =====================================================
# PROCESS USER MESSAGE
# =====================================================

if user_prompt:

    user_prompt = user_prompt.strip()

    if user_prompt:

        # Mark investigation as started.

        st.session_state.dorothy_ai_incident_started = True

        # Save user message.

        st.session_state.dorothy_ai_messages.append(
            {
                "role": "user",
                "content": user_prompt
            }
        )

        st.session_state.dorothy_ai_message_count += 1

        # Show the message immediately.

        with st.chat_message("user"):

            st.write(user_prompt)

        # Generate Dorothy's response.

        with st.chat_message(
            "assistant",
            avatar="🛡️"
        ):

            with st.spinner(
                "Dorothy is reviewing your response..."
            ):

                # Exclude the static welcome message
                # from the API conversation history.

                conversation_history = (
                    st.session_state.dorothy_ai_messages[1:]
                )

                response = chat_with_dorothy(
                    conversation_history
                )

            # Display response.

            st.markdown(response)

        # Save response.

        st.session_state.dorothy_ai_messages.append(
            {
                "role": "assistant",
                "content": response
            }
        )

        st.rerun()


# =====================================================
# ABOUT DOROTHY
# =====================================================

with st.expander("💙 About Dorothy"):

    st.markdown(
        """
### Dorothy: The Belize Cyber First Aid Agent

Dorothy is a cybersecurity assistance project designed
to help small and medium-sized businesses in Belize
respond more confidently to cybersecurity incidents.

The project is named in honor of
**Nurse Dorothy Mae Bradley**.

Dorothy combines practical cybersecurity guidance
with a friendly, accessible approach.

### Dorothy Community

A free, questionnaire-based incident assessment tool.

### Dorothy AI

A conversational cybersecurity assistant powered
by Grok.

Both versions aim to make cybersecurity support
more accessible to Belizean businesses.
"""
    )


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.caption(
    """
    Dorothy AI v1.0
    | The Belize Cyber First Aid Agent
    | Developed by Daphne Stewart 
    """
)

st.caption(
    """
    Dorothy provides educational incident response
    guidance and preliminary assessments.

    The chatbot does not independently verify incidents
    or replace professional cybersecurity,
    legal, or compliance advice.
    """
)
