"""CareerPath AI — polished Streamlit interface.

The recommendation algorithm and dataset remain unchanged in recommendation.py.
This file only handles navigation, profile input, and presentation.
"""
import pandas as pd
import streamlit as st

import recommendation as rec

st.set_page_config(
    page_title="CareerPath AI",
    page_icon="CP",
    layout="wide",
    initial_sidebar_state="expanded",
)

PAGES = ["Home", "Assessment"]
EDU_LABELS = {v[0]: k for k, v in rec.EDUCATION_MENU.items()}
INTEREST_LABELS = {v[0]: k for k, v in rec.INTEREST_MENU.items()}
NOT_SPECIFIED = "Prefer not to say"

SKILL_OPTIONS = list(rec.skill_catalog["skill_name"])
SKILL_GROUP = dict(zip(rec.skill_catalog["skill_name"], rec.skill_catalog["skill_group"]))
skill_label = lambda name: f"{name}  ·  {rec.SHORT_GROUP[SKILL_GROUP[name]]}"

if "page" not in st.session_state:
    st.session_state.page = "Home"


def go_to_assessment():
    st.session_state.page = "Assessment"


# Keep profile inputs when the user switches between pages.
for _key in [
    k for k in list(st.session_state)
    if k in ("education", "interests", "skills") or k.startswith("level_")
]:
    if _key in st.session_state:
        st.session_state[_key] = st.session_state[_key]


