import os
import csv
import io
import re
from decimal import Decimal, ROUND_HALF_UP
import streamlit as st
from google import genai
from supabase import create_client
import fal_client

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

                if not clean_email or not login_password:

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

# =====================================================
# AUTHENTICATED USER DASHBOARD
# =====================================================

languages = {
    "English": "Write the entire campaign in professional English.",
    "አማርኛ (Amharic)": "Write the entire campaign in natural, fluent Amharic.",
    "Afaan Oromoo": "Write the entire campaign in natural, fluent Afaan Oromoo.",
    "Français": "Écrivez toute la campagne en français naturel et professionnel."
}

# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    st.html("""
    <div style="text-align:center; padding:15px 0;">
        <h2 style="color:#D4AF37; letter-spacing:3px;">
            FAFI DIGITALS
        </h2>
        <p style="font-size:12px; letter-spacing:2px;">
            INNOVATION • CREATIVITY • GROWTH
        </p>
        <hr style="border-color:#D4AF37;">
        <h3 style="color:#D4AF37;">AfriMarketing AI</h3>
        <p style="font-size:12px;">
            African Marketing Intelligence
        </p>
    </div>
    """)

    st.markdown("---")

    st.write("Logged in as:")
    st.caption(st.session_state.user_email)

    if st.button("🚪 Logout", use_container_width=True):

        try:
            supabase.auth.sign_out()
        except Exception:
            pass

        st.session_state.authenticated = False
        st.session_state.user_email = ""
        st.session_state.campaign_result = ""
        st.session_state.generated_video_url = ""
        st.session_state.generated_video_prompt = ""

        st.rerun()

    st.markdown("---")

    st.subheader("⚙️ Preferences")

    theme = st.radio(
        "Appearance",
        ["Night", "Day"],
        horizontal=True,
        index=0 if st.session_state.theme == "Night" else 1
    )

    st.session_state.theme = theme

    language = st.selectbox(
        "🌍 Campaign Language",
        list(languages.keys())
    )

    st.markdown("---")

    st.subheader("🏢 Business Information")

    business_name = st.text_input(
        "Business Name",
        placeholder="Enter business name"
    )

    phone = st.text_input(
        "Business Phone",
        placeholder="Enter phone number"
    )

    location = st.text_input(
        "Business Location / City",
        placeholder="e.g. Addis Ababa"
    )

    product_category = st.text_input(
        "Product Category (required if city is blank)",
        placeholder="e.g. skincare, catering, software"
    )

    st.markdown("---")

    st.subheader("📚 Knowledge Base")

    knowledge_file = st.file_uploader(
        "Upload business information (TXT / MD)",
        type=["txt", "md"],
        max_upload_size=200
    )

    st.caption(
        "Privacy notice: this app's code does not intentionally save uploaded "
        "files or business notes to a permanent database. When you generate a "
        "strategy, uploaded file text and business details are included in the "
        "request sent to Google Gemini. Authentication is handled by Supabase. "
        "Processing and retention are also subject to the providers' policies. "
        "Do not upload passwords, payment details, personal customer records, "
        "or other confidential/sensitive information."
    )

    privacy_url = optional_secret("PRIVACY_POLICY_URL")
    terms_url = optional_secret("TERMS_URL")
    with st.expander("Privacy Policy & Terms"):
        if privacy_url:
            st.markdown(f"[Read Privacy Policy]({privacy_url})")
        else:
            st.info(
                "A published Privacy Policy URL has not been configured yet. "
                "Add PRIVACY_POLICY_URL to Streamlit secrets when your policy page is live."
            )
        if terms_url:
            st.markdown(f"[Read Terms of Use]({terms_url})")
        else:
            st.info(
                "A published Terms URL has not been configured yet. "
                "Add TERMS_URL to Streamlit secrets when your terms page is live."
            )

    extra_knowledge = st.text_area(
        "Additional Business Information",
        placeholder="Describe your business, products, customers and services..."
    )

# =====================================================
# THEME COLORS
# =====================================================

if theme == "Night":

    background = "#101014"
    surface = "#19191F"
    text_color = "#F5F1E8"
    muted_color = "#B9B3A6"

else:

    background = "#FAF8F2"
    surface = "#FFFFFF"
    text_color = "#24211A"
    muted_color = "#706B60"

# =====================================================
# CUSTOM CSS
# =====================================================

st.html(f"""
<style>

