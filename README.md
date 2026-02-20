# 🎯 Habit Tracker — Streamlit App

A modern, dark-themed productivity dashboard to track daily habits, streaks, and progress — built with Streamlit + Plotly.

---

## ✨ Features

| Feature | Details |
|---|---|
| **Add Habits** | Name + category (Health, Fitness, Study, Work, Other) |
| **Daily Check-in** | Checkbox per habit, persists to JSON |
| **Streak Tracking** | Auto-calculates consecutive days |
| **Badge System** | 🌱 Beginner → ⚡ Consistent → 🏆 Master → 💎 Legend |
| **Motivational Quote** | Random quote on each session |
| **Analytics** | 30-day trend line, habit bar chart, 12-week heatmap, category donut |
| **CSV Export** | Download full completion history |
| **Persistence** | JSON file — survives page refreshes |

---

## 🖥 Local Development

```bash
# 1. Clone / download the project
cd habit_tracker

# 2. (Optional) create virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run
streamlit run app.py
```

The app opens at **http://localhost:8501**

---

## 🚀 Deploy to Streamlit Cloud

> **One-click deployment in ~3 minutes**

### Step 1 — Push to GitHub
```bash
git init
git add .
git commit -m "feat: habit tracker app"
gh repo create habit-tracker --public --push   # or use github.com UI
```

### Step 2 — Deploy on Streamlit Cloud
1. Go to **[share.streamlit.io](https://share.streamlit.io)** and sign in with GitHub.
2. Click **"New app"**.
3. Select your repository, branch (`main`), and set **Main file path** to `app.py`.
4. Click **"Deploy"**.

That's it — Streamlit Cloud auto-installs `requirements.txt` and serves your app at a public URL.

### Step 3 — Persistence Note
On Streamlit Cloud the `habits_data.json` file is written to the ephemeral container filesystem. Data **persists between reruns** within a session and for the lifetime of the container, but will reset on redeployment. For true cross-session cloud persistence, swap the JSON layer for:
- **Streamlit's built-in `st.experimental_connection`** with SQLite / Supabase
- **TinyDB** with a mounted volume
- **Firebase Firestore** (free tier)

For local or self-hosted use, the JSON file is fully persistent.

---

## 📁 File Structure

```
habit_tracker/
├── app.py                  # Main application (single file)
├── requirements.txt        # Python dependencies
├── habits_data.json        # Auto-created on first run
└── .streamlit/
    └── config.toml         # Theme & server settings
```

---

## 🏗 Architecture

```
main()
 ├── inject_css()           — custom dark SaaS theme
 ├── init_session_state()   — load JSON → session_state
 ├── render_sidebar()       — add habit form, download, reset
 ├── render_dashboard()     — 4× st.metric() KPI cards
 ├── render_habit_list()    — per-habit cards, checkboxes, badges
 └── render_analytics()     — Plotly line / bar / heatmap / donut
```

Data helpers: `load_data`, `save_data`, `add_habit`, `delete_habit`,
`toggle_completion`, `compute_streak`, `get_habit_badge`, `reset_all_habits`

---

## 📦 Dependencies

```
streamlit  >= 1.32
plotly     >= 5.20
pandas     >= 2.2
```
No other external packages required.