# ---------------------------------------------------------------------------
# Visual system
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    :root {
        --navy: #10243D;
        --navy-2: #173B63;
        --blue: #2867A5;
        --blue-soft: #EAF2FA;
        --ink: #182638;
        --muted: #65758A;
        --line: #E2E8F0;
        --surface: #FFFFFF;
        --canvas: #F5F7FA;
        --green: #187A59;
        --red: #A84A50;
    }

    .stApp { background: var(--canvas); color: var(--ink); }
    [data-testid="stHeader"] { background: rgba(245,247,250,.94); }
    .block-container {
        max-width: 1180px;
        padding-top: 3.25rem !important;
        padding-bottom: 3rem;
    }
    h1, h2, h3 { color: var(--navy) !important; letter-spacing: -.025em; }
    h1 { font-size: clamp(1.8rem, 3vw, 2.45rem) !important; font-weight: 720 !important; }
    h2 { font-size: 1.48rem !important; font-weight: 680 !important; }
    h3 { font-size: 1.12rem !important; font-weight: 650 !important; }
    p, label, .stMarkdown { color: var(--ink); }
    [data-testid="stSidebar"] {
        background: var(--navy);
        border-right: 1px solid #203B59;
    }
    [data-testid="stSidebar"] * { color: #F4F7FB !important; }
    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        border-radius: 9px;
        padding: .42rem .55rem;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        background: rgba(255,255,255,.08);
    }
    [data-testid="stSidebar"] hr { border-color: rgba(255,255,255,.16); }
    .brand-lockup { display:flex; align-items:center; gap:11px; margin: .15rem 0 1.7rem; }
    .brand-mark {
        width:39px; height:39px; border-radius:11px; display:flex;
        align-items:center; justify-content:center; background:#EAF2FA;
        color:#173B63 !important; font-weight:800; font-size:1rem;
        letter-spacing:-.04em;
    }
    .brand-name { font-size:1.08rem; font-weight:720; color:white; }
    .brand-sub { color:#B8C7D8 !important; font-size:.76rem; margin-top:1px; }
    .eyebrow {
        color:var(--blue); font-size:.74rem; font-weight:750;
        text-transform:uppercase; letter-spacing:.12em; margin-bottom:.45rem;
    }
    .hero {
        background:linear-gradient(115deg, #10243D 0%, #173B63 100%);
        border-radius:18px; padding:2.1rem 2.2rem; color:white;
        margin: .35rem 0 1.35rem; box-shadow:0 12px 30px rgba(16,36,61,.10);
    }
    .hero h1 { color:white !important; margin:0 0 .5rem !important; }
    .hero p { color:#D7E3F0 !important; max-width:720px; margin-bottom:0; line-height:1.65; }
    .hero-kicker { color:#AFC8E2; text-transform:uppercase; letter-spacing:.13em;
        font-size:.72rem; font-weight:750; margin-bottom:.55rem; }
    .section-intro { color:var(--muted); margin-top:-.45rem; margin-bottom:1.2rem; }
    .feature-card {
        background:var(--surface); border:1px solid var(--line); border-radius:13px;
        padding:1.05rem 1.05rem 1rem; min-height:150px;
        box-shadow:0 3px 12px rgba(20,42,68,.035);
    }
    .feature-number { color:var(--blue); font-size:.75rem; font-weight:800; letter-spacing:.08em; }
    .feature-title { color:var(--navy); font-size:1rem; font-weight:700; margin:.4rem 0 .35rem; }
    .feature-copy { color:var(--muted); font-size:.88rem; line-height:1.5; }
    .panel {
        background:white; border:1px solid var(--line); border-radius:14px;
        padding:1.2rem 1.25rem; margin-bottom:1rem;
        box-shadow:0 3px 12px rgba(20,42,68,.035);
    }
    .panel-heading { color:var(--navy); font-weight:700; font-size:1.04rem; margin-bottom:.25rem; }
    .panel-caption { color:var(--muted); font-size:.86rem; margin-bottom:.8rem; }
    .result-card {
        background:white; border:1px solid var(--line); border-radius:15px;
        padding:1.2rem 1.3rem; margin:.7rem 0 1rem;
        box-shadow:0 4px 16px rgba(20,42,68,.045);
    }
    .rank {
        display:inline-flex; align-items:center; justify-content:center;
        width:31px; height:31px; border-radius:9px; background:var(--blue-soft);
        color:var(--navy-2); font-size:.88rem; font-weight:800; margin-right:.55rem;
    }
    .career-title { color:var(--navy); font-size:1.16rem; font-weight:730; }
    .career-code { color:var(--muted); font-size:.76rem; margin:.25rem 0 .8rem 2.45rem; }
    .score-label { color:var(--muted); font-size:.72rem; font-weight:700;
        text-transform:uppercase; letter-spacing:.07em; }
    .score-value { color:var(--navy); font-size:1.55rem; font-weight:760; line-height:1.3; }
    .skill-heading { font-size:.84rem; font-weight:750; margin:.6rem 0 .45rem; }
    .skill-chip {
        display:inline-block; border-radius:7px; padding:5px 8px; margin:3px 4px 3px 0;
        font-size:.76rem; line-height:1.3; border:1px solid transparent;
    }
    .match-chip { background:#EAF5F0; border-color:#D5EBDD; color:#176548; }
    .missing-chip { background:#FBF0F0; border-color:#F1DDDE; color:#93434A; }
    .empty-chip { background:#F1F4F7; border-color:#E4E9EF; color:#68788A; }
    .note-box {
        background:#F3F7FB; border-left:3px solid #7EA8D0; border-radius:0 8px 8px 0;
        padding:.75rem .9rem; color:#40566D; font-size:.86rem; line-height:1.55;
        margin-top:.85rem;
    }
    .disclaimer {
        color:var(--muted); font-size:.78rem; line-height:1.5;
        border-top:1px solid var(--line); padding-top:.9rem; margin-top:1rem;
    }
    div.stButton > button {
        border-radius:9px; min-height:2.65rem; font-weight:650;
        border:1px solid #CBD8E6; transition:none;
    }
    /* Primary button styling */
    div.stButton > button[kind="primary"],
    div.stButton > button[data-testid="stBaseButton-primary"] {
        background-color: #173B63 !important;
        border: 1px solid #173B63 !important;
        color: #FFFFFF !important;
        font-weight: 700 !important;
    }

    div.stButton > button[kind="primary"]:hover,
    div.stButton > button[data-testid="stBaseButton-primary"]:hover {
        background-color: #214D79 !important;
        border-color: #214D79 !important;
        color: #FFFFFF !important;
    }

    div.stButton > button[kind="primary"] *,
    div.stButton > button[data-testid="stBaseButton-primary"] * {
        color: #FFFFFF !important;
    }
    [data-testid="stProgressBar"] > div > div { background-color:#397DB8; }
    [data-testid="stMetric"] {
        background:#F6F9FC; border:1px solid var(--line);
        padding:.65rem .8rem; border-radius:10px;
    }
    [data-testid="stMetricLabel"] { color:var(--muted); }
    [data-testid="stMetricValue"] { color:var(--navy); }
    [data-testid="stExpander"] {
        border:1px solid var(--line); border-radius:9px; background:#FBFCFE;
    }
    div[data-baseweb="select"] > div, div[data-baseweb="input"] > div {
        border-radius:8px;
    }
    .footer-line { color:#8190A2; font-size:.75rem; margin-top:2rem; }
    @media (max-width: 700px) {
        .block-container { padding:1.2rem 1rem 2rem; }
        .hero { padding:1.45rem 1.25rem; border-radius:14px; }
        .feature-card { min-height:unset; }
        .result-card { padding:1rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Sidebar and navigation
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown(
        """
        <div class="brand-lockup">
            <div class="brand-mark">CP</div>
            <div>
                <div class="brand-name">CareerPath AI</div>
                <div class="brand-sub">Career discovery platform</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(" ")
    st.radio("WORKSPACE", PAGES, key="page", label_visibility="visible")
    st.markdown("---")
    


# ---------------------------------------------------------------------------
# Home
# ---------------------------------------------------------------------------
def home_page():
    st.markdown(
        f"""
        <div class="hero">
            <div class="hero-kicker">Make your next move with clarity</div>
            <h1>Find a career that fits your strengths.</h1>
            <p>CareerPath AI compares your education, skills and interests with
            <strong>{len(rec.career_table)} careers</strong> from the U.S. O*NET
            occupation database, then presents your five closest matches.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="eyebrow">A clear process</div>', unsafe_allow_html=True)
    st.subheader("How CareerPath AI works")
    st.markdown(
        '<p class="section-intro">A structured comparison turns your profile into practical career insights.</p>',
        unsafe_allow_html=True,
    )
    steps = [
        ("01", "Build your profile", "Choose your education, select relevant skills and rate your proficiency from 1 to 5."),
        ("02", "Create skill vectors", "Your profile and each career are represented using the same set of features."),
        ("03", "Compare similarity", "Cosine Similarity measures how closely your profile aligns with each career."),
        ("04", "Review your matches", "Explore the Top 5 careers, skill matches and the areas you can develop."),
    ]
    cols = st.columns(4)
    for col, (number, title, copy) in zip(cols, steps):
        with col:
            st.markdown(
                f"""
                <div class="feature-card">
                    <div class="feature-number">{number} / PROCESS</div>
                    <div class="feature-title">{title}</div>
                    <div class="feature-copy">{copy}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("")
    left, right = st.columns([1.45, 1])
    with left:
        st.markdown(
            """
            <div class="panel">
                <div class="panel-heading">Designed to make the next step clearer</div>
                <div class="panel-caption">Your results include more than a career title.</div>
                <ul style="color:#536579; line-height:1.8; padding-left:1.2rem; margin-bottom:0;">
                    <li>Five careers ranked against your profile</li>
                    <li>Similarity score for every recommendation</li>
                    <li>Skills that already match the career requirements</li>
                    <li>Missing skills to help guide your learning</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with right:
        st.markdown(
            """
            <div class="panel">
                <div class="panel-heading">Understand your score</div>
                <div class="panel-caption">A useful comparison, not a promise.</div>
                <p style="color:#536579; font-size:.88rem; line-height:1.6; margin:0;">
                    Similarity indicates how close your profile is to a career profile.
                    It is <strong>not</strong> a probability of career success or a guarantee
                    that a role is right for you.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.button(
        "Start your assessment",
        type="primary",
        use_container_width=False,
        on_click=go_to_assessment
    )

    st.markdown(
        '<div class="footer-line">CareerPath AI · Recommendations are based on the careers available in the supplied dataset.</div>',
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Results
# ---------------------------------------------------------------------------
def render_skill_chips(items, kind, limit):
    if not items:
        label = "No matching skills recorded" if kind == "match" else "No skill gaps identified"
        return f'<span class="skill-chip empty-chip">{label}</span>'
    css = "match-chip" if kind == "match" else "missing-chip"
    return "".join(
        f'<span class="skill-chip {css}">{item["skill_name"]} '
        f'<span style="opacity:.72">· {rec.SHORT_GROUP.get(item["skill_group"], item["skill_group"])}</span></span>'
        for item in items[:limit]
    )


def show_results(profile, top):
    st.markdown('<div class="eyebrow">Your profile analysis</div>', unsafe_allow_html=True)
    st.header("Your Top 5 career matches")
    st.markdown(
        '<p class="section-intro">Review your strongest matches and the skills that can move you closer to each role.</p>',
        unsafe_allow_html=True,
    )

    for warning in profile["warnings"]:
        st.warning(warning)

    for index, result in enumerate(top, 1):
        score = float(result["score"])
        left, right = st.columns([4.2, 1.15])
        with left:
            st.markdown(
                f"""
                <div style="padding-top:.25rem">
                    <div><span class="rank">{index:02d}</span><span class="career-title">{result['title']}</span></div>
                    <div class="career-code">O*NET occupation code: {result['onet_code']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with right:
            st.markdown(
                f'<div class="score-label">Similarity score</div><div class="score-value">{score:.3f}</div>',
                unsafe_allow_html=True,
            )
        st.progress(max(0.0, min(1.0, score)))

        match_col, missing_col = st.columns(2)
        with match_col:
            st.markdown('<div class="skill-heading" style="color:#176548">Matching skills</div>', unsafe_allow_html=True)
            st.markdown(render_skill_chips(result["matched"], "match", 8), unsafe_allow_html=True)
        with missing_col:
            st.markdown('<div class="skill-heading" style="color:#93434A">Skills to develop</div>', unsafe_allow_html=True)
            st.markdown(render_skill_chips(result["missing"], "missing", 6), unsafe_allow_html=True)

        st.markdown(
            f'<div class="note-box">{rec.explain(result, profile)}</div>',
            unsafe_allow_html=True,
        )

        with st.expander("View similarity by category"):
            rows = [
                {
                    "Category": group,
                    "Cosine similarity": (
                        "Not used" if pd.isna(value) else f"{float(value):.3f}"
                    ),
                }
                for group, value in result["blocks"].items()
            ]
            rows.append({
                "Category": "Education",
                "Cosine similarity": (
                    "Not used" if result["education_score"] is None
                    else f"{float(result['education_score']):.3f}"
                ),
            })
            st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
        st.markdown("---")

    st.markdown(
        '<div class="disclaimer">A skill is counted as matching when your proficiency reaches at least 60% of the level required by the career. '
        'Similarity scores range from 0 to 1 and are not probabilities of career success.</div>',
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Assessment
# ---------------------------------------------------------------------------
def assessment_page():
    st.markdown('<div class="eyebrow">Career assessment</div>', unsafe_allow_html=True)
    st.header("Build your student profile")
    st.markdown(
        '<p class="section-intro">Share a little about your background, interests and current skills to generate your recommendations.</p>',
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        st.markdown("#### 01 · Education and interests")
        education_col, interests_col = st.columns(2)
        education = education_col.selectbox(
            "Education level",
            [NOT_SPECIFIED] + list(EDU_LABELS),
            key="education",
        )
        interests = interests_col.multiselect(
            "Career interests",
            list(INTEREST_LABELS),
            key="interests",
            format_func=lambda item: (
                f"{item} — {rec.INTEREST_MENU[INTEREST_LABELS[item]][1]}"
            ),
            help="Select the types of activities and work environments that interest you.",
        )

        st.markdown("---")
        st.markdown("#### 02 · Skills and proficiency")
        st.caption(
            "Search the catalogue and select the skills you currently have. "
            "You can rate each selected skill from beginner to expert."
        )
        selected = st.multiselect(
            "Your skills",
            SKILL_OPTIONS,
            key="skills",
            format_func=skill_label,
            placeholder="Search and select skills…",
        )

        levels = {}
        if selected:
            st.markdown("**Rate your current proficiency**")
            level_labels = {
                1: "Beginner",
                2: "Basic",
                3: "Working",
                4: "Strong",
                5: "Expert",
            }
            st.caption("1 · Beginner     2 · Basic     3 · Working     4 · Strong     5 · Expert")
            for start in range(0, len(selected), 2):
                columns = st.columns(2)
                for column, name in zip(columns, selected[start:start + 2]):
                    with column:
                        st.session_state.setdefault(f"level_{name}", 3)
                        level = st.slider(
                            name,
                            min_value=1,
                            max_value=5,
                            key=f"level_{name}",
                            help=f"Choose your level: {level_labels[1]} to {level_labels[5]}.",
                        )
                        levels[name] = level
        else:
            st.info("Select at least one skill to rate your proficiency.")

        st.markdown("---")
        clicked = st.button(
            "Generate career recommendations",
            type="primary",
            use_container_width=True,
        )

    if clicked:
        if not levels:
            st.session_state.pop("result", None)
            st.warning("Please select and rate at least one skill before generating recommendations.")
        else:
            profile, top = rec.get_recommendations(
                EDU_LABELS.get(education),
                levels,
                [INTEREST_LABELS[item] for item in interests],
            )
            if top:
                st.session_state["result"] = (profile, top)
            else:
                st.session_state.pop("result", None)
                st.warning("No careers could be scored for this profile. Try adding more skills.")

    if "result" in st.session_state:
        st.markdown("")
        show_results(*st.session_state["result"])

        st.caption(
            "Want different recommendations? "
            "Update your profile and try again."
        )

        st.markdown("")

        retry_col, _ = st.columns([1, 3])

        with retry_col:
            if st.button(
                "Try Again",
                type="primary",
                use_container_width=True,
                key="try_again"
            ):
                st.session_state.pop("result", None)
                st.rerun()


if st.session_state.page == "Home":
    home_page()
else:
    assessment_page()