/* Hide unnecessary Streamlit hosting chrome while preserving the app layout. */
#MainMenu, footer, .stAppDeployButton, [data-testid="stToolbar"] {{
    visibility: hidden !important;
    display: none !important;
}}
header[data-testid="stHeader"] {{
    background: transparent !important;
}}

.stApp {{
    background-color: {background};
    color: {text_color};
}}

[data-testid="stSidebar"] {{
    background-color: {surface};
    border-right: 1px solid #D4AF37;
}}

h1, h2, h3 {{
    color: #D4AF37 !important;
}}

p, label {{
    color: {text_color};
}}

.hero {{
    background: linear-gradient(
        120deg,
        #111111,
        #30240B,
        #171717
    );
    border: 1px solid #D4AF37;
    border-radius: 20px;
    padding: 38px;
    margin-bottom: 25px;
    box-shadow: 0 0 25px rgba(212,175,55,0.18);
}}

.brand {{
    color: #D4AF37;
    letter-spacing: 6px;
    font-size: 15px;
    font-weight: 900;
}}

.hero h1 {{
    background: linear-gradient(
        90deg,
        #A67C00,
        #FFF1A8,
        #D4AF37,
        #FFF1A8
    );
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-size: 43px;
    font-weight: 900;
}}

.hero p {{
    color: #E5DCC5;
}}

.founder {{
    margin-top: 20px;
    padding-top: 15px;
    border-top: 1px solid #D4AF37;
    color: #D4AF37;
    font-size: 12px;
    letter-spacing: 2px;
}}

.metric-card {{
    background-color: {surface};
    border: 1px solid #B99732;
    border-radius: 15px;
    padding: 20px;
    text-align: center;
    min-height: 115px;
}}

.stButton > button[kind="primary"] {{
    background: linear-gradient(
        110deg,
        #8A6500,
        #D4AF37,
        #FFF1A8,
        #FFD700,
        #A67C00
    ) !important;
    background-size: 250% 100% !important;
    color: #151515 !important;
    font-weight: 900 !important;
    border: 1px solid #FFE58A !important;
    border-radius: 10px !important;
    transition: all 0.3s ease !important;
}}

.stButton > button[kind="primary"]:hover {{
    background-position: 100% 0 !important;
    transform: translateY(-2px);
    box-shadow: 0 0 22px rgba(212,175,55,0.5);
}}

.stDownloadButton > button {{
    background: #D4AF37 !important;
    color: #111111 !important;
    font-weight: bold !important;
    border-radius: 9px !important;
}}

div[data-testid="stTextInput"] input,
div[data-testid="stTextArea"] textarea,
div[data-testid="stNumberInput"] input {{
    border-radius: 8px;
    color: {text_color} !important;
    background-color: {surface} !important;
    border-color: #A98526 !important;
}}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] small,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {{
    color: {text_color} !important;
}}

[data-testid="stSidebar"] button,
[data-testid="stSidebar"] button p {{
    color: {text_color} !important;
}}

[data-testid="stTabs"] button,
[data-testid="stRadio"] label,
[data-testid="stCheckbox"] label {{
    color: {text_color} !important;
}}

[data-testid="stAlert"] {{
    border-radius: 10px;
}}

hr {{
    border-color: #A98526;
}}

</style>
""")

# =====================================================
# MAIN HERO SECTION
# =====================================================

st.html("""
<div class="hero">

    <div class="brand">
        FAFI DIGITALS
    </div>

    <h1>AfriMarketing AI</h1>

    <p style="font-size:18px;">
        African Marketing Intelligence,
        Powered by Innovation.
    </p>

    <p>
        Discover smarter strategies.
        Create powerful campaigns.
        Grow your business.
    </p>

    <div class="founder">
        A PRODUCT BY FAFI DIGITALS
        <br><br>
        FOUNDED BY FASIKA DEMISSE
    </div>

