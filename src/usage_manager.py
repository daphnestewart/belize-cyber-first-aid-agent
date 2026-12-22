"""
Dorothy AI
Usage Management Engine

Author: Daphne Stewart
Version: 1.0

Features:
- Persistent monthly usage
- Per-user request quotas
- Global request quotas
- API cost recording
- Usage dashboard data
"""

import hashlib
import hmac

from datetime import datetime, timezone

import streamlit as st
from supabase import create_client


# =====================================================
# CONFIGURATION
# =====================================================

def get_config(name, default=None):

    try:
        value = st.secrets.get(name, default)

        if value is not None:
            return value

    except (FileNotFoundError, KeyError):
        pass

    return default


def current_month():

    now = datetime.now(timezone.utc)

    return now.strftime("%Y-%m-01")


def get_user_id():

    if not st.user.is_logged_in:
        raise PermissionError(
            "Authentication required."
        )

    subject = st.user.get("sub")

    if not subject:
        raise PermissionError(
            "Authenticated user identifier unavailable."
        )

    salt = get_config("USER_HASH_SALT")

    if not salt:
        raise RuntimeError(
            "USER_HASH_SALT is not configured."
        )

    return hmac.new(
        str(salt).encode("utf-8"),
        str(subject).encode("utf-8"),
        hashlib.sha256
    ).hexdigest()


# =====================================================
# DATABASE CONNECTION
# =====================================================

@st.cache_resource
def get_database():

    url = get_config("SUPABASE_URL")

    key = get_config("SUPABASE_SECRET_KEY")

    if not url or not key:

        raise RuntimeError(
            "Supabase configuration is incomplete."
        )

    return create_client(
        url,
        key
    )


# =====================================================
# USER USAGE
# =====================================================

def get_usage(user_id):

    database = get_database()

    response = (
        database
        .table("dorothy_usage")
        .select("*")
        .eq("user_id", user_id)
        .eq("month_key", current_month())
        .execute()
    )

    if response.data:

        return response.data[0]

    return {
        "user_id": user_id,
        "messages_used": 0,
        "cost_ticks": 0
    }


# =====================================================
# QUOTA ENFORCEMENT
# =====================================================

def reserve_message(user_id):

    database = get_database()

    user_limit = int(
        get_config(
            "DOROTHY_USER_MONTHLY_LIMIT",
            20
        )
    )

    global_limit = int(
        get_config(
            "DOROTHY_GLOBAL_MONTHLY_LIMIT",
            1000
        )
    )

    response = database.rpc(
        "dorothy_reserve",
        {
            "p_user_id": user_id,
            "p_month": current_month(),
            "p_user_limit": user_limit,
            "p_global_limit": global_limit
        }
    ).execute()

    return response.data is True


# =====================================================
# API COST TRACKING
# =====================================================

def record_cost(user_id, cost_ticks):

    database = get_database()

    database.rpc(
        "dorothy_record_cost",
        {
            "p_user_id": user_id,
            "p_month": current_month(),
            "p_ticks": max(
                0,
                int(cost_ticks)
            )
        }
    ).execute()


def ticks_to_usd(ticks):

    return float(ticks or 0) / 10_000_000_000


# =====================================================
# ADMIN DATA
# =====================================================

def get_all_usage():

    database = get_database()

    response = (
        database
        .table("dorothy_usage")
        .select("*")
        .eq("month_key", current_month())
        .order(
            "messages_used",
            desc=True
        )
        .execute()
    )

    return response.data or []


def is_admin():

    if not st.user.is_logged_in:
        return False

    admin_email = str(
        get_config(
            "DOROTHY_ADMIN_EMAIL",
            ""
        )
    ).strip().lower()

    user_email = str(
        st.user.get(
            "email",
            ""
        )
    ).strip().lower()

    return bool(
        admin_email
        and user_email == admin_email
    )
