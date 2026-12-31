    "authenticated": False,
    "user_email": "",
    "campaign_result": "",
    "generated_video_url": "",
    "generated_video_prompt": "",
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

def get_fal_key():
    """Read the fal.ai API key from Streamlit secrets or environment."""
    try:
        secret_key = str(st.secrets.get("FAL_KEY", "")).strip()
    except Exception:
        secret_key = ""
    return secret_key or os.getenv("FAL_KEY", "").strip()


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