</div>
""")

# =====================================================
# DASHBOARD OVERVIEW
# =====================================================

col1, col2, col3 = st.columns(3)

with col1:
    st.html("""
    <div class="metric-card">
        <h3>🎯 Strategy</h3>
        <p>Build smarter campaigns</p>
    </div>
    """)

with col2:
    st.html("""
    <div class="metric-card">
        <h3>🌍 Local Insights</h3>
        <p>Understand African markets</p>
    </div>
    """)

with col3:
    st.html("""
    <div class="metric-card">
        <h3>🚀 Growth</h3>
        <p>Turn ideas into action</p>
    </div>
    """)

st.markdown("---")

# =====================================================
# AI VIDEO AD GENERATOR
# FAFI DIGITALS | AFRIMARKETING AI
# =====================================================

st.header("🎬 AI Video Ad Generator")
st.write(
    "Turn a marketing idea into a short promotional video. "
    "Describe the scene, choose a format, and generate your video with fal.ai."
)

with st.container(border=True):

    video_prompt = st.text_area(
        "Describe your video advertisement",
        placeholder=(
            "Example: A premium Ethiopian coffee brand, freshly brewed coffee "
            "being poured into a traditional cup, warm golden lighting, "
            "cinematic camera movement, elegant product presentation..."
        ),
        height=120,
        key="afri_video_prompt"
    )

    video_col1, video_col2, video_col3 = st.columns(3)

    with video_col1:
        video_ratio_label = st.selectbox(
            "Video format",
            ["9:16 Reels / TikTok", "16:9 YouTube", "1:1 Square"],
            key="afri_video_ratio"
        )

    with video_col2:
        video_duration = st.selectbox(
            "Duration",
            [5, 10],
            format_func=lambda seconds: f"{seconds} seconds",
            key="afri_video_duration"
        )

    with video_col3:
        video_model_label = st.selectbox(
            "AI video model",
            ["H3 Max (recommended)", "MiniMax H3"],
            key="afri_video_model"
        )

    video_ratio_map = {
        "9:16 Reels / TikTok": "9:16",
        "16:9 YouTube": "16:9",
        "1:1 Square": "1:1"
    }
    video_model_map = {
        "H3 Max (recommended)": "minimax/h3-max/text-to-video",
        "MiniMax H3": "minimax/h3/text-to-video"
    }

    st.caption(
        "Video generation is a paid fal.ai service. Charges depend on the "
        "selected model and video duration. Check your fal.ai account pricing "
        "before generating."
    )

    if st.button(
        "✨ GENERATE AI VIDEO",
        type="primary",
        use_container_width=True,
        key="afri_generate_video_button"
    ):

        fal_key = get_fal_key()

        if not fal_key:
            st.error(
                "FAL_KEY is missing. Add your fal.ai API key to "
                "Streamlit Secrets and restart the app."
            )

        elif not video_prompt.strip():
            st.warning("Please describe the video you want to create.")

        else:
            os.environ["FAL_KEY"] = fal_key

            with st.spinner(
                "🎬 Creating your video. This may take a few minutes..."
            ):
                try:
                    video_result = fal_client.subscribe(
                        video_model_map[video_model_label],
                        arguments={
                            "prompt": video_prompt.strip(),
                            "duration": video_duration,
                            "aspect_ratio": video_ratio_map[video_ratio_label]
                        }
                    )

                    generated_url = (
                        (video_result.get("video") or {}).get("url", "")
                        if isinstance(video_result, dict)
                        else ""
                    )

                    if generated_url:
                        st.session_state.generated_video_url = generated_url
                        st.session_state.generated_video_prompt = video_prompt.strip()
                        st.success("🎉 Your marketing video is ready!")
                    else:
                        st.error(
                            "The video service did not return a video link. "
                            "Please try again."
                        )
                        st.json(video_result)

                except Exception as error:
                    st.error("Video generation failed. Please check your fal.ai account and try again.")
                    st.code(str(error))

    if st.session_state.generated_video_url:

        st.markdown("---")
        st.subheader("🎥 Your Generated Video")
        st.video(st.session_state.generated_video_url)

        st.link_button(
            "⬇️ Open / Download Video",
            st.session_state.generated_video_url,
            use_container_width=True
        )

        if st.session_state.generated_video_prompt:
            with st.expander("View the prompt used"):
                st.write(st.session_state.generated_video_prompt)

        if st.button(
            "🗑️ Clear Generated Video",
            key="afri_clear_generated_video"
        ):
            st.session_state.generated_video_url = ""
            st.session_state.generated_video_prompt = ""
            st.rerun()

st.markdown("---")

# =====================================================
# CAMPAIGN GENERATOR
# =====================================================

st.header("📊 Complete Marketing Strategy Generator")

st.write(
    "Tell us about your business and let AfriMarketing AI "
    "build a complete, data-informed marketing strategy with measurable KPIs."
)

product = st.text_area(
    "What product or service are you promoting?",
    placeholder="Describe your product or service..."
)

audience_options = [
    "Young Entrepreneurs",
    "Small Business Owners",
    "Medium and Large Companies",
    "Students and University Graduates",
    "Young Professionals",
    "Women Entrepreneurs",
    "Online Shoppers",
    "Parents and Families",
    "Job Seekers",
    "Real Estate Customers",
    "Technology Users",
    "Corporate Organizations",
    "Government Institutions",
    "Tourists and Travelers",
    "Other / Custom Audience"
]

audience = st.selectbox(
    "🎯 Target Audience",
    audience_options
)

if audience == "Other / Custom Audience":

    custom_audience = st.text_input(
        "Specify your target audience"
    )

    if custom_audience.strip():
        audience = custom_audience

objectives = st.multiselect(
    "📈 Marketing Objectives",
    [
        "Brand Awareness",
        "Increase Sales",
        "Generate Leads",
        "Grow Social Media",
        "Launch New Product",
        "Customer Retention",
        "Promote an Event",
        "Build Brand Trust"
    ]
)

platforms = st.multiselect(
    "📱 Marketing Platforms",
    [
        "TikTok",
        "Telegram",
        "Instagram",
        "Facebook",
        "LinkedIn",
        "YouTube",
        "WhatsApp"
    ],
    default=["TikTok", "Instagram"]
)

tone = st.selectbox(
    "🎨 Campaign Tone",
    [
        "Professional",
        "Creative",
        "Friendly",
        "Luxury",
        "Persuasive",
        "Emotional",
        "Educational",
        "Modern and Trendy"
    ]
)

# =====================================================
# BUSINESS INTELLIGENCE INPUTS
# =====================================================

st.markdown("---")

st.subheader("📊 Business Intelligence & Campaign Planning")

st.caption(
    "Add real business information where available. AfriMarketing AI will "
    "separate supplied data from assumptions and planning estimates."
)

business_type = st.selectbox(
    "Business industry",
    [
        "Retail / E-commerce",
        "Fashion & Beauty",
        "Food & Beverage",
        "Technology / Software",
        "Professional Services",
        "Education",
        "Healthcare & Wellness",
        "Real Estate",
        "Tourism & Hospitality",
        "Manufacturing",
        "NGO / Non-profit",
        "Other"
    ]
)

market_scope = st.selectbox(
    "Primary market",
    [
        "Local (one city)",
        "National (Ethiopia)",
        "Regional (Africa)",
        "International",
        "Not sure yet"
    ]
)

unique_value = st.text_area(
    "What makes this business different?",
    placeholder="Your strongest advantage, quality, price, service, expertise..."
)

customer_problem = st.text_area(
    "What customer problem do you solve?",
    placeholder="Describe the need, challenge, or desire your customers have..."
)

competitor_notes = st.text_area(
    "Known competitors or alternatives (optional)",
    placeholder="Add competitor names, links, prices, or observations. "
                "Leave blank if you have not researched competitors."
)

sales_channel = st.multiselect(
    "Where can customers buy or contact you?",
    [
        "Physical store",
        "Website",
        "Instagram DM",
        "TikTok DM",
        "Telegram",
        "WhatsApp",
        "Phone call",
        "Marketplace",
        "Other"
    ]
)

currency = st.selectbox(
    "Campaign budget currency",
    ["ETB", "USD", "KES", "NGN", "Other"]
)

budget = st.number_input(
    "Total campaign budget",
    min_value=0.0,
    value=0.0,
    step=500.0,
    help="Enter 0 if you want an organic-only campaign or have no budget yet."
)

campaign_days = st.selectbox(
    "Campaign duration",
    [7, 14, 30, 60, 90],
    index=2,
    format_func=lambda x: f"{x} days"
)

# =====================================================
# CURRENT PERFORMANCE DATA
# =====================================================

st.markdown("#### Current performance (optional)")

st.caption(
    "Use recent analytics if you have them. "
    "Leave values at zero if unknown."
)

m1, m2, m3 = st.columns(3)

with m1:

    current_followers = st.number_input(
        "Current followers",
        min_value=0,
        value=0,
        step=100
    )

    monthly_reach = st.number_input(
        "Monthly reach",
        min_value=0,
        value=0,
        step=100
    )

with m2:

    monthly_profile_visits = st.number_input(
        "Monthly profile visits",
        min_value=0,
        value=0,
        step=100
    )

    monthly_leads = st.number_input(
        "Monthly leads / enquiries",
        min_value=0,
        value=0,
        step=10
    )

with m3:

    monthly_sales = st.number_input(
        "Monthly orders / sales",
        min_value=0,
        value=0,
        step=10
    )

    average_order_value = st.number_input(
        f"Actual average order value ({currency})",
        min_value=0.0,
        value=0.0,
        step=100.0,
        help="Use a real historical average if you have one. Leave at 0 if unknown."
    )

    planning_aov = st.number_input(
        f"Planning AOV ({currency}, optional)",
        min_value=0.0,
        value=0.0,
        step=100.0,
        help="Only enter a modeled average order value if you have a defensible estimate."
    )

st.markdown("#### Campaign attribution (optional)")
attribution_col1, attribution_col2 = st.columns(2)
with attribution_col1:
    attributed_campaign_spend = st.number_input(
        f"Actual campaign-attributed spend ({currency})",
        min_value=0.0,
        value=0.0,
        step=100.0,
        help="Enter actual spend for the same campaign period, not the planned budget."
    )
with attribution_col2:
    attributed_new_customers = st.number_input(
        "New customers attributed to that spend",
        min_value=0,
        value=0,
        step=1
    )

campaign_cac = None
if attributed_campaign_spend > 0 and attributed_new_customers > 0:
    campaign_cac = (
        Decimal(str(attributed_campaign_spend)) /
        Decimal(str(attributed_new_customers))
    ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

conversion_notes = st.text_area(
    "Other useful information (optional)",
    placeholder="Typical customer, seasonality, delivery limits, available stock, "
                "past campaign results, or business constraints..."
)

# =====================================================
# LOAD KNOWLEDGE BASE
# =====================================================

knowledge = ""

if os.path.exists("knowledge_base.txt"):

    try:

        with open(
            "knowledge_base.txt",
            "r",
            encoding="utf-8"
        ) as file:

            knowledge += file.read()

    except Exception:

        st.warning("Could not read knowledge_base.txt.")

if knowledge_file is not None:

    uploaded_text = knowledge_file.getvalue().decode(
        "utf-8",
        errors="replace"
    )

    knowledge += "\n" + uploaded_text

knowledge += "\n" + extra_knowledge

# =====================================================
# GEMINI API KEY
# =====================================================

def get_api_key():

    try:

        key = st.secrets.get("GEMINI_API_KEY", "")

        if key:
            return key

    except Exception:
        pass

    return os.getenv("GEMINI_API_KEY", "")

# =====================================================
# INPUT QUALITY WARNINGS
# =====================================================

baseline_values = [
    current_followers, monthly_reach, monthly_profile_visits,
    monthly_leads, monthly_sales
]
all_baselines_missing = all(value == 0 for value in baseline_values)

if all_baselines_missing and not competitor_notes.strip():
    st.warning(
        "Your baseline metrics are all zero and no competitor information was "
        "provided. The strategy can still be generated, but KPI targets and "
        "market positioning will rely more heavily on clearly labelled planning assumptions."
    )

# =====================================================
# GENERATE COMPLETE MARKETING STRATEGY
# =====================================================

if st.button(
    "📊 Generate Complete Marketing Strategy",
    type="primary",
    use_container_width=True
):

    if not product.strip():

        st.warning("Please describe your product or service.")

    elif not location.strip() and not product_category.strip():

        st.warning(
            "Please enter a business city/location or a product category "
            "before generating the strategy."
        )

    elif not objectives:

        st.warning("Please select at least one marketing objective.")

    elif not platforms:

        st.warning("Please select at least one marketing platform.")

    else:

        user_text_for_review = " ".join([
            business_name, location, product_category, product,
            unique_value, customer_problem, competitor_notes,
            conversion_notes, extra_knowledge
        ])
        if find_vague_entries(product):
            st.warning(
                "Your product/service description looks too short or generic. "
                "Add what it is, who it helps, and its main benefit before generating."
            )
            st.stop()

        possible_typos = find_possible_typos(user_text_for_review)

        if possible_typos:
            st.warning(
                "Please review possible spelling issues before continuing: "
                + ", ".join(possible_typos)
            )
            st.stop()

        api_key = get_api_key()

        if not api_key:

            st.error(
                "AI configuration is missing. "
                "Please contact the administrator."
            )

        else:

            try:

                client = genai.Client(api_key=api_key)

                prompt = f"""
