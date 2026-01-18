import streamlit as st
from datetime import date, timedelta
import pandas as pd
import json
import os

# =========================
# PAGE CONFIG
# =========================
st.set_page_config(
    page_title="MENTOR – AI Routine Coach",
    page_icon="🧠",
    layout="wide"
)

# =========================
# CUSTOM CSS
# =========================
st.markdown("""
<style>
.main-title {font-size: 42px; font-weight: 800; color: #00E5FF;}
.sub-title {font-size: 18px; color: #B0BEC5;}
.card {
    background-color: #161B22;
    padding: 20px;
    border-radius: 16px;
}
.metric {font-size: 28px; font-weight: 700; color: #4CAF50;}
</style>
""", unsafe_allow_html=True)

# =========================
# HEADER
# =========================
st.markdown('<div class="main-title">MENTOR 🧠</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Build discipline. Track progress. Win daily.</div>', unsafe_allow_html=True)
st.divider()

# =========================
# LOAD CONFIG
# =========================
config = {}
if os.path.exists("config.json"):
    with open("config.json") as f:
        config = json.load(f)

# =========================
# SIDEBAR – SETUP
# =========================
st.sidebar.header("⚙️ Challenge Setup")

challenge_type = st.sidebar.selectbox(
    "Challenge Duration",
    ["7 Days", "30 Days", "90 Days", "1 Year"],
    index=["7 Days", "30 Days", "90 Days", "1 Year"].index(
        config.get("challenge_type", "30 Days")
    )
)

challenge_days = {"7 Days": 7, "30 Days": 30, "90 Days": 90, "1 Year": 365}[challenge_type]

activities = st.sidebar.multiselect(
    "Select Activities",
    ["Study", "Workout", "Yoga", "Reading", "Coding"],
    default=list(config.get("routine", {}).keys())
)

routine = {}
for act in activities:
    routine[act] = st.sidebar.number_input(
        f"Daily target for {act}",
        min_value=0.0,
        step=0.5,
        value=float(config.get("routine", {}).get(act, 0))
    )

if st.sidebar.button("💾 Save Routine"):
    with open("config.json", "w") as f:
        json.dump({"routine": routine, "challenge_type": challenge_type}, f)
    st.sidebar.success("Routine saved safely!")

# =========================
# DASHBOARD METRICS
# =========================
def calculate_streak(df):
    dates = sorted(pd.to_datetime(df["date"]))
    streak = 1
    for i in range(len(dates) - 1, 0, -1):
        if (dates[i] - dates[i - 1]).days == 1:
            streak += 1
        else:
            break
    return streak

col1, col2, col3 = st.columns(3)

progress_exists = os.path.exists("progress.csv")
streak = 0

if progress_exists:
    df_temp = pd.read_csv("progress.csv")
    if not df_temp.empty:
        streak = calculate_streak(df_temp)

with col1:
    st.markdown(f'<div class="card">📆 Days<br><div class="metric">{challenge_days}</div></div>', unsafe_allow_html=True)

with col2:
    st.markdown(f'<div class="card">🎯 Activities<br><div class="metric">{len(routine)}</div></div>', unsafe_allow_html=True)

with col3:
    st.markdown(f'<div class="card">🔥 Streak<br><div class="metric">{streak}</div></div>', unsafe_allow_html=True)

st.divider()

# =========================
# DAILY LOG
# =========================
st.subheader("📝 Log Today’s Progress")

today = str(date.today())
daily_log = {"date": today}

for act, target in routine.items():
    val = st.number_input(
        f"{act} completed today (Target: {target})",
        min_value=0.0,
        max_value=target,
        step=0.5
    )
    daily_log[act] = val

if st.button("✅ Submit Progress"):
    if os.path.exists("progress.csv"):
        df = pd.read_csv("progress.csv")
        if today in df["date"].values:
            st.error("⚠️ Today’s progress already submitted!")
            st.stop()
    else:
        df = pd.DataFrame()

    df = pd.concat([df, pd.DataFrame([daily_log])], ignore_index=True)
    df.to_csv("progress.csv", index=False)
    st.success("Progress saved successfully!")

# =========================
# ANALYTICS
# =========================
completion = 0
st.divider()
st.subheader("📊 Performance Analytics")

if os.path.exists("progress.csv"):
    df = pd.read_csv("progress.csv")

    total_done = df[list(routine.keys())].sum().sum()
    total_goal = sum(routine.values()) * len(df)
    completion = round((total_done / total_goal) * 100, 2) if total_goal else 0

    st.metric("Overall Consistency (%)", completion)
    st.line_chart(df.set_index("date")[routine.keys()])

# =========================
# AI FEEDBACK (SMART)
# =========================
st.divider()
st.subheader("🤖 MENTOR Feedback")

missed_days = 0
if progress_exists:
    dates = pd.to_datetime(df["date"])
    full_range = pd.date_range(dates.min(), dates.max())
    missed_days = len(full_range.difference(dates))

if completion >= 85 and streak >= 5:
    st.success("🔥 Elite discipline! You’re building unstoppable momentum.")
elif completion >= 60:
    st.info("💪 Solid consistency. Increase intensity on weakest habit.")
elif completion > 0:
    st.warning("⚠️ Inconsistent progress. Lock ONE habit first.")
else:
    st.error("🚨 No action yet. Start today — motivation follows action.")

if missed_days > 0:
    st.warning(f"⏸ You missed {missed_days} day(s). Consistency > intensity.")
