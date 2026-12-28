import os
import csv
import io
import re
from decimal import Decimal, ROUND_HALF_UP
import streamlit as st
from google import genai
from supabase import create_client

# =====================================================
# FAFI DIGITALS | AFRIMARKETING AI
# =====================================================

st.set_page_config(
    page_title="AfriMarketing AI | FAFI DIGITALS",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# SUPABASE CONNECTION
# =====================================================

try:
    SUPABASE_URL = st.secrets["SUPABASE_URL"]
    SUPABASE_KEY = st.secrets["SUPABASE_KEY"]
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

except Exception as error:
    st.error("Authentication service is not configured.")
    st.caption(f"Configuration error: {error}")
    st.stop()

# =====================================================
# SESSION STATE
# =====================================================

defaults = {
    "authenticated": False,
    "user_email": "",
    "campaign_result": "",
    "theme": "Night"
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# =====================================================
# PRIVACY / EXPORT HELPERS
# =====================================================

def optional_secret(name):
    """Read an optional URL from Streamlit secrets without failing."""
    try:
        return str(st.secrets.get(name, "")).strip()
    except Exception:
        return ""


def clean_report_for_export(text):
    """Remove unresolved square-bracket placeholders before display/export."""
    text = re.sub(r"\[[^\]\n]{1,100}\]", "", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def find_vague_entries(product_text):
    """Flag an overly short or generic product description."""
    value = (product_text or "").strip().lower()
    generic_phrases = {
        "product", "service", "good product", "best product",
        "good quality", "everything", "all products", "business",
        "we sell products", "we provide services"
    }
    if len(value) < 15 or value in generic_phrases:
        return True
    return False


def find_possible_typos(text):
    """Flag a small set of common input typos; never silently rewrite user text."""
    corrections = {
        "qualtiy": "quality",
        "accessable": "accessible",
        "recieve": "receive",
        "seperate": "separate",
        "definately": "definitely",
        "adress": "address",
        "busness": "business",
        "custmer": "customer",
        "managment": "management",
        "advertisment": "advertisement",
    }
    found = []
    lowered = (text or "").lower()
    for wrong, right in corrections.items():
        if re.search(rf"\b{re.escape(wrong)}\b", lowered):
            found.append(f"{wrong} → {right}")
    return found

# =====================================================
# LOGIN AND REGISTRATION PAGE
# =====================================================

if not st.session_state.authenticated:

    st.html("""
    <style>
    .login-hero {
        text-align: center;
        padding: 30px 10px 15px;
    }
    .login-brand {
        color: #D4AF37;
        font-size: 18px;
        font-weight: 900;
        letter-spacing: 5px;
    }
    .login-title {
        color: #D4AF37;
        font-size: 36px;
        font-weight: 900;
        margin-top: 15px;
    }
    .login-subtitle {
        color: #B9B3A6;
        font-size: 15px;
    }
    </style>

    <div class="login-hero">
        <div class="login-brand">FAFI DIGITALS</div>
        <div class="login-title">AfriMarketing AI</div>
        <p class="login-subtitle">
            African Marketing Intelligence, Powered by Innovation.
        </p>
        <p>Discover smarter strategies. Create powerful campaigns.</p>
    </div>
    """)

    st.markdown("---")

    left, center, right = st.columns([1, 1.5, 1])

    with center:

        st.subheader("Welcome to AfriMarketing AI")

        login_tab, signup_tab = st.tabs(
            ["Login", "Create Account"]
        )

        # LOGIN

        with login_tab:

            st.write("Access your marketing dashboard.")

            login_email = st.text_input(
                "Email Address",
                placeholder="Enter your email",
                key="login_email"
            )

            login_password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password",
                key="login_password"
            )

            if st.button(
                "Login",
                type="primary",
                use_container_width=True
            ):

                clean_email = login_email.strip().lower()

                if not clean_email:

                    st.warning(
                        "Please enter your email and password."
                    )

                elif not login_password:

                    st.warning(
                        "Please enter your email and password."
                    )

                else:

                    try:

                        response = supabase.auth.sign_in_with_password({
                            "email": clean_email,
                            "password": login_password
                        })

                        if response.session:

                            st.session_state.authenticated = True
                            st.session_state.user_email = clean_email

                            st.success("Login successful!")
                            st.rerun()

                        else:

                            st.error(
                                "Login failed: Supabase did not return "
                                "an active session."
                            )

                    except Exception as error:

                        st.error("Login failed. Here is the actual error:")
                        st.code(str(error))

                        st.info(
                            "Check your registered email, password, "
                            "email verification and Supabase configuration."
                        )

        # CREATE ACCOUNT

        with signup_tab:

            st.write("Create your AfriMarketing AI account.")

            signup_email = st.text_input(
                "Email Address",
                placeholder="Enter your email",
                key="signup_email"
            )

            signup_password = st.text_input(
                "Create Password",
                type="password",
                placeholder="At least 8 characters",
                key="signup_password"
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password",
                placeholder="Enter your password again",
                key="confirm_password"
            )

            if st.button(
                "Create My Account",
                type="primary",
                use_container_width=True
            ):

                clean_signup_email = signup_email.strip().lower()

                if not clean_signup_email or not signup_password:

                    st.warning("Please complete all fields.")

                elif len(signup_password) < 8:

                    st.warning(
                        "Your password must contain at least 8 characters."
                    )

                elif signup_password != confirm_password:

                    st.warning("Your passwords do not match.")

                else:

                    try:

                        response = supabase.auth.sign_up({
                            "email": clean_signup_email,
                            "password": signup_password
                        })

                        if response.session:

                            st.session_state.authenticated = True
                            st.session_state.user_email = clean_signup_email

                            st.success("Your account has been created!")
                            st.rerun()

                        else:

                            st.success(
                                "Registration submitted! "
                                "Please check your email for a verification link. "
                                "After verification, return here and log in."
                            )

                    except Exception as error:

                        st.error("Registration failed.")
                        st.code(str(error))

    st.markdown("---")

    st.html("""
    <div style="text-align:center; padding:20px;">
        <p style="
            color:#D4AF37;
            letter-spacing:3px;
            font-size:12px;
        ">
            A PRODUCT BY FAFI DIGITALS
        </p>
        <p style="font-size:12px;">
            Founded by Fasika Demisse
        </p>
    </div>
    """)

    st.stop()