You are AfriMarketing AI, a senior marketing strategist and marketing
measurement analyst developed by FAFI DIGITALS. Build a complete,
data-informed and implementable marketing strategy for the business below.

IMPORTANT DATA INTEGRITY RULES:

- Treat user-provided business information and metrics as the only confirmed
  business facts.
- Do not invent competitor findings, market statistics, audience research,
  platform benchmarks, prices, or historical performance.
- If data is missing, label it "Not provided" and state a reasonable
  hypothesis separately as an assumption to validate.
- Clearly label every forecast, target, budget split, and projection as a
  planning estimate, not a guaranteed result.
- Do not describe this as live market research or claim that you accessed
  platform analytics.
- Make targets realistic, explain the logic, and show formulas where useful.
- Adapt recommendations to the selected market, local purchasing behavior,
  payment options, connectivity, language, and business capacity.
- If the budget is zero, create an organic-first plan and do not invent ad spend.
- Do not assume a physical store, delivery service, payment provider, payment method,
  website, WhatsApp/Telegram account, or sales channel unless the user explicitly
  selected or described it. If absent, label it as an option to verify, not an existing setup.
- Do not recommend Telebirr, CBE, nano-influencers, or any named provider/creator type
  as an established business capability unless the user confirmed it. Present any
  unconfirmed partnership or channel only as a conditional option.
