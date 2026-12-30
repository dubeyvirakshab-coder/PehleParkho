import streamlit as st
import sys
from pathlib import Path

# ==================================================
# PROJECT PATH AND BACKEND IMPORTS
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from backend.services.pipeline import verify_post


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="PehleParkho | Verify Before You Publish",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# HTML RENDERING HELPER
# IMPORTANT: st.html() RENDERS HTML DIRECTLY
# ==================================================

def render_html(content):
    st.html(content)


# ==================================================
# CUSTOM CSS
# ==================================================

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

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: #101827;
    border-right: 1px solid #263247;
}

[data-testid="stSidebar"] * {
    color: #E2E8F0;
}

/* BRAND */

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
    margin-top: 5px;
    letter-spacing: 1px;
}

/* HERO */

.hero {
    position: relative;
    overflow: hidden;
    padding: 55px 45px;
    border-radius: 22px;
    background:
        radial-gradient(
            circle at 85% 15%,
            rgba(14, 165, 233, 0.22),
            transparent 35%
        ),
        linear-gradient(
            120deg,
            #14233C,
            #102D46,
            #123B50
        );
    border: 1px solid #28516A;
    margin-bottom: 32px;
    box-shadow: 0 15px 45px rgba(0, 0, 0, 0.22);
}

.hero-label {
    color: #7DD3FC;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 2.5px;
    text-transform: uppercase;
    margin-bottom: 15px;
}

.hero h1 {
    color: #FFFFFF;
    font-size: clamp(34px, 5vw, 52px);
    font-weight: 800;
    line-height: 1.15;
    letter-spacing: -1.8px;
    margin: 12px 0 18px 0;
}

.hero h1 span {
    color: #38BDF8;
}

.hero p {
    color: #CBD5E1;
    font-size: 16px;
    max-width: 680px;
    line-height: 1.8;
    margin-bottom: 0;
}

/* SECTION HEADINGS */

.section-title {
    font-size: 23px;
    font-weight: 700;
    color: #F8FAFC;
    margin-bottom: 8px;
}

.muted {
    color: #94A3B8;
    font-size: 14px;
}

/* CONTENT CARDS */

.info-card {
    background: #111C2D;
    border: 1px solid #26364D;
    border-radius: 14px;
    padding: 20px;
    min-height: 125px;
    transition: all 0.25s ease;
}

.info-card:hover {
    border-color: #38BDF8;
    transform: translateY(-3px);
    box-shadow: 0 8px 25px rgba(14, 165, 233, 0.10);
}

.info-card h3 {
    color: #7DD3FC;
    font-size: 16px;
    margin-top: 0;
}

.info-card p {
    color: #AAB8CA;
    font-size: 13px;
    line-height: 1.6;
    margin-bottom: 0;
}

/* TRANSPARENCY NOTICE */

.notice {
    background: #17243A;
    border: 1px solid #34506F;
    padding: 18px;
    border-radius: 10px;
    color: #CBD5E1;
    font-size: 13px;
    line-height: 1.7;
}

/* BUTTONS */

div.stButton > button {
    background: #0284C7;
    color: white;
    border: none;
    border-radius: 9px;
    padding: 10px 22px;
    font-weight: 700;
    width: 100%;
    transition: all 0.2s ease;
}

div.stButton > button:hover {
    background: #0369A1;
    color: white;
    border: none;
}

/* INPUTS */

.stTextArea textarea {
    background: #111C2D;
    color: white;
    border: 1px solid #334155;
    border-radius: 10px;
}

[data-testid="stFileUploader"] {
    background: #111C2D;
    border: 1px dashed #3B82A0;
    border-radius: 12px;
    padding: 10px;
}

/* DIVIDERS */

hr {
    border-color: #263247;
}

/* METRICS */

[data-testid="stMetric"] {
    background: #111C2D;
    border: 1px solid #26364D;
    padding: 16px;
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# VERIFICATION REPORT
# ==================================================

VERDICTS = {
    "PUBLISH": (st.success, "✅ Ready to publish"),
    "LABEL": (st.warning, "🏷️ Publish with an 'Unverified' label"),
    "HOLD": (st.error, "⛔ Held for review"),
    "NOT_CHECKED": (st.warning, "⚠️ Could not be checked"),
    "NOTHING_TO_CHECK": (st.info, "💬 No factual claim to check"),
}

STANCE_LABELS = {
    "SUPPORTS": "🟢 Supports",
    "CONTRADICTS": "🔴 Contradicts",
    "NOT_RELEVANT": "⚪ Does not settle it",
    "NOT_ANALYSED": "⚪ Not analysed",
}


def display_report(report):

    show, headline = VERDICTS[report["decision"]]
    show(f"**{headline}**")

    for number, claim in enumerate(report["claims"], start=1):

        st.subheader(f"Claim {number}")
        st.text(claim["claim"])
        st.write(f"**{VERDICTS[claim['decision']][1]}**: {claim['reason']}")

        for problem in claim["problems"]:
            st.caption(problem)

        # Show only sources that matter
        sources = [
            s for s in claim["sources"]
            if s["stance"] in ("SUPPORTS", "CONTRADICTS", "NOT_ANALYSED")
        ]

        if not sources:
            st.caption(
                f"Checked {len(claim['sources'])} trusted-source results. "
                "None settles this claim."
            )

        for source in sources:

            title = (
                f"{STANCE_LABELS[source['stance']]} | "
                f"{source['domain']} | {source['source_type']}"
            )

            with st.expander(title):

                st.text(source["title"])

                if source.get("quote"):
                    st.text(f'Evidence: "{source["quote"]}"')
                    st.text(source["reason"])

                st.caption(
                    f"Published: {source.get('published_date') or 'date unknown'}"
                )
                st.link_button("Open source", source["url"])

    if report["skipped"]:
        st.info(
            f"{len(report['skipped'])} more sentence(s) were not checked."
        )

    st.caption(
        "This is an automated preliminary check of the evidence found, "
        "not a final verdict. Open the sources before acting."
    )


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    render_html("""
    <div class="brand">
        Pehle<span>Parkho</span> 🛡️
    </div>
    <div class="tagline">
        VERIFY BEFORE YOU PUBLISH
    </div>
    """)

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "🏠 Home",
            "🔍 Verify Content",
            "📊 Verification History",
            "ℹ️ About Project"
        ]
    )

    st.divider()

    st.markdown("### Your Digital Safety")

    st.caption(
        "Think before you share. Verify before you publish."
    )

    st.markdown("---")

    st.caption("PehleParkho • Hackathon MVP")


