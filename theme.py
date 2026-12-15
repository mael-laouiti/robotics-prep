"""Nord theme CSS injection for the ITI8800 study app."""

# Nord palette
POLAR_NIGHT_0 = "#2E3440"
POLAR_NIGHT_1 = "#3B4252"
POLAR_NIGHT_2 = "#434C5E"
POLAR_NIGHT_3 = "#4C566A"
SNOW_STORM_0 = "#D8DEE9"
SNOW_STORM_1 = "#E5E9F0"
SNOW_STORM_2 = "#ECEFF4"
FROST_0 = "#8FBCBB"
FROST_1 = "#88C0D0"
FROST_2 = "#81A1C1"
FROST_3 = "#5E81AC"
AURORA_GREEN = "#A3BE8C"
AURORA_YELLOW = "#EBCB8B"
AURORA_RED = "#BF616A"
AURORA_ORANGE = "#D08770"
AURORA_PURPLE = "#B48EAD"

CSS = f"""
<style>
/* Page background + base text */
.stApp {{
    background-color: {POLAR_NIGHT_0};
    color: {SNOW_STORM_2};
}}
.stApp, .stApp p, .stApp li, .stApp span, .stApp label, .stApp div {{
    color: {SNOW_STORM_2};
}}
h1, h2, h3, h4, h5, h6 {{
    color: {FROST_1} !important;
    font-weight: 700 !important;
}}

/* Sidebar */
section[data-testid="stSidebar"] {{
    background-color: {POLAR_NIGHT_1};
}}
section[data-testid="stSidebar"] * {{
    color: {SNOW_STORM_1} !important;
}}

/* Buttons */
div.stButton > button {{
    background-color: {FROST_3};
    color: {SNOW_STORM_2} !important;
    border: none;
    border-radius: 6px;
    padding: 0.55rem 1.1rem;
    font-weight: 600;
    width: 100%;
}}
div.stButton > button:hover {{
    background-color: {FROST_2};
    color: {POLAR_NIGHT_0} !important;
}}

/* Primary action buttons */
div.stButton > button[data-testid="stBaseButton-primary"] {{
    background-color: {FROST_1};
    color: {POLAR_NIGHT_0} !important;
}}
div.stButton > button[data-testid="stBaseButton-primary"]:hover {{
    background-color: {FROST_0};
}}

/* Unit cards on the home grid */
.unit-card {{
    background-color: {POLAR_NIGHT_1};
    border: 1px solid {POLAR_NIGHT_3};
    border-radius: 8px;
    padding: 0.9rem 1rem;
    margin-bottom: 0.4rem;
    height: 100%;
}}
.unit-card .unit-id {{
    color: {FROST_1};
    font-weight: 700;
    font-size: 1.05rem;
}}
.unit-card .unit-title {{
    color: {SNOW_STORM_1};
    font-size: 0.85rem;
    margin-top: 0.2rem;
}}
.score-badge {{
    display: inline-block;
    border-radius: 999px;
    padding: 0.1rem 0.6rem;
    font-weight: 700;
    font-size: 0.8rem;
    margin-top: 0.45rem;
    color: {POLAR_NIGHT_0};
}}
.score-green {{ background-color: {AURORA_GREEN}; }}
.score-orange {{ background-color: {AURORA_YELLOW}; }}
.score-red {{ background-color: {AURORA_RED}; color: {SNOW_STORM_2}; }}
.score-none {{ background-color: {POLAR_NIGHT_3}; color: {SNOW_STORM_0}; }}

/* Summary column boxes */
.summary-box {{
    background-color: {POLAR_NIGHT_1};
    border: 1px solid {POLAR_NIGHT_3};
    border-top: 3px solid {FROST_2};
    border-radius: 8px;
    padding: 0.8rem 1rem;
    height: 100%;
}}
.summary-box h3 {{
    margin-top: 0;
    font-size: 1.05rem;
}}

/* Question cards */
.question-card {{
    background-color: {POLAR_NIGHT_1};
    border: 1px solid {POLAR_NIGHT_3};
    border-left: 4px solid {FROST_2};
    border-radius: 8px;
    padding: 1rem 1.2rem;
    margin-bottom: 1rem;
}}
.q-tag {{
    color: {AURORA_PURPLE};
    font-weight: 700;
    font-size: 0.8rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}}

/* Feedback */
.feedback-ok {{
    background-color: rgba(163, 190, 140, 0.15);
    border: 1px solid {AURORA_GREEN};
    border-radius: 6px;
    padding: 0.6rem 0.9rem;
    color: {AURORA_GREEN} !important;
    font-weight: 600;
}}
.feedback-ko {{
    background-color: rgba(191, 97, 106, 0.15);
    border: 1px solid {AURORA_RED};
    border-radius: 6px;
    padding: 0.6rem 0.9rem;
    color: {AURORA_RED} !important;
    font-weight: 600;
}}

/* Inputs */
div[data-testid="stTextArea"] textarea, div[data-testid="stTextInput"] input {{
    background-color: {POLAR_NIGHT_2} !important;
    color: {SNOW_STORM_2} !important;
    border: 1px solid {POLAR_NIGHT_3} !important;
    border-radius: 6px;
}}
div[data-testid="stRadio"] label, div[data-testid="stRadio"] span {{
    color: {SNOW_STORM_2} !important;
}}
div[data-baseweb="radio"] > div {{
    background-color: {POLAR_NIGHT_2};
}}

/* Expanders */
div[data-testid="stExpander"] {{
    background-color: {POLAR_NIGHT_2};
    border: 1px solid {POLAR_NIGHT_3};
    border-radius: 6px;
}}
div[data-testid="stExpander"] * {{
    color: {SNOW_STORM_1} !important;
}}

/* Metrics */
div[data-testid="stMetric"] {{
    background-color: {POLAR_NIGHT_1};
    border: 1px solid {POLAR_NIGHT_3};
    border-radius: 8px;
    padding: 0.6rem 1rem;
}}
div[data-testid="stMetric"] label {{ color: {FROST_2} !important; }}

/* Progress bar */
div[data-testid="stProgress"] > div > div {{
    background-color: {FROST_1};
}}

/* KaTeX */
.katex {{ color: {SNOW_STORM_2} !important; }}
.katex .katex-html {{ color: {SNOW_STORM_2} !important; }}

/* Misc */
hr {{ border-color: {POLAR_NIGHT_3} !important; }}
a {{ color: {FROST_1} !important; }}
</style>
"""


def apply_theme():
    import streamlit as st

    st.markdown(CSS, unsafe_allow_html=True)


def score_class(pct):
    """Return (css_class, label) for a score percentage."""
    if pct is None:
        return "score-none", "not attempted"
    if pct >= 80:
        return "score-green", f"{pct:.0f}%"
    if pct >= 50:
        return "score-orange", f"{pct:.0f}%"
    return "score-red", f"{pct:.0f}%"