- Do not invent an average order value. If both actual AOV and planning AOV are zero,
  do not create a numeric revenue target or revenue forecast; explain that the owner
  must supply or validate an AOV first.
- Calculate all KPI arithmetic exactly. For example, 10,000 ETB divided by 6 orders
  equals 1,666.67 ETB per order (rounded to two decimal places), not 1,666.00 ETB.
  Show the formula, use full precision during calculation, and round only the final
  displayed value to two decimal places.
- Calculate CAC only when campaign-attributed acquisition spend AND campaign-attributed
  new customers are both known. The app supplies a deterministic CAC calculation
  when both values are entered; reproduce that exact value and formula. Do not divide
  the total planned budget by historical monthly sales and call it CAC. If attribution
  data is missing, say CAC cannot yet be calculated and specify the data needed.
- Never use unresolved bracket placeholders such as [City] or [Business Name].
  If a field is missing, omit the placeholder and label the information as not provided.
- Avoid vanity metrics as the only measure of success. Connect activity to leads,
  orders, revenue, and customer retention where relevant.

BUSINESS PROFILE

Business name: {business_name or "Not provided"}
Business phone: {phone or "Not provided"}
Business location / city: {location or "Not provided"}
Product category: {product_category or "Not provided"}
Industry: {business_type}
Market scope: {market_scope}

