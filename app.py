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
