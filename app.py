"""ITI8800 Robotics exam study app (Nord theme).

Run with:  .venv/bin/streamlit run app.py
"""
import json
import random
from pathlib import Path

import streamlit as st

from content import UNITS, UNIT_BY_ID, ap_pool, mcq_pool
from theme import apply_theme, score_class, POLAR_NIGHT_1, FROST_1, AURORA_GREEN, AURORA_RED

SCORES_FILE = Path(__file__).parent / ".scores.json"

st.set_page_config(page_title="ITI8800 Exam Prep", page_icon="", layout="wide")
apply_theme()


# ---------------------------------------------------------------- scores ----
def load_scores():
    if SCORES_FILE.exists():
        try:
            return json.loads(SCORES_FILE.read_text())
        except json.JSONDecodeError:
            return {}
    return {}


def save_scores(scores):
    SCORES_FILE.write_text(json.dumps(scores, indent=2))


def unit_score_pct(unit_id):
    s = load_scores().get(unit_id)
    if not s or s["total"] == 0:
        return None
    return 100.0 * s["correct"] / s["total"]


def record_results(results):
    """results: {unit_id: [bool, ...]} (MCQ correctness + essay self-grades)."""
    scores = load_scores()
    for uid, oks in results.items():
        if not oks:
            continue
        entry = scores.setdefault(uid, {"correct": 0, "total": 0})
        entry["correct"] += sum(1 for x in oks if x)
        entry["total"] += len(oks)
    save_scores(scores)


# ------------------------------------------------------------- session ------
def new_session(questions):
    st.session_state.session = {
        "questions": questions,
        "idx": 0,
        "results": {},      # unit_id -> [bool,...] for scored items this session
        "checked": False,   # current MCQ already checked
        "marked": None,     # current essay self-grade: None / True / False
    }
    st.session_state.page = "session"
    st.rerun()


def build_unit_session(unit):
    qs = []
    for m in mcq_pool(unit):
        qs.append({"type": "mcq", "unit": unit["id"], **m})
    for a in ap_pool(unit):
        qs.append({"type": "ap", "unit": unit["id"], **a})
    new_session(qs)


def build_full_session():
    qs = []
    for unit in UNITS:
        mcqs = mcq_pool(unit)
        if mcqs:
            qs.append({"type": "mcq", "unit": unit["id"], **random.choice(mcqs)})
        aps = ap_pool(unit)
        if aps:
            qs.append({"type": "ap", "unit": unit["id"], **random.choice(aps)})
    random.shuffle(qs)
    new_session(qs)