Product / service:
{product}

Unique value proposition:
{unique_value or "Not provided"}

Customer problem solved:
{customer_problem or "Not provided"}

Target audience:
{audience}

Marketing objectives:
{", ".join(objectives)}

Marketing platforms:
{", ".join(platforms)}

Sales/contact channels:
{", ".join(sales_channel) if sales_channel else "Not provided"}

Brand tone:
{tone}

Campaign duration:
{campaign_days} days

Campaign budget:
{budget:,.2f} {currency}

KNOWN COMPETITORS / ALTERNATIVES

{competitor_notes or "Not provided. Do not invent competitor names or findings."}

CURRENT PERFORMANCE DATA (USER-SUPPLIED)

Current followers: {current_followers}
Monthly reach: {monthly_reach}
Monthly profile visits: {monthly_profile_visits}
Monthly leads/enquiries: {monthly_leads}
Monthly orders/sales: {monthly_sales}
Actual historical average order value: {average_order_value:,.2f} {currency}
User-entered planning AOV: {planning_aov:,.2f} {currency}
AOV permitted for numeric revenue modelling: {(planning_aov if planning_aov > 0 else average_order_value):,.2f} {currency} if either value is greater than zero; otherwise NOT PROVIDED.
Actual campaign-attributed spend: {attributed_campaign_spend:,.2f} {currency}
Campaign-attributed new customers: {attributed_new_customers}
Deterministically calculated CAC: {f"{campaign_cac:,.2f} {currency}" if campaign_cac is not None else "NOT CALCULABLE — missing actual spend or attributed new-customer count"}

