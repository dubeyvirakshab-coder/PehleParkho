
import streamlit as st
import sys
from pathlib import Path

# Make the project root accessible
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from backend.services.text_analyzer import analyze_text
# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="PehleParkho | Verify Before You Publish",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: #080D19;
    color: #F1F5F9;
}

[data-testid="stSidebar"] {
    background: #101827;
    border-right: 1px solid #263247;
}

[data-testid="stSidebar"] * {
    color: #E2E8F0;
}

.brand {
    font-size: 27px;
    font-weight: 800;
    color: #FFFFFF;
    letter-spacing: -1px;
}

.brand span {
    color: #38BDF8;
}

.tagline {
    color: #94A3B8;
    font-size: 12px;
    margin-top: -5px;
}

.hero {
    padding: 42px 35px;
    border-radius: 20px;
    background: linear-gradient(120deg, #14233C, #102D46, #123B50);
    border: 1px solid #28516A;
    margin-bottom: 28px;
}

.hero-label {
    color: #7DD3FC;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
}

.hero h1 {
    color: white;
    font-size: 43px;
    font-weight: 800;
    margin: 13px 0;
}

.hero p {
    color: #CBD5E1;
    font-size: 16px;
    max-width: 700px;
    line-height: 1.7;
}

.section-title {
    font-size: 23px;
    font-weight: 700;
    color: #F8FAFC;
    margin-bottom: 5px;
}

.muted {
    color: #94A3B8;
    font-size: 14px;
}

.info-card {
    background: #111C2D;
    border: 1px solid #26364D;
    border-radius: 14px;
    padding: 20px;
    min-height: 125px;
}

.info-card h3 {
    color: #7DD3FC;
    font-size: 16px;
}

.info-card p {
    color: #AAB8CA;
    font-size: 13px;
}

.notice {
    background: #17243A;
    border: 1px solid #34506F;
    padding: 14px 17px;
    border-radius: 10px;
    color: #CBD5E1;
    font-size: 13px;
}

div.stButton > button {
    background: #0284C7;
    color: white;
    border: none;
    border-radius: 9px;
    padding: 10px 22px;
    font-weight: 700;
    width: 100%;
}

div.stButton > button:hover {
    background: #0369A1;
    color: white;
}

.stTextArea textarea {
    background: #111C2D;
    color: white;
    border: 1px solid #334155;
}

[data-testid="stFileUploader"] {
    background: #111C2D;
    border: 1px dashed #3B82A0;
    border-radius: 12px;
    padding: 10px;
}

hr {
    border-color: #263247;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown(
        '<div class="brand">Pehle<span>Parkho</span> 🛡️</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="tagline">VERIFY BEFORE YOU PUBLISH</div>',
        unsafe_allow_html=True
    )

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "🏠 Home",
            "🔍 Verify Content",
            "📊 Verification History",
            "ℹ️ About Project"
        ],
        label_visibility="visible"
    )

    st.divider()

    st.markdown("### Your Digital Safety")
    st.caption("Think before you share. Verify before you publish.")

    st.markdown("---")
    st.caption("PehleParkho • Hackathon MVP")


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