# ==================================================
# HOME PAGE
# ==================================================

if page == "🏠 Home":

    # HERO

    render_html("""
    <div class="hero">

        <div class="hero-label">
            🛡️ AI-POWERED CONTENT VERIFICATION
        </div>

        <h1>
            Before You Share,<br>
            Think. <span>Verify.</span> Publish.
        </h1>

        <p>
            Misinformation spreads when content is shared without context.
            PehleParkho helps you examine digital content before it reaches
            the public, giving you the evidence and context to make informed
            decisions.
        </p>

    </div>
    """)

    # CONTENT TYPES

    render_html("""
    <div class="section-title">
        What do you want to verify?
    </div>
    <p class="muted">
        Choose a content type to begin your review.
    </p>
    """)

    col1, col2, col3, col4 = st.columns(4)

    cards = [
        (col1, "📝", "Text",
         "Examine claims, statements and misleading context."),

        (col2, "🖼️", "Images",
         "Inspect images and potential manipulation."),

        (col3, "🎥", "Videos",
         "Review video content and possible recycled footage."),

        (col4, "🎙️", "Audio",
         "Examine audio content and possible synthetic media.")
    ]

    for column, emoji, heading, description in cards:

        with column:

            render_html(f"""
            <div class="info-card">
                <h3>{emoji} {heading}</h3>
                <p>{description}</p>
            </div>
            """)

    st.write("")
    st.divider()

    # VERIFICATION INPUT

    render_html("""
    <div class="section-title">
        Start your verification
    </div>
    """)

    content_type = st.selectbox(
        "Select content type",
        ["Text", "Image", "Video", "Audio"]
    )

    uploaded_file = None
    text_content = ""

    if content_type == "Text":

        text_content = st.text_area(
            "Paste the content you want to verify",
            placeholder=(
                "Paste a news headline, social media post, "
                "claim or message here..."
            ),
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

                st.image(
                    uploaded_file,
                    caption="Uploaded image",
                    width=350
                )

    # REVIEW BUTTON

    if st.button(
        "🔍 Review My Content",
        use_container_width=True
    ):

        if content_type == "Text" and not text_content.strip():

            st.warning("Please enter some text before continuing.")

        elif content_type != "Text" and uploaded_file is None:

            st.warning(
                f"Please upload a {content_type.lower()} first."
            )

        elif content_type == "Text":

            with st.spinner("Collecting and reading evidence..."):

                report = verify_post(text_content)

            if report["success"]:
                display_report(report)
            else:
                st.error(report["message"])

        else:

            st.info(
                f"{content_type} upload received. "
                "Its dedicated verification module is not implemented yet."
            )

    # TRANSPARENCY NOTICE

    st.divider()

    render_html("""
    <div class="notice">

        <b>Transparency matters:</b>

        AI-generated content is not automatically misinformation.
        Our goal is to examine authenticity, factual claims and context
        separately. When evidence is insufficient, verification should
        remain inconclusive.

    </div>
    """)


# ==================================================
# VERIFY CONTENT PAGE
# ==================================================

elif page == "🔍 Verify Content":

    st.title("🔍 Content Verification")

    st.write("Submit content for a preliminary review.")

    st.info(
        "The verification interface is currently available on the Home page."
    )


# ==================================================
# HISTORY PAGE
# ==================================================

elif page == "📊 Verification History":

    st.title("📊 Verification History")

    st.info(
        "Your verification history will appear here once "
        "the database and history module are implemented."
    )


# ==================================================
# ABOUT PAGE
# ==================================================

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
    - Retrieve existing fact-check records from external sources.
    - Provide transparent evidence and explanations.
    - Encourage responsible sharing instead of automatic censorship.

    **Our principle:**

    Lack of evidence does not automatically mean content is false.
    """)