# ---------------------------------------------------------------- pages -----
def home_page():
    st.title("ITI8800 Robotics - Exam Prep")
    st.caption("Midterm prep: 14 seminars, PA01, PA02. MCQ + active-participation essay questions.")

    mode = st.radio(
        "Study mode",
        options=["Per Seminar", "Full Course"],
        horizontal=True,
        key="mode_radio",
    )
    st.session_state.mode = "full" if mode == "Full Course" else "seminar"

    if st.session_state.mode == "full":
        st.markdown(
            "One session covering everything: for each seminar / PA, one random MCQ "
            "and one random active-participation question from its pool."
        )
        if st.button("Start full course session", type="primary"):
            build_full_session()
        return

    # Per Seminar: grid of clickable unit boxes with score badges
    cols_per_row = 4
    for row in range(0, len(UNITS), cols_per_row):
        cols = st.columns(cols_per_row)
        for col, unit in zip(cols, UNITS[row:row + cols_per_row]):
            with col:
                pct = unit_score_pct(unit["id"])
                css, label = score_class(pct)
                st.markdown(
                    f'<div class="unit-card">'
                    f'<span class="unit-id">{unit["id"]}</span>'
                    f'<div class="unit-title">{unit["title"]}</div>'
                    f'<span class="score-badge {css}">{label}</span>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
                if st.button("Study", key=f"open_{unit['id']}"):
                    st.session_state.selected = unit["id"]
                    st.session_state.page = "summary"
                    st.rerun()


def summary_page():
    unit = UNIT_BY_ID[st.session_state.selected]
    pct = unit_score_pct(unit["id"])
    css, label = score_class(pct)
    kind_word = "PA" if unit["kind"] == "pa" else "Seminar"
    st.title(f"{kind_word} {unit['id']} summary")
    st.markdown(
        f'<span class="score-badge {css}">Score: {label}</span>',
        unsafe_allow_html=True,
    )
    st.caption(unit["title"])

    if unit["kind"] == "pa":
        # Assignment recap upon session start
        st.subheader("Assignment recap")
        st.write(unit["recap_intro"])
        for i, step in enumerate(unit["recap"], 1):
            st.markdown(f"**{i}.** {step}")
        with st.expander("What your tests showed"):
            for e in unit["experiments"]:
                st.markdown(f"- {e}")
        with st.expander("Recognizable equations"):
            for e in unit["equations"]:
                st.latex(e)
    else:
        # 3-column layout: Takeaways | Equations | The Lab
        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown('<div class="summary-box"><h3>Takeaways</h3>', unsafe_allow_html=True)
            for t in unit["takeaways"]:
                st.markdown(f"- {t}")
            st.markdown("</div>", unsafe_allow_html=True)
        with c2:
            st.markdown('<div class="summary-box"><h3>Equations</h3>', unsafe_allow_html=True)
            if unit["equations"]:
                for e in unit["equations"]:
                    st.latex(e)
            else:
                st.markdown("- No equations to recognise for this seminar.")
            st.markdown("</div>", unsafe_allow_html=True)
        with c3:
            lab = unit["lab"]
            st.markdown('<div class="summary-box"><h3>The Lab</h3>', unsafe_allow_html=True)
            st.markdown(f"**{lab['id']}** - {lab['what']}")
            st.markdown(f"**Why:** {lab['why']}")
            st.markdown(f"**Where:** {lab['where']}")
            st.markdown("</div>", unsafe_allow_html=True)

    st.divider()
    b1, b2 = st.columns([1, 3])
    with b1:
        if st.button("Start session", type="primary"):
            build_unit_session(unit)
    with b2:
        if st.button("Back to menu"):
            st.session_state.page = "home"
            st.rerun()


def render_mcq(q, key_prefix):
    st.markdown(f'<div class="question-card"><span class="q-tag">MCQ - {q["unit"]}</span>', unsafe_allow_html=True)
    st.markdown(f"**{q['q']}**")
    letters = "ABCDEFGH"
    if q.get("latex"):
        grid_cols = st.columns(2)
        for i, opt in enumerate(q["options"]):
            with grid_cols[i % 2]:
                st.markdown(f"**{letters[i]}**")
                st.latex(opt)
        choice = st.radio("Your answer", options=[letters[i] for i in range(len(q["options"]))],
                          horizontal=True, key=f"{key_prefix}_radio")
        picked = letters.index(choice) if choice else None
    else:
        choice = st.radio("Your answer", options=list(range(len(q["options"]))),
                          format_func=lambda i: f"{letters[i]}. {q['options'][i]}",
                          horizontal=False, key=f"{key_prefix}_radio")
        picked = choice
    st.markdown("</div>", unsafe_allow_html=True)
    return picked


def session_page():
    s = st.session_state.session
    qs = s["questions"]
    idx = s["idx"]
    q = qs[idx]
    total = len(qs)

    st.progress((idx) / total, text=f"Question {idx + 1} / {total}")
    st.title("Study session")
    if st.session_state.mode == "seminar":
        st.caption(f"Unit: {q['unit']} - {UNIT_BY_ID[q['unit']]['title']}")

    key_prefix = f"q{idx}"
    sess = st.session_state.session

    if q["type"] == "mcq":
        picked = render_mcq(q, key_prefix)
        c1, c2 = st.columns([1, 3])
        with c1:
            check = st.button("Check answer", type="primary", disabled=sess["checked"])
        if check and picked is not None and not sess["checked"]:
            ok = picked == q["answer"]
            sess["results"].setdefault(q["unit"], []).append(ok)
            sess["checked"] = True
            st.rerun()
        if sess["checked"]:
            ok = sess["results"][q["unit"]][-1]
            if ok:
                st.markdown('<div class="feedback-ok">Correct.</div>', unsafe_allow_html=True)
            else:
                letters = "ABCDEFGH"
                st.markdown(
                    f'<div class="feedback-ko">Wrong - correct answer: {letters[q["answer"]]}.</div>',
                    unsafe_allow_html=True,
                )
            st.info(f"Why: {q['why']}")
    else:
        st.markdown(f'<div class="question-card"><span class="q-tag">Active participation - {q["unit"]}</span>', unsafe_allow_html=True)
        st.markdown(f"**{q['q']}**")
        st.text_area("Type your answer (active recall)", key=f"{key_prefix}_essay", height=150)
        st.markdown("</div>", unsafe_allow_html=True)
        with st.expander("Show model answer"):
            points = q.get("outline") or q.get("points")
            if points:
                st.markdown("**Exam outline:**")
                for p in points:
                    st.markdown(f"- {p}")
            if q.get("answer"):
                st.markdown("**Full answer:**")
                st.write(q["answer"])
        st.markdown("After comparing with the model answer, grade yourself (counts toward the score):")
        g1, g2 = st.columns(2)
        with g1:
            got = st.button("Got it", disabled=sess["marked"] is not None)
        with g2:
            missed = st.button("Missed it", disabled=sess["marked"] is not None)
        if got and sess["marked"] is None:
            sess["results"].setdefault(q["unit"], []).append(True)
            sess["marked"] = True
            st.rerun()
        if missed and sess["marked"] is None:
            sess["results"].setdefault(q["unit"], []).append(False)
            sess["marked"] = False
            st.rerun()
        if sess["marked"] is True:
            st.markdown('<div class="feedback-ok">Recorded: got it.</div>', unsafe_allow_html=True)
        elif sess["marked"] is False:
            st.markdown('<div class="feedback-ko">Recorded: missed it.</div>', unsafe_allow_html=True)

    st.divider()
    b1, b2 = st.columns([1, 3])
    with b1:
        if idx < total - 1:
            label = "Next question"
        else:
            label = "Finish session"
        if st.button(label, type="primary"):
            if q["type"] == "mcq" and not sess["checked"]:
                st.warning("Check the answer first (or skip ahead anyway).")
                if st.button("Skip without checking"):
                    s["idx"] += 1
                    s["checked"] = False
                    s["marked"] = None
                    st.rerun()
            else:
                if idx == total - 1:
                    record_results(sess["results"])
                    st.session_state.page = "results"
                else:
                    s["idx"] += 1
                    s["checked"] = False
                    s["marked"] = None
                st.rerun()
    with b2:
        if st.button("Abort session"):
            st.session_state.page = "home"
            st.session_state.session = None
            st.rerun()


def results_page():
    s = st.session_state.session
    res = s["results"]
    total_q = sum(len(v) for v in res.values())
    total_ok = sum(sum(v) for v in res.values())
    st.title("Session results")
    if total_q:
        st.metric("Score this session (MCQ + self-graded essays)", f"{100*total_ok/total_q:.0f}%", f"{total_ok}/{total_q}")
        for uid, oks in res.items():
            pct_new = unit_score_pct(uid)
            css, label = score_class(pct_new)
            st.markdown(
                f'{uid}: this session {sum(oks)}/{len(oks)} - '
                f'<span class="score-badge {css}">overall {label}</span>',
                unsafe_allow_html=True,
            )
    else:
        st.info("Nothing scored this session. Review the model answers above.")
    if st.button("Back to menu", type="primary"):
        st.session_state.page = "home"
        st.session_state.session = None
        st.rerun()


# ------------------------------------------------------------------ main ----
if "page" not in st.session_state:
    st.session_state.page = "home"
if "mode" not in st.session_state:
    st.session_state.mode = "seminar"

page = st.session_state.page
if page == "home":
    home_page()
elif page == "summary":
    summary_page()
elif page == "session":
    session_page()
elif page == "results":
    results_page()
