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
