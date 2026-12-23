
import streamlit as st
import os
from google import genai

# ----------------------------------
# CONFIGURATION
# ----------------------------------

st.set_page_config(
    page_title="AfriMarketing AI",
    page_icon="⚡",
    layout="centered"
)

# ----------------------------------
# STYLING
# ----------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #0F0F0F;
    color: #FFFFFF;
}
.stTextInput input,
.stTextArea textarea {
    background-color: #FFFFFF !important;
    color: #000000 !important;
    border: 2px solid #D4AF37;
}
label {
    color: #D4AF37 !important;
    font-weight: bold;
}
.card {
    background: #1A1A1A;
    border-left: 4px solid #D4AF37;
    padding: 16px;
    border-radius: 8px;
    margin-bottom: 12px;
}
</style>
""", unsafe_allow_html=True)

# ----------------------------------
# KNOWLEDGE BASE
# ----------------------------------

def load_knowledge():
    knowledge = ""

    # Load permanent knowledge file
    if os.path.exists("knowledge_base.txt"):
        with open("knowledge_base.txt", "r", encoding="utf-8") as file:
            knowledge = file.read()

    return knowledge


# ----------------------------------
# SIDEBAR
# ----------------------------------

st.sidebar.title("✨ FAFI DIGITALS")

business_name = st.sidebar.text_input(
    "Business Name",
    value="FAFI Digitals"
)

phone_number = st.sidebar.text_input(
    "Phone Number",
    value="0901183481"
)

location = st.sidebar.selectbox(
    "Location",
    ["Addis Ababa Urban", "Nationwide"]
)

api_key = st.sidebar.text_input(
    "Gemini API Key",
    type="password",
    value=st.secrets.get("GEMINI_API_KEY", "")
)

st.sidebar.divider()

st.sidebar.subheader("📚 AI Knowledge Center")

st.sidebar.caption(
    "Give AfriMarketing AI your own marketing knowledge."
)

uploaded_file = st.sidebar.file_uploader(
    "Upload knowledge document",
    type=["txt", "md"]
)

permanent_knowledge = load_knowledge()

if uploaded_file:
    uploaded_knowledge = uploaded_file.read().decode("utf-8")
else:
    uploaded_knowledge = ""

extra_knowledge = st.sidebar.text_area(
    "Additional marketing information",
    placeholder="Add Ethiopian marketing strategies, consumer behavior, branding knowledge, etc.",
    height=180
)

knowledge_base = "\n\n".join(
    item for item in [
        permanent_knowledge,
        uploaded_knowledge,
        extra_knowledge
    ] if item.strip()
)

st.sidebar.success(
    f"Knowledge loaded: {len(knowledge_base)} characters"
)

# ----------------------------------
# MAIN APPLICATION
# ----------------------------------

st.title("AfriMarketing AI 🇪🇹")

st.caption(
    "FAFI Digitals | Ethiopian Marketing Intelligence Platform"
)

st.markdown(
    "Create marketing campaigns powered by AI and local market knowledge."
)

product_desc = st.text_area(
    "Describe your product or service:",
    placeholder="Example: Premium branding and logo packages for Ethiopian small businesses...",
    height=120
)

target_audience = st.text_input(
    "Target Audience",
    placeholder="Example: Young entrepreneurs in Addis Ababa"
)

marketing_goal = st.selectbox(
    "Marketing Objective",
    [
        "Brand Awareness",
        "Increase Sales",
        "Generate Leads",
        "Grow Social Media",
        "Launch New Product"
    ]
)

platform = st.multiselect(
    "Marketing Platforms",
    ["TikTok", "Telegram", "Instagram", "Facebook", "LinkedIn"],
    default=["TikTok", "Instagram"]
)

tone = st.selectbox(
    "Campaign Tone",
    [
        "Professional",
        "Creative",
        "Friendly",
        "Luxury",
        "Persuasive"
    ]
)

# ----------------------------------
# AI GENERATION
# ----------------------------------

if st.button(
    "🚀 GENERATE CAMPAIGN",
    type="primary",
    use_container_width=True
):

    if not product_desc.strip():
        st.warning("Please describe your product or service.")

    elif not api_key.strip():
        st.error("Please enter your Gemini API key in the sidebar.")

    else:

        prompt = f"""
You are AfriMarketing AI, an expert digital marketing
strategist specializing in African and Ethiopian markets.

You were developed by FAFI Digitals.

YOUR KNOWLEDGE BASE:
{knowledge_base if knowledge_base else "No additional knowledge has been provided yet. Use your general marketing knowledge and clearly avoid inventing local market statistics."}

IMPORTANT INSTRUCTIONS:
1. Use the supplied knowledge base when relevant.
2. Prioritize Ethiopian market realities and consumer behavior.
3. Do not invent statistics, research findings or customer facts.
4. If information is missing, clearly state assumptions.
5. Give practical strategies that small and medium businesses
   in Ethiopia can realistically implement.
6. Avoid generic marketing advice.
7. Use natural, persuasive language.
8. Consider local payment and communication preferences.
9. Do not claim that a business accepts a payment method
   unless the user confirms it.

BUSINESS INFORMATION:

Business name: {business_name}
Location: {location}
Phone: {phone_number}

Product or service:
{product_desc}

Target audience:
{target_audience or "Identify a suitable target audience"}

Marketing objective:
{marketing_goal}

Platforms:
{", ".join(platform)}

Tone:
{tone}

CREATE THE FOLLOWING:

SECTION 1: MARKETING STRATEGY
- Target audience analysis
- Customer pain points
- Unique selling proposition
- Recommended marketing approach

SECTION 2: SOCIAL MEDIA CAPTION
- Attention-grabbing headline
- Persuasive caption
- Relevant call to action
- Suitable hashtags

SECTION 3: TIKTOK VIDEO SCRIPT
- Strong opening hook
- Video scenes
- Voice-over
- Call to action

SECTION 4: CAMPAIGN IDEAS
- Three creative campaign ideas
- Explain how to implement each idea

SECTION 5: MARKETING RECOMMENDATIONS
- Practical recommendations
- Suggested content strategy
- Ways to measure campaign success

Make the output professional, detailed and practical.
"""

        try:
            with st.spinner(
                "AfriMarketing AI is analyzing your business and generating your strategy..."
            ):

                client = genai.Client(api_key=api_key)

                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt
                )

                result = response.text

                if not result:
                    st.error("The AI returned an empty response.")
                else:
                    st.session_state["campaign_result"] = result

                    st.success("Campaign generated successfully!")

        except Exception as e:
            st.error(
                "AI generation failed. Please check your API key, "
                "model availability and internet connection."
            )
            st.exception(e)


# ----------------------------------
# DISPLAY RESULTS
# ----------------------------------

if "campaign_result" in st.session_state:

    st.divider()

    st.subheader("⚡ Your AI Marketing Strategy")

    st.markdown(
        f'<div class="card">{st.session_state["campaign_result"]}</div>',
        unsafe_allow_html=True
    )

    st.download_button(
        "📥 Download Marketing Strategy",
        data=st.session_state["campaign_result"],
        file_name="afrimarketing_campaign.txt",
        mime="text/plain",
        use_container_width=True
    )

    if st.button("🗑️ Clear Results"):
        del st.session_state["campaign_result"]
        st.rerun()

# ----------------------------------
# FOOTER
# ----------------------------------

st.divider()

st.caption(
    "Powered by AfriMarketing AI | FAFI Digitals 🇪🇹"
)
