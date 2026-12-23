
import os
import streamlit as st
from google import genai

# =====================================================
# FAFI DIGITALS | AFRIMARKETING AI
# Created by Fasika Demisse
# =====================================================

st.set_page_config(
    page_title="AfriMarketing AI | FAFI DIGITALS",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# SESSION STATE
# =====================================================

if "campaign_result" not in st.session_state:
    st.session_state.campaign_result = ""

if "theme" not in st.session_state:
    st.session_state.theme = "Night"

# =====================================================
# LANGUAGE OPTIONS
# =====================================================

LANGUAGES = {
    "English": "Write the complete campaign in professional English.",
    "አማርኛ (Amharic)": "Write the complete campaign in natural Amharic.",
    "Afaan Oromoo": "Write the complete campaign in natural Afaan Oromoo.",
    "Français": "Rédigez toute la campagne en français naturel et professionnel."
}

# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    st.markdown("""
    <div style="text-align:center; padding:15px 0;">
        <h2 style="color:#D4AF37; letter-spacing:3px;">
            FAFI DIGITALS
        </h2>
        <p style="font-size:12px;">
            Founded by Fasika Demisse
        </p>
        <hr>
        <h3 style="color:#D4AF37;">AfriMarketing AI</h3>
        <p style="font-size:12px;">
            African Marketing Intelligence
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("⚙️ Preferences")

    theme = st.radio(
        "Appearance",
        ["Night", "Day"],
        horizontal=True,
        key="theme"
    )

    language = st.selectbox(
        "🌍 Campaign Language",
        list(LANGUAGES.keys())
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
        "Business Location",
        placeholder="e.g. Addis Ababa"
    )

    st.markdown("---")
    st.subheader("📚 Knowledge Base")

    knowledge_file = st.file_uploader(
        "Upload business information",
        type=["txt", "md"]
    )

    extra_knowledge = st.text_area(
        "Additional Business Information",
        placeholder="Describe your business, products and customers..."
    )

# =====================================================
# THEME
# =====================================================

if theme == "Night":
    background = "#101014"
    surface = "#19191F"
    text_color = "#F5F1E8"
    input_background = "#24242B"
else:
    background = "#FAF8F2"
    surface = "#FFFFFF"
    text_color = "#24211A"
    input_background = "#FFFFFF"

# =====================================================
# CUSTOM CSS
# =====================================================

st.markdown(f"""
<style>

.stApp {{
    background-color: {background};
    color: {text_color};
}}

[data-testid="stSidebar"] {{
    background-color: {surface};
    border-right: 1px solid #D4AF37;
}}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label {{
    color: {text_color};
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
div[data-testid="stTextArea"] textarea {{
    background-color: {input_background};
    color: {text_color};
    border-radius: 8px;
}}

hr {{
    border-color: #A98526;
}}

</style>
""", unsafe_allow_html=True)

# =====================================================
# MAIN HERO
# =====================================================

st.markdown("""
<div class="hero">

    <div class="brand">FAFI DIGITALS</div>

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

    <div style="
        margin-top:25px;
        padding-top:15px;
        border-top:1px solid #D4AF37;
        color:#D4AF37;
        font-size:12px;
        letter-spacing:3px;
    ">
        A PRODUCT BY FAFI DIGITALS
    </div>

    <p style="
        margin-top:15px;
        font-size:12px;
        color:#D4AF37;
        letter-spacing:2px;
    ">
        FOUNDED BY FASIKA DEMISSE
    </p>

</div>
""", unsafe_allow_html=True)

# =====================================================
# DASHBOARD
# =====================================================

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div class="metric-card">
        <h3>🎯 Strategy</h3>
        <p>Build smarter campaigns</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="metric-card">
        <h3>🌍 Local Insights</h3>
        <p>Understand African markets</p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="metric-card">
        <h3>🚀 Growth</h3>
        <p>Turn ideas into action</p>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# =====================================================
# CAMPAIGN GENERATOR
# =====================================================

st.header("✨ Create Your Marketing Campaign")

st.write(
    "Tell us about your business and let AfriMarketing AI "
    "develop a creative marketing strategy."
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
# KNOWLEDGE BASE
# =====================================================

knowledge = ""

if os.path.exists("knowledge_base.txt"):
    try:
        with open("knowledge_base.txt", "r", encoding="utf-8") as file:
            knowledge += file.read()
    except OSError:
        st.warning("Could not read knowledge_base.txt.")

if knowledge_file is not None:
    knowledge += "\n" + knowledge_file.getvalue().decode(
        "utf-8",
        errors="replace"
    )

knowledge += "\n" + extra_knowledge

# =====================================================
# API KEY FROM STREAMLIT SECRETS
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
# GENERATE CAMPAIGN
# =====================================================

if st.button(
    "✨ Generate My Campaign",
    type="primary",
    use_container_width=True
):

    if not product.strip():
        st.warning("Please describe your product or service.")

    elif not objectives:
        st.warning("Please select at least one marketing objective.")

    elif not platforms:
        st.warning("Please select at least one marketing platform.")

    else:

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
You are AfriMarketing AI, a professional marketing strategist
developed by FAFI DIGITALS, founded by Fasika Demisse.

You specialize in Ethiopian and African markets,
brand development, marketing psychology, and digital campaigns.

BUSINESS NAME:
{business_name}

BUSINESS PHONE:
{phone}

BUSINESS LOCATION:
{location}

PRODUCT OR SERVICE:
{product}

TARGET AUDIENCE:
{audience}

MARKETING OBJECTIVES:
{", ".join(objectives)}

MARKETING PLATFORMS:
{", ".join(platforms)}

CAMPAIGN TONE:
{tone}

BUSINESS KNOWLEDGE:
{knowledge}

LANGUAGE INSTRUCTION:
{LANGUAGES[language]}

Create a detailed, professional and practical marketing campaign.

Include:

1. Business and product analysis.
2. Target audience analysis.
3. Marketing strategy.
4. Campaign concept and creative direction.
5. Platform-specific strategies.
6. Social media captions.
7. TikTok video script.
8. Seven-day content calendar.
9. Customer engagement ideas.
10. Practical recommendations for the Ethiopian and African market.

Be creative, realistic, and specific.
Do not invent statistics or unsupported market research.
Make recommendations actionable for a real business.
Use clear headings and professional formatting.
"""

                with st.spinner(
                    "✨ AfriMarketing AI is creating your campaign..."
                ):

                    response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=prompt
                    )

                result = response.text

                if result:
                    st.session_state.campaign_result = result
                else:
                    st.error("The AI returned an empty response.")

            except Exception as error:
                st.error(
                    "Campaign generation failed. "
                    "Please check your API configuration."
                )
                st.caption(str(error))

# =====================================================
# CAMPAIGN RESULTS
# =====================================================

if st.session_state.campaign_result:

    st.markdown("---")
    st.header("✨ Your Marketing Campaign")

    st.markdown(st.session_state.campaign_result)

    st.download_button(
        label="⬇️ Download Campaign",
        data=st.session_state.campaign_result,
        file_name="afrimarketing_campaign.txt",
        mime="text/plain",
        use_container_width=True
    )

    if st.button("🗑️ Clear Campaign"):
        st.session_state.campaign_result = ""
        st.rerun()

# =====================================================
# FOOTER
# =====================================================

st.markdown("---")

st.markdown("""
<div style="text-align:center; padding:30px 10px;">

    <h2 style="
        color:#D4AF37;
        letter-spacing:5px;
    ">
        FAFI DIGITALS
    </h2>

    <p>Founded by Fasika Demisse</p>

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
        © 2026 FAFI DIGITALS. All Rights Reserved.
    </p>

</div>
""", unsafe_allow_html=True)