if page == "🏠 Home":

    st.markdown("""
    <div class="hero">
        <div class="hero-label">AI-POWERED CONTENT VERIFICATION</div>
        <h1>Before You Share,<br>Think. Verify. Publish.</h1>
        <p>
            Misinformation spreads when content is shared without context.
            PehleParkho helps you examine digital content before it reaches
            the public.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-title">What do you want to verify?</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="muted">Choose a content type to begin your review.</p>',
        unsafe_allow_html=True
    )

    col1, col2, col3, col4 = st.columns(4)

    cards = [
        (col1, "📝", "Text", "Examine claims, statements and misleading context."),
        (col2, "🖼️", "Images", "Inspect images and potential manipulation."),
        (col3, "🎥", "Videos", "Review video content and possible recycled footage."),
        (col4, "🎙️", "Audio", "Examine audio content and possible synthetic media.")
    ]

    for column, emoji, heading, description in cards:
        with column:
            st.markdown(f"""
            <div class="info-card">
                <h3>{emoji} {heading}</h3>
                <p>{description}</p>
            </div>
            """, unsafe_allow_html=True)

    st.write("")
    st.markdown("---")

    st.markdown(
        '<div class="section-title">Start your verification</div>',
        unsafe_allow_html=True
    )

    content_type = st.selectbox(
        "Select content type",
        ["Text", "Image", "Video", "Audio"]
    )

    uploaded_file = None
    text_content = ""

    if content_type == "Text":

        text_content = st.text_area(
            "Paste the content you want to verify",
            placeholder="Paste a news headline, social media post, claim or message here...",
            height=180
        )

    else:

        allowed_types = {
            "Image": ["png", "jpg", "jpeg", "webp"],
            "Video": ["mp4", "mov", "avi", "mkv"],
            "Audio": ["mp3", "wav", "m4a", "ogg"]
        }

        uploaded_file = st.file_uploader(
            f"Upload your {content_type.lower()}",
            type=allowed_types[content_type]
        )

        if uploaded_file:
            st.success(f"File selected: {uploaded_file.name}")

            if content_type == "Image":
                st.image(uploaded_file, caption="Uploaded image", width=350)

    st.markdown("")

if st.button("🔍 Review My Content", use_container_width=True):

    if content_type == "Text" and not text_content.strip():

        st.warning("Please enter some text before continuing.")

    elif content_type != "Text" and uploaded_file is None:

        st.warning(f"Please upload a {content_type.lower()} first.")

    elif content_type == "Text":

        with st.spinner("Analyzing submitted text..."):

            result = analyze_text(text_content)

        if result["success"]:

            st.success("Text analysis completed!")

            st.subheader("Analysis Summary")

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "Statements identified",
                    result["total_sentences"]
                )

            with col2:
                st.metric(
                    "Verification status",
                    result["verification_status"]
                )

            st.info(result["message"])

            st.subheader("Extracted Statements")

            for claim in result["claims"]:

                with st.expander(
                    f"Claim {claim['claim_id']}: {claim['type']}"
                ):

                    st.write(claim["statement"])

                    st.write("**Dates identified:**", 
                             ", ".join(claim["dates"]) or "None")

                    st.write("**Numbers identified:**",
                             ", ".join(claim["numbers"]) or "None")

            st.warning(
                "These are extracted candidate claims, not verified facts. "
                "Evidence retrieval has not been implemented yet."
            )

        else:

            st.error(result["message"])

    else:

        st.info(
            f"{content_type} upload received. "
            "Its dedicated verification module is not implemented yet."
        )

    st.markdown("---")

    st.markdown("""
    <div class="notice">
        <b>Transparency matters:</b> AI-generated content is not automatically
        misinformation. Our goal is to examine authenticity, factual claims
        and context separately. When evidence is insufficient, verification
        should remain inconclusive.
    </div>
    """, unsafe_allow_html=True)


# --------------------------------------------------
# VERIFY CONTENT PAGE
# --------------------------------------------------

elif page == "🔍 Verify Content":

    st.title("🔍 Content Verification")
    st.write("Submit content for a preliminary review.")

    st.info("The verification engine will be integrated in the next development stage.")


# --------------------------------------------------
# HISTORY PAGE
# --------------------------------------------------

elif page == "📊 Verification History":

    st.title("📊 Verification History")

    st.info(
        "Your verification history will appear here once "
        "the database and verification engine are implemented."
    )


# --------------------------------------------------
# ABOUT PAGE
# --------------------------------------------------

elif page == "ℹ️ About Project":

    st.title("About PehleParkho")

    st.markdown("""
    ### Verify Before You Publish

    PehleParkho is an AI-powered pre-publication content verification
    and digital safety platform.

    **Our objectives:**

    - Identify potentially misleading factual claims.
    - Examine AI-generated and manipulated media.
    - Detect old media presented with false dates or locations.
    - Provide transparent evidence and explanations.
    - Encourage responsible sharing instead of automatic censorship.

    **Our principle:**

    Lack of evidence does not automatically mean content is false.
    """)