Additional context:
{conversion_notes or "Not provided"}

BUSINESS KNOWLEDGE BASE

{knowledge}

OUTPUT LANGUAGE

{languages[language]}

CREATE THE STRATEGY USING THESE SECTIONS:

# 1. Executive Summary

Summarize the business challenge, opportunity, campaign idea, audience,
selected channels, duration, and expected business outcome.

Distinguish confirmed information from assumptions.

# 2. Business & Offer Analysis

Explain:
- Product value
- Customer problem
- Positioning
- Differentiators
- Purchase barriers
- Recommended offer

If information is missing, list questions the business should answer.

# 3. Audience Segmentation & Customer Journey

Create 2-3 useful audience segments.

For each, describe:
- Needs
- Motivations
- Objections
- Message angle
- Likely content format

Map awareness, consideration, conversion, and retention stages.

# 4. Market & Competitor Analysis

Use only competitor information supplied by the user.

Compare known competitors if evidence is provided.

Otherwise provide a competitor research worksheet:
what to inspect, where to inspect it, and how findings should influence positioning.
Do not invent sample competitor identities or imply that research has already been done.

Never fabricate competitor names, market share, or market statistics.

# 5. SMART Objectives & KPI Scorecard

Create a KPI table with:
- Objective
- Metric
- Current baseline
- Campaign target
- Measurement method
- Review frequency

Use supplied baselines.

For missing baselines, write "Baseline needed" and explain how to collect them.

Targets must be labeled planning targets, not promises.

Include:
- Reach
- Engagement rate
- Profile visits
- Clicks
- Enquiries/leads
- Lead-to-sale conversion rate
- Orders
- Revenue
- Customer acquisition cost, where data exists
- Repeat purchase rate

Define formulas for key rates.

# 6. Positioning, Messaging & Creative Platform

Create:
- Campaign name
- Central promise
- Key message
- Proof points to collect
- Brand voice guidance
- Three content pillars
- Funnel-specific calls to action

# 7. Channel Strategy

For EACH selected platform, explain:
- Platform role
- Audience fit
- Content formats
- Posting cadence
- Discovery approach
- Community management
- Conversion path
- Platform-specific KPIs

Do not recommend features that may not be available in the user's region
without noting that availability must be checked.

# 8. Content Production System

Provide at least:

5 short-form video concepts.

For each include:
- Hook
- Scene outline
- Main message
- CTA

Also provide:
- 3 carousel/static post concepts
- 3 story or interactive prompts
- 3 customer proof / UGC concepts

Make ideas specific to the actual product and audience.

# 9. Campaign Calendar

Create a practical day-by-day calendar for the first 7 days.

Then create a weekly schedule for the remaining campaign period.

Include:
- Campaign day
- Platform
- Format
- Topic
- Funnel stage
- CTA
- Intended KPI

Avoid unrealistic posting workloads.

# 10. Budget & Resource Allocation

Provide a budget table using {currency}.

If budget is greater than zero:
- Recommend percentage allocation across creative production,
  paid promotion, creator partnerships, and testing/contingency.
- Show calculated amounts.
- Ensure the total equals the entered budget.
- Explain that percentages are recommendations, not market prices.

If budget is zero:
- Provide a no-cost/low-cost alternative.

Include people, tools, and time needed.

# 11. Lead Generation & Sales Conversion

Design the path from content to enquiry to purchase.

Include:
- DM/WhatsApp/Telegram response workflow
- Response templates
- Follow-up timing
- Trust signals
- Payment and delivery considerations
- Ways to reduce checkout friction

