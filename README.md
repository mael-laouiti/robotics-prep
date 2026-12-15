# ITI8800 Robotics - Exam Prep App

Streamlit study app built from `materials/ITI8800 Exam Study Guide.pdf`. Nord theme.

## Run

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/streamlit run app.py
```

## Modes

- **Per Seminar** - grid of 16 clickable boxes (S1-S14, PA01, PA02), each with a % score badge (red < 50%, orange 50-79%, green >= 80%, persisted in `.scores.json`). Score = MCQ accuracy + essay self-grades. Clicking a box opens the unit summary: `Seminar X summary` with 3 columns (Takeaways | Equations rendered in LaTeX | The Lab). PA units show the assignment recap instead. "Start session" runs that unit's MCQ + essay pool.
- **Full Course** - one session with one random MCQ and one random active-participation question drawn from each unit's pool (32 questions total).

## Question types

- **MCQ**: trade-off/alternative questions plus equation-recognition questions with LaTeX-rendered options (`st.latex`). Immediate correct/wrong feedback with explanation.
- **Active participation (essay)**: type your answer in a text field, reveal the model exam outline + full answer, then self-grade with "Got it" / "Missed it" - the self-grade counts toward the unit score.

## Layout

```
app.py            entry point, page flow, scoring
theme.py          Nord palette CSS
content/          study content (seminars S1-S14, PA01/PA02, equation sheet)
.scores.json      per-unit MCQ scores (gitignored)
```
