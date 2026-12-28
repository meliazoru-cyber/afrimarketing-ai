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
