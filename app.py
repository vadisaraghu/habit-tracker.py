"""
╔══════════════════════════════════════════════════════════════════╗
║              HABIT TRACKER — Streamlit Web Application           ║
║  A modern productivity dashboard to build powerful daily habits  ║
╚══════════════════════════════════════════════════════════════════╝

Author  : Senior Python Developer
Stack   : Streamlit · Plotly · JSON persistence
Deploy  : Streamlit Cloud ready
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import json
import os
import random
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path

# ─────────────────────────────────────────────────────────────────
# CONFIGURATION
# ─────────────────────────────────────────────────────────────────

# Page config — must be the very first Streamlit call
st.set_page_config(
    page_title="Habit Tracker",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────
# CONSTANTS
# ─────────────────────────────────────────────────────────────────

DATA_FILE = "habits_data.json"          # Persistence file
TODAY = datetime.now().strftime("%Y-%m-%d")
CATEGORIES = ["Health", "Fitness", "Study", "Work", "Other"]

MOTIVATIONAL_QUOTES = [
    "Small daily improvements are the key to staggering long-term results. 🚀",
    "You don't rise to the level of your goals, you fall to the level of your systems. 📐",
    "Success is the sum of small efforts, repeated day in and day out. ✨",
    "Habits are the compound interest of self-improvement. 📈",
    "The secret to getting ahead is getting started. 💡",
    "We are what we repeatedly do. Excellence is not an act, but a habit. 🌟",
    "It's not what we do once in a while that shapes our lives, but what we do consistently. 💪",
    "Your habits will determine your future. Make them count. 🎯",
    "The chains of habit are too light to be felt until they are too heavy to be broken. 🔗",
    "Motivation gets you started. Habit keeps you going. 🏃",
]

BADGE_TIERS = [
    {"name": "Beginner",   "emoji": "🌱", "min_completions": 0,   "color": "#6ee7b7"},
    {"name": "Consistent", "emoji": "⚡", "min_completions": 10,  "color": "#60a5fa"},
    {"name": "Master",     "emoji": "🏆", "min_completions": 30,  "color": "#fbbf24"},
    {"name": "Legend",     "emoji": "💎", "min_completions": 100, "color": "#f472b6"},
]

CATEGORY_COLORS = {
    "Health":  "#10b981",
    "Fitness": "#f59e0b",
    "Study":   "#6366f1",
    "Work":    "#ef4444",
    "Other":   "#8b5cf6",
}

# ─────────────────────────────────────────────────────────────────
# STYLING — injected once, controls the full UI palette
# ─────────────────────────────────────────────────────────────────

def inject_css():
    """Inject custom CSS for a dark, modern productivity SaaS look."""
    st.markdown("""
    <style>
    /* ── Google Fonts ── */
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=Space+Mono:wght@400;700&display=swap');

    /* ── Root tokens ── */
    :root {
        --bg-primary:   #0d0f14;
        --bg-secondary: #13161e;
        --bg-card:      #1a1e2a;
        --bg-card-hover:#20253a;
        --accent:       #6366f1;
        --accent-glow:  rgba(99,102,241,0.25);
        --text-primary: #e8eaf2;
        --text-muted:   #6b7280;
        --border:       rgba(255,255,255,0.06);
        --success:      #10b981;
        --warning:      #f59e0b;
        --danger:       #ef4444;
        --radius:       12px;
    }

    /* ── App shell ── */
    .stApp { background: var(--bg-primary); font-family: 'DM Sans', sans-serif; }
    .block-container { padding: 1.5rem 2rem 2rem; }

    /* ── Sidebar ── */
    section[data-testid="stSidebar"] {
        background: var(--bg-secondary) !important;
        border-right: 1px solid var(--border);
    }
    section[data-testid="stSidebar"] .block-container { padding: 1.5rem 1.25rem; }

    /* ── Typography ── */
    h1,h2,h3,h4 { font-family: 'DM Sans', sans-serif; color: var(--text-primary); letter-spacing: -0.02em; }
    p, li, label { color: var(--text-primary); }
    .stMarkdown { color: var(--text-primary); }

    /* ── Metric cards ── */
    [data-testid="stMetric"] {
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-radius: var(--radius);
        padding: 1.1rem 1.25rem;
        transition: border-color .2s;
    }
    [data-testid="stMetric"]:hover { border-color: var(--accent); }
    [data-testid="stMetricLabel"]  { color: var(--text-muted) !important; font-size: .8rem !important; text-transform: uppercase; letter-spacing: .08em; }
    [data-testid="stMetricValue"]  { color: var(--text-primary) !important; font-size: 2rem !important; font-weight: 700 !important; }
    [data-testid="stMetricDelta"]  { color: var(--success) !important; }

    /* ── Buttons ── */
    .stButton>button {
        background: var(--accent); color: #fff;
        border: none; border-radius: 8px;
        font-family: 'DM Sans', sans-serif;
        font-weight: 600; font-size: .9rem;
        padding: .5rem 1.2rem;
        transition: all .2s;
    }
    .stButton>button:hover { background: #4f52d0; box-shadow: 0 0 18px var(--accent-glow); transform: translateY(-1px); }

    /* ── Inputs & selects ── */
    .stTextInput>div>div>input,
    .stSelectbox>div>div>select,
    .stSelectbox [data-baseweb="select"] > div {
        background: var(--bg-card) !important;
        border: 1px solid var(--border) !important;
        border-radius: 8px !important;
        color: var(--text-primary) !important;
        font-family: 'DM Sans', sans-serif;
    }
    .stTextInput>div>div>input:focus { border-color: var(--accent) !important; box-shadow: 0 0 0 2px var(--accent-glow) !important; }

    /* ── Checkboxes ── */
    .stCheckbox > label { font-weight: 500; color: var(--text-primary) !important; }

    /* ── Divider ── */
    hr { border-color: var(--border); }

    /* ── Quote banner ── */
    .quote-banner {
        background: linear-gradient(135deg, #1a1e2a 0%, #20253a 100%);
        border-left: 3px solid var(--accent);
        border-radius: var(--radius);
        padding: 1rem 1.4rem;
        margin-bottom: 1.5rem;
        font-style: italic;
        color: #a5b4fc;
        font-size: 1rem;
    }

    /* ── Habit card ── */
    .habit-card {
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-radius: var(--radius);
        padding: 1.1rem 1.3rem;
        margin-bottom: .75rem;
        transition: all .2s;
    }
    .habit-card:hover { border-color: rgba(99,102,241,.4); background: var(--bg-card-hover); }
    .habit-card-completed { border-left: 3px solid var(--success) !important; }

    /* ── Badge pill ── */
    .badge {
        display: inline-block;
        padding: .2rem .7rem;
        border-radius: 999px;
        font-size: .75rem;
        font-weight: 700;
        letter-spacing: .04em;
        text-transform: uppercase;
    }

    /* ── Category tag ── */
    .cat-tag {
        display: inline-block;
        padding: .15rem .6rem;
        border-radius: 6px;
        font-size: .72rem;
        font-weight: 600;
        letter-spacing: .05em;
        text-transform: uppercase;
        margin-left: .5rem;
        opacity: .9;
    }

    /* ── Section headers ── */
    .section-header {
        font-size: 1.2rem;
        font-weight: 700;
        color: var(--text-primary);
        margin: 1.5rem 0 .75rem;
        padding-bottom: .5rem;
        border-bottom: 1px solid var(--border);
    }

    /* ── Streak badge ── */
    .streak { font-family: 'Space Mono', monospace; color: var(--warning); font-size: .85rem; font-weight: 700; }

    /* ── Plotly chart dark bg fix ── */
    .js-plotly-plot .plotly { border-radius: var(--radius); }

    /* ── Toggle/toggle label ── */
    .stToggle label { color: var(--text-muted) !important; }

    /* ── Scrollbar ── */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: var(--bg-primary); }
    ::-webkit-scrollbar-thumb { background: #2d3148; border-radius: 99px; }

    /* ── Sidebar app title ── */
    .sidebar-title {
        font-size: 1.5rem; font-weight: 800;
        color: var(--text-primary);
        letter-spacing: -.03em;
        margin-bottom: .25rem;
    }
    .sidebar-subtitle { color: var(--text-muted); font-size: .82rem; margin-bottom: 1.5rem; }

    /* ── Success alert ── */
    .stAlert { border-radius: var(--radius); }

    /* ── Download button ── */
    .stDownloadButton > button {
        background: transparent !important;
        border: 1px solid var(--accent) !important;
        color: #a5b4fc !important;
        font-size: .85rem;
    }
    .stDownloadButton > button:hover { background: var(--accent-glow) !important; }

    /* ── Empty state ── */
    .empty-state {
        text-align: center; padding: 3rem 1rem;
        color: var(--text-muted); font-size: 1rem;
    }
    .empty-state-icon { font-size: 3rem; margin-bottom: .75rem; }
    </style>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────
# DATA LAYER — load / save / CRUD helpers
# ─────────────────────────────────────────────────────────────────

def load_data() -> dict:
    """
    Load habit data from the JSON file.
    If the file doesn't exist, return a clean empty structure.
    """
    if Path(DATA_FILE).exists():
        try:
            with open(DATA_FILE, "r") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            pass
    return {"habits": []}


def save_data(data: dict) -> None:
    """Persist the current habit dictionary to disk as JSON."""
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


def init_session_state() -> None:
    """
    Bootstrap st.session_state on first run.
    All subsequent reruns reuse the existing state.
    """
    if "data" not in st.session_state:
        st.session_state.data = load_data()
    if "quote" not in st.session_state:
        st.session_state.quote = random.choice(MOTIVATIONAL_QUOTES)


def get_habit_badge(total_completions: int) -> dict:
    """Return the highest badge tier the user has earned."""
    earned = BADGE_TIERS[0]
    for tier in BADGE_TIERS:
        if total_completions >= tier["min_completions"]:
            earned = tier
    return earned


def compute_streak(completion_history: list) -> int:
    """
    Calculate the current consecutive-day streak from a list of
    date strings (YYYY-MM-DD).  A streak is counted backwards from
    today; any gap breaks it.
    """
    if not completion_history:
        return 0

    dates = sorted(set(completion_history), reverse=True)
    date_objs = [datetime.strptime(d, "%Y-%m-%d").date() for d in dates]

    today_date = datetime.now().date()
    streak = 0
    expected = today_date

    for d in date_objs:
        if d == expected:
            streak += 1
            expected -= timedelta(days=1)
        elif d == today_date - timedelta(days=1) and streak == 0:
            # Allow streak to still be active if not yet completed today
            expected = d - timedelta(days=1)
            streak += 1
        else:
            break
    return streak


def add_habit(name: str, category: str) -> bool:
    """
    Add a new habit.  Returns False if a habit with the same name
    already exists (case-insensitive check).
    """
    habits = st.session_state.data["habits"]
    if any(h["name"].lower() == name.lower() for h in habits):
        return False

    habits.append({
        "id": datetime.now().isoformat(),   # unique ID via timestamp
        "name": name.strip(),
        "category": category,
        "completion_history": [],           # list of "YYYY-MM-DD" strings
    })
    save_data(st.session_state.data)
    return True


def delete_habit(habit_id: str) -> None:
    """Remove a habit by its unique ID."""
    st.session_state.data["habits"] = [
        h for h in st.session_state.data["habits"] if h["id"] != habit_id
    ]
    save_data(st.session_state.data)


def toggle_completion(habit_id: str) -> None:
    """
    Toggle today's completion status for the given habit.
    Adds today's date if not already present; removes it if already there.
    """
    for habit in st.session_state.data["habits"]:
        if habit["id"] == habit_id:
            if TODAY in habit["completion_history"]:
                habit["completion_history"].remove(TODAY)
            else:
                habit["completion_history"].append(TODAY)
            break
    save_data(st.session_state.data)


def reset_all_habits() -> None:
    """Delete all habits and clear the JSON file."""
    st.session_state.data = {"habits": []}
    save_data(st.session_state.data)


# ─────────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────────

def render_sidebar() -> None:
    """Render the full sidebar: branding, add habit form, controls."""
    with st.sidebar:
        # ── App Branding ──────────────────────────────────────
        st.markdown('<div class="sidebar-title">🎯 Habit Tracker</div>', unsafe_allow_html=True)
        st.markdown('<div class="sidebar-subtitle">Build unstoppable daily rituals</div>', unsafe_allow_html=True)
        st.markdown("---")

        # ── Add Habit Form ────────────────────────────────────
        st.markdown("#### ✦ Add a New Habit")

        habit_name = st.text_input(
            "Habit Name",
            placeholder="e.g. Morning Run, Read 20 pages…",
            key="input_habit_name",
        )

        category = st.selectbox(
            "Category",
            CATEGORIES,
            key="input_category",
        )

        if st.button("＋ Add Habit", use_container_width=True):
            if not habit_name.strip():
                st.error("Please enter a habit name.")
            else:
                ok = add_habit(habit_name, category)
                if ok:
                    st.success(f"✅ **{habit_name}** added!")
                    st.rerun()
                else:
                    st.warning("A habit with this name already exists.")

        st.markdown("---")

        # ── Utilities ─────────────────────────────────────────
        st.markdown("#### ⚙ Controls")

        # Download CSV
        habits = st.session_state.data["habits"]
        if habits:
            csv_rows = []
            for h in habits:
                for d in h["completion_history"]:
                    csv_rows.append({
                        "Name": h["name"],
                        "Category": h["category"],
                        "Date": d,
                        "Streak": compute_streak(h["completion_history"]),
                        "Total Completions": len(h["completion_history"]),
                    })
            df_export = pd.DataFrame(csv_rows) if csv_rows else pd.DataFrame(columns=["Name","Category","Date","Streak","Total Completions"])
            st.download_button(
                label="⬇ Download Progress CSV",
                data=df_export.to_csv(index=False),
                file_name="habit_progress.csv",
                mime="text/csv",
                use_container_width=True,
            )

        # Reset all
        if st.button("🗑 Reset All Habits", use_container_width=True):
            reset_all_habits()
            st.rerun()

        st.markdown("---")
        st.markdown(
            '<p style="color:#4b5563;font-size:.75rem;text-align:center;">Made with ❤️ using Streamlit</p>',
            unsafe_allow_html=True,
        )


# ─────────────────────────────────────────────────────────────────
# DASHBOARD — metrics row
# ─────────────────────────────────────────────────────────────────

def render_dashboard() -> None:
    """Render the top KPI metric cards."""
    habits = st.session_state.data["habits"]
    total = len(habits)
    completed_today = sum(1 for h in habits if TODAY in h["completion_history"])
    pending_today   = total - completed_today
    pct = round((completed_today / total) * 100, 1) if total else 0.0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("📋 Total Habits",     total)
    c2.metric("✅ Completed Today",  completed_today)
    c3.metric("⏳ Pending Today",    pending_today)
    c4.metric("📊 Completion Rate",  f"{pct}%", delta=f"{pct}% today")


# ─────────────────────────────────────────────────────────────────
# HABIT LIST SECTION
# ─────────────────────────────────────────────────────────────────

def render_habit_list() -> None:
    """Render each habit as a card with checkbox, streak, badge, delete."""
    habits = st.session_state.data["habits"]

    st.markdown('<div class="section-header">📝 Your Habits</div>', unsafe_allow_html=True)

    if not habits:
        st.markdown(
            '<div class="empty-state">'
            '<div class="empty-state-icon">🌱</div>'
            'No habits yet — add your first one in the sidebar!'
            '</div>',
            unsafe_allow_html=True,
        )
        return

    for habit in habits:
        h_id    = habit["id"]
        h_name  = habit["name"]
        h_cat   = habit["category"]
        history = habit["completion_history"]
        streak  = compute_streak(history)
        total_c = len(history)
        done    = TODAY in history
        badge   = get_habit_badge(total_c)
        cat_col = CATEGORY_COLORS.get(h_cat, "#8b5cf6")

        card_class = "habit-card habit-card-completed" if done else "habit-card"
        st.markdown(f'<div class="{card_class}">', unsafe_allow_html=True)

        col_check, col_info, col_meta, col_del = st.columns([0.08, 0.52, 0.28, 0.12])

        with col_check:
            checked = st.checkbox(
                "",
                value=done,
                key=f"chk_{h_id}",
                label_visibility="collapsed",
            )
            if checked != done:
                toggle_completion(h_id)
                st.rerun()

        with col_info:
            status_icon = "✅" if done else "○"
            st.markdown(
                f"**{status_icon} {h_name}** "
                f'<span class="cat-tag" style="background:{cat_col}22;color:{cat_col}">{h_cat}</span>',
                unsafe_allow_html=True,
            )

        with col_meta:
            st.markdown(
                f'<span class="streak">🔥 {streak} day streak</span>&nbsp;&nbsp;'
                f'<span style="color:#6b7280;font-size:.8rem">· {total_c} total</span>&nbsp;&nbsp;'
                f'<span class="badge" style="background:{badge["color"]}22;color:{badge["color"]}">'
                f'{badge["emoji"]} {badge["name"]}</span>',
                unsafe_allow_html=True,
            )

        with col_del:
            if st.button("✕", key=f"del_{h_id}", help="Delete this habit"):
                delete_habit(h_id)
                st.rerun()

        st.markdown("</div>", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────
# ANALYTICS SECTION — Plotly charts
# ─────────────────────────────────────────────────────────────────

CHART_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="DM Sans, sans-serif", color="#9ca3af"),
    margin=dict(l=10, r=10, t=40, b=10),
    xaxis=dict(gridcolor="rgba(255,255,255,0.05)", zeroline=False),
    yaxis=dict(gridcolor="rgba(255,255,255,0.05)", zeroline=False),
)


def render_analytics() -> None:
    """Render line chart, bar chart, and heatmap analytics."""
    habits = st.session_state.data["habits"]

    st.markdown('<div class="section-header">📈 Analytics</div>', unsafe_allow_html=True)

    if not habits:
        st.info("Add some habits and start completing them to see analytics here!")
        return

    # ── Build a flat DataFrame of all completions ──────────────
    records = []
    for h in habits:
        for d in h["completion_history"]:
            records.append({"date": d, "name": h["name"], "category": h["category"]})

    if not records:
        st.info("Complete some habits to see your analytics!")
        return

    df = pd.DataFrame(records)
    df["date"] = pd.to_datetime(df["date"])

    # ── Chart 1 · Weekly completion trend (line) ──────────────
    last_30 = datetime.now() - timedelta(days=30)
    df_trend = (
        df[df["date"] >= last_30]
        .groupby("date")
        .size()
        .reset_index(name="completions")
    )
    # Fill missing dates with 0
    date_range = pd.date_range(start=last_30.date(), end=datetime.now().date())
    df_full = pd.DataFrame({"date": date_range})
    df_trend = df_full.merge(df_trend, on="date", how="left").fillna(0)
    df_trend["completions"] = df_trend["completions"].astype(int)

    fig_line = go.Figure()
    fig_line.add_trace(go.Scatter(
        x=df_trend["date"],
        y=df_trend["completions"],
        mode="lines+markers",
        line=dict(color="#6366f1", width=2.5, shape="spline"),
        marker=dict(size=6, color="#a5b4fc", line=dict(width=1.5, color="#6366f1")),
        fill="tozeroy",
        fillcolor="rgba(99,102,241,0.1)",
        name="Completions",
    ))
    fig_line.update_layout(
        title=dict(text="30-Day Completion Trend", font=dict(size=15, color="#e8eaf2")),
        showlegend=False,
        height=280,
        **CHART_LAYOUT,
    )

    # ── Chart 2 · Habit-wise completion count (bar) ───────────
    df_bar = df.groupby("name").size().reset_index(name="count").sort_values("count", ascending=True)
    fig_bar = go.Figure(go.Bar(
        x=df_bar["count"],
        y=df_bar["name"],
        orientation="h",
        marker=dict(
            color=df_bar["count"],
            colorscale=[[0, "#312e81"], [0.5, "#6366f1"], [1, "#a5b4fc"]],
            line=dict(width=0),
        ),
        text=df_bar["count"],
        textposition="auto",
    ))
    fig_bar.update_layout(
        title=dict(text="Habit-wise Completions", font=dict(size=15, color="#e8eaf2")),
        showlegend=False,
        height=max(220, len(df_bar) * 48 + 60),
        **CHART_LAYOUT,
    )

    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(fig_line, use_container_width=True, config={"displayModeBar": False})
    with col2:
        st.plotly_chart(fig_bar,  use_container_width=True, config={"displayModeBar": False})

    # ── Chart 3 · Calendar heatmap ────────────────────────────
    st.markdown("##### 📅 Completion Heatmap (last 12 weeks)")
    end_date   = datetime.now().date()
    start_date = end_date - timedelta(weeks=12)
    date_range = pd.date_range(start=start_date, end=end_date)

    df_heat = (
        df[df["date"].dt.date >= start_date]
        .groupby(df["date"].dt.date)
        .size()
        .reset_index()
    )
    df_heat.columns = ["date", "count"]

    all_dates = pd.DataFrame({"date": [d.date() for d in date_range]})
    df_heat = all_dates.merge(df_heat, on="date", how="left").fillna(0)
    df_heat["count"] = df_heat["count"].astype(int)

    # Build week × weekday grid
    df_heat["date"]    = pd.to_datetime(df_heat["date"])
    df_heat["weekday"] = df_heat["date"].dt.weekday   # 0=Mon … 6=Sun
    df_heat["week"]    = (df_heat["date"] - df_heat["date"].min()).dt.days // 7

    day_labels = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

    fig_heat = go.Figure(go.Heatmap(
        x=df_heat["week"],
        y=df_heat["weekday"],
        z=df_heat["count"],
        colorscale=[
            [0.0,  "#1a1e2a"],
            [0.001,"#312e81"],
            [0.3,  "#4338ca"],
            [0.7,  "#6366f1"],
            [1.0,  "#a5b4fc"],
        ],
        showscale=True,
        colorbar=dict(
            title="Count",
            tickfont=dict(color="#9ca3af"),
            titlefont=dict(color="#9ca3af"),
            bgcolor="rgba(0,0,0,0)",
        ),
        hovertemplate="Date: %{customdata}<br>Completions: %{z}<extra></extra>",
        customdata=df_heat["date"].dt.strftime("%b %d, %Y"),
        xgap=3, ygap=3,
    ))
    fig_heat.update_layout(
        height=230,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=50, r=10, t=10, b=10),
        xaxis=dict(showticklabels=False, showgrid=False),
        yaxis=dict(
            tickmode="array",
            tickvals=list(range(7)),
            ticktext=day_labels,
            tickfont=dict(color="#9ca3af", size=11),
            showgrid=False,
        ),
        font=dict(family="DM Sans, sans-serif", color="#9ca3af"),
    )
    st.plotly_chart(fig_heat, use_container_width=True, config={"displayModeBar": False})

    # ── Chart 4 · Category breakdown (donut) ─────────────────
    df_cat = df.groupby("category").size().reset_index(name="count")
    colors = [CATEGORY_COLORS.get(c, "#8b5cf6") for c in df_cat["category"]]

    fig_donut = go.Figure(go.Pie(
        labels=df_cat["category"],
        values=df_cat["count"],
        hole=0.55,
        marker=dict(colors=colors, line=dict(color="rgba(0,0,0,0.3)", width=2)),
        textfont=dict(color="#e8eaf2", size=12),
        hovertemplate="%{label}: %{value} completions<extra></extra>",
    ))
    fig_donut.update_layout(
        title=dict(text="By Category", font=dict(size=15, color="#e8eaf2")),
        showlegend=True,
        legend=dict(font=dict(color="#9ca3af")),
        height=300,
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=40, b=10),
    )
    st.plotly_chart(fig_donut, use_container_width=True, config={"displayModeBar": False})


# ─────────────────────────────────────────────────────────────────
# MAIN APP ENTRYPOINT
# ─────────────────────────────────────────────────────────────────

def main() -> None:
    inject_css()
    init_session_state()

    # ── Sidebar ───────────────────────────────────────────────
    render_sidebar()

    # ── Page header ───────────────────────────────────────────
    today_fmt = datetime.now().strftime("%A, %B %d · %Y")
    st.markdown(
        f"<h1 style='margin-bottom:.1rem'>🎯 Habit Tracker</h1>"
        f"<p style='color:#4b5563;margin-top:0'>{today_fmt}</p>",
        unsafe_allow_html=True,
    )

    # ── Motivational Quote ────────────────────────────────────
    st.markdown(
        f'<div class="quote-banner">"{ st.session_state.quote }"</div>',
        unsafe_allow_html=True,
    )

    # ── Dashboard KPIs ────────────────────────────────────────
    render_dashboard()

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Habit List + Analytics side by side on wide screens ──
    left, right = st.columns([1.1, 0.9], gap="large")
    with left:
        render_habit_list()
    with right:
        render_analytics()


if __name__ == "__main__":
    main()