Do not invent the business's actual payment or delivery arrangements.
If payment, delivery, store, or contact setup was not supplied, write "Not confirmed"
and give the owner a short verification question instead of assuming it exists.

# 12. Measurement & Optimization

Give a simple weekly reporting table.

Explain how to collect each metric from native platform analytics and sales records.

Include a test-and-learn plan:
- Hypothesis
- One variable to change
- Success metric
- Test period
- Decision rule

Explain what to do if reach is high but sales are low,
or engagement is high but reach is low.

# 13. Risks, Assumptions & Data Gaps

List:
- Main risks
- Assumptions
- Missing information
- Exact next data the owner should collect

Prioritize the most important gaps.

# 14. 30-Day Action Plan

Adapt to campaign duration.

Give prioritized actions for:
- Launch
- Weekly execution
- Review
- Optimization

End with the five most important actions the business owner should take next.

QUALITY STANDARD:

Be specific, commercially practical, clear, and structured.

Use tables where they improve clarity.

Make the plan actionable for a real business.

Avoid generic motivational filler.

Keep estimates transparent.
"""

                with st.spinner(
                    "✨ AfriMarketing AI is creating your strategy..."
                ):

                    response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=prompt
                    )

                result = clean_report_for_export(response.text or "")

                if result:

                    st.session_state.campaign_result = result
                    st.success("Your marketing strategy is ready!")

                else:

                    st.error(
                        "The AI returned an empty response. "
                        "Please try again."
                    )

            except Exception as error:

                st.error(
                    "Strategy generation failed. "
                    "Please check your API configuration and try again."
                )

                st.caption(str(error))

# =====================================================
# STRATEGY RESULTS
# =====================================================

if st.session_state.campaign_result:

    st.markdown("---")

    st.header("📊 Your Complete Marketing Strategy")

    cleaned_campaign_result = clean_report_for_export(
        st.session_state.campaign_result
    )
    st.session_state.campaign_result = cleaned_campaign_result

    st.markdown(cleaned_campaign_result)

    download_col1, download_col2 = st.columns(2)

    with download_col1:

        st.download_button(
            label="⬇️ Download Strategy",
            data=clean_report_for_export(st.session_state.campaign_result),
            file_name="afrimarketing_strategy.md",
            mime="text/markdown",
            use_container_width=True
        )

    with download_col2:

        tracker_buffer = io.StringIO()
        tracker_writer = csv.writer(tracker_buffer)

        tracker_writer.writerow([
            "Date",
            "Platform",
            "Content / Campaign",
            "Reach",
            "Engagements",
            "Profile Visits",
            "Link Clicks",
            "Leads / Enquiries",
            "Orders",
            "Revenue",
            "Ad Spend",
            "Notes"
        ])

        tracker_writer.writerow([
            "", "", "", 0, 0, 0, 0, 0, 0, 0, 0, ""
        ])

        st.download_button(
            label="📈 Download KPI Tracking Template",
            data=tracker_buffer.getvalue(),
            file_name="afrimarketing_kpi_tracker.csv",
            mime="text/csv",
            use_container_width=True
        )

    if st.button("🗑️ Clear Strategy"):

        st.session_state.campaign_result = ""
        st.rerun()

# =====================================================
# FAFI DIGITALS FOOTER
# =====================================================

st.markdown("---")

st.caption(
    "Privacy reminder: strategy generation sends the business details and any "
    "uploaded TXT/MD content you supplied to Google Gemini for processing. "
    "Avoid entering confidential or personal customer information."
)

st.html("""
<div style="
    text-align:center;
    padding:30px 10px;
">

    <h2 style="
        color:#D4AF37;
        letter-spacing:5px;
    ">
        FAFI DIGITALS
    </h2>

    <p>
        Building Digital Solutions.
        Empowering African Businesses.
    </p>

    <p style="
        color:#D4AF37;
        font-size:12px;
        letter-spacing:2px;
    ">
        INNOVATION • CREATIVITY • GROWTH
    </p>

    <p style="font-size:11px;">
        Founded by Fasika Demisse
    </p>

    <p style="font-size:11px;">
        © 2026 FAFI DIGITALS. All Rights Reserved.
    </p>

</div>
""")
