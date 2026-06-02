import streamlit as st
import json
import os
from datetime import date, timedelta
import calendar

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(page_title="My Routine Tracker", page_icon="🌿", layout="centered")

# ── Styling ───────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600&display=swap');

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }

.main { background-color: #fdf6ed; }

.stApp { background-color: #fdf6ed; }

div[data-testid="stMetricValue"] { font-size: 28px !important; color: #c07a5a !important; font-weight: 700; }
div[data-testid="stMetricLabel"] { font-size: 11px !important; color: #9a7a60 !important; text-transform: uppercase; letter-spacing: 0.06em; }

.task-card {
    background: white;
    border-radius: 12px;
    padding: 14px 16px;
    margin-bottom: 8px;
    border: 1px solid #e8c4b0;
}
.cat-header {
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #9a7a60;
    margin: 18px 0 8px 0;
}
.big-title {
    font-size: 32px;
    font-weight: 700;
    color: #c07a5a;
    margin-bottom: 2px;
}
.sub-title {
    font-size: 12px;
    color: #9a7a60;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-bottom: 20px;
}
.progress-label {
    font-size: 13px;
    color: #9a7a60;
}
.streak-card {
    background: white;
    border-radius: 12px;
    padding: 14px;
    border: 1px solid #e8c4b0;
    text-align: center;
}
.section-header {
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    color: #9a7a60;
    margin-bottom: 10px;
    margin-top: 4px;
}
.month-cell {
    border-radius: 8px;
    padding: 10px 6px;
    text-align: center;
    color: white;
    font-weight: 700;
}
</style>
""", unsafe_allow_html=True)

# ── Tasks ─────────────────────────────────────────────────────────────────────
TASKS = [
    ("bed",         "🛏️",  "Make bed",            "Morning"),
    ("water_am",    "💧",  "Morning water",        "Morning"),
    ("walk",        "🏃‍♀️", "Walk / Run",           "Morning"),
    ("workout",     "💪",  "Workout",              "Morning"),
    ("skincare_am", "✨",  "Morning skincare",     "Morning"),
    ("hair",        "🌸",  "Hair care",            "Morning"),
    ("breakfast",   "🍳",  "Healthy breakfast",    "Meals & Hydration"),
    ("lunch",       "🍱",  "Healthy lunch",        "Meals & Hydration"),
    ("snack",       "🍠",  "Closing snack (IF)",   "Meals & Hydration"),
    ("water_2l",    "🫗",  "2L water goal",        "Meals & Hydration"),
    ("fyp",         "📝",  "FYP",                  "Study"),
    ("assignment",  "📋",  "Assignment",           "Study"),
    ("revision",    "📚",  "Revision / Study",     "Study"),
    ("skincare_pm", "🌙",  "Evening skincare",     "Evening"),
    ("sleep",       "😴",  "Sleep by 11 PM",       "Evening"),
]
CATS = ["Morning", "Meals & Hydration", "Study", "Evening"]
TASK_IDS = [t[0] for t in TASKS]

# ── Data helpers ──────────────────────────────────────────────────────────────
DATA_FILE = "routine_data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {}

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

def get_day(data, d: date):
    return data.get(str(d), {})

def set_day(data, d: date, day_data):
    data[str(d)] = day_data
    save_data(data)

def completion_pct(day_data):
    if not day_data:
        return 0
    done = sum(1 for t in TASK_IDS if day_data.get(t))
    return round((done / len(TASKS)) * 100)

def get_color(p):
    if p == 0:   return "#e8e4e0"
    if p < 40:   return "#f5d5b8"
    if p < 70:   return "#e8c4b0"
    if p < 100:  return "#c07a5a"
    return "#4a9c5d"

def get_streak(data):
    streak = 0
    d = date.today()
    for _ in range(365):
        if completion_pct(get_day(data, d)) >= 80:
            streak += 1
            d -= timedelta(days=1)
        else:
            break
    return streak

# ── Load data ─────────────────────────────────────────────────────────────────
if "data" not in st.session_state:
    st.session_state.data = load_data()

data = st.session_state.data
today = date.today()

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown('<div class="big-title">🌿 My Routine Tracker</div>', unsafe_allow_html=True)
st.markdown(f'<div class="sub-title">{today.strftime("%A, %d %B %Y")}</div>', unsafe_allow_html=True)

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(["📋 Today", "📅 Weekly", "🗓️ Monthly", "📊 Yearly"])

# ════════════════════════════════════════════════════════════════════════════════
# TODAY
# ════════════════════════════════════════════════════════════════════════════════
with tab1:
    today_data = get_day(data, today)
    done_count = sum(1 for t in TASK_IDS if today_data.get(t))
    pct = completion_pct(today_data)

    # Progress bar
    if pct == 100:
        msg = "🎉 Perfect day! You did everything!"
        bar_color = "#4a9c5d"
    elif pct >= 80:
        msg = "Almost there, keep going!"
        bar_color = "#c07a5a"
    elif pct >= 50:
        msg = "Good progress today!"
        bar_color = "#c07a5a"
    elif pct > 0:
        msg = "You've started — keep it up!"
        bar_color = "#c07a5a"
    else:
        msg = "Tick your first task to start!"
        bar_color = "#e8c4b0"

    col1, col2, col3 = st.columns(3)
    col1.metric("Completed", f"{done_count} / {len(TASKS)}")
    col2.metric("Progress", f"{pct}%")
    col3.metric("Streak 🔥", f"{get_streak(data)} days")

    st.progress(pct / 100)
    st.caption(msg)
    st.divider()

    # Tasks by category
    for cat in CATS:
        cat_tasks = [(tid, emoji, label) for tid, emoji, label, c in TASKS if c == cat]
        cat_done = sum(1 for tid, _, _ in cat_tasks if today_data.get(tid))

        st.markdown(f'<div class="cat-header">{cat} &nbsp; {cat_done}/{len(cat_tasks)}</div>', unsafe_allow_html=True)

        for tid, emoji, label in cat_tasks:
            checked = bool(today_data.get(tid))
            new_val = st.checkbox(
                f"{emoji} {label}",
                value=checked,
                key=f"task_{tid}_{today}"
            )
            if new_val != checked:
                today_data[tid] = new_val
                set_day(data, today, today_data)
                st.session_state.data = data
                st.rerun()

# ════════════════════════════════════════════════════════════════════════════════
# WEEKLY
# ════════════════════════════════════════════════════════════════════════════════
with tab2:
    st.markdown('<div class="section-header">Last 7 days</div>', unsafe_allow_html=True)

    last7 = [today - timedelta(days=i) for i in range(6, -1, -1)]
    pcts7 = [completion_pct(get_day(data, d)) for d in last7]
    week_avg = round(sum(pcts7) / 7)
    streak = get_streak(data)

    c1, c2, c3 = st.columns(3)
    c1.metric("Week average", f"{week_avg}%")
    c2.metric("Streak 🔥", f"{streak} days")
    c3.metric("Best day", f"{max(pcts7)}%")

    st.divider()

    # 7 day circles (as colored columns)
    st.markdown('<div class="section-header">Daily completion</div>', unsafe_allow_html=True)
    cols = st.columns(7)
    for i, (d, p) in enumerate(zip(last7, pcts7)):
        with cols[i]:
            is_today = d == today
            label = "**Today**" if is_today else d.strftime("%a")
            color = get_color(p)
            st.markdown(
                f'<div style="background:{color};border-radius:50%;width:44px;height:44px;'
                f'display:flex;align-items:center;justify-content:center;margin:0 auto;'
                f'border:{"2px solid #c07a5a" if is_today else "none"}">'
                f'<span style="color:{"white" if p>0 else "#9a7a60"};font-size:10px;font-weight:700">{p}%</span></div>',
                unsafe_allow_html=True
            )
            st.markdown(f"<div style='text-align:center;font-size:10px;margin-top:4px;color:#9a7a60'>{d.strftime('%a')}<br>{d.day}</div>", unsafe_allow_html=True)

    st.divider()

    # Per-task bars
    st.markdown('<div class="section-header">Task completion this week</div>', unsafe_allow_html=True)
    for tid, emoji, label, _ in TASKS:
        n = sum(1 for d in last7 if get_day(data, d).get(tid))
        tp = round((n / 7) * 100)
        col_a, col_b = st.columns([4, 1])
        col_a.markdown(f"{emoji} {label}")
        col_b.markdown(f"<div style='text-align:right;color:#c07a5a;font-weight:600;font-size:12px'>{n}/7</div>", unsafe_allow_html=True)
        st.progress(tp / 100)

# ════════════════════════════════════════════════════════════════════════════════
# MONTHLY
# ════════════════════════════════════════════════════════════════════════════════
with tab3:
    col_prev, col_mid, col_next = st.columns([1, 3, 1])
    with col_prev:
        if st.button("‹ Prev"):
            if "month_offset" not in st.session_state:
                st.session_state.month_offset = 0
            st.session_state.month_offset += 1
    with col_next:
        if st.button("Next ›"):
            if "month_offset" not in st.session_state:
                st.session_state.month_offset = 0
            st.session_state.month_offset = max(0, st.session_state.get("month_offset", 0) - 1)

    offset = st.session_state.get("month_offset", 0)
    ref_date = date(today.year, today.month, 1)
    for _ in range(offset):
        ref_date = (ref_date - timedelta(days=1)).replace(day=1)

    year_m, month_m = ref_date.year, ref_date.month
    with col_mid:
        st.markdown(f"<h3 style='text-align:center;color:#c07a5a;margin:0'>{ref_date.strftime('%B %Y')}</h3>", unsafe_allow_html=True)

    dim = calendar.monthrange(year_m, month_m)[1]
    first_wd = calendar.monthrange(year_m, month_m)[0]  # Monday=0

    month_days_data = []
    for d in range(1, dim + 1):
        dd = date(year_m, month_m, d)
        p = completion_pct(get_day(data, dd))
        month_days_data.append((d, p))

    tracked_m = [p for _, p in month_days_data if p > 0]
    avg_m = round(sum(tracked_m) / len(tracked_m)) if tracked_m else 0
    perfect_m = sum(1 for _, p in month_days_data if p == 100)

    c1, c2, c3 = st.columns(3)
    c1.metric("Avg completion", f"{avg_m}%")
    c2.metric("Days tracked", len(tracked_m))
    c3.metric("Perfect days ⭐", perfect_m)

    st.divider()
    st.markdown('<div class="section-header">Calendar</div>', unsafe_allow_html=True)

    # Weekday headers (Mon-Sun)
    week_headers = st.columns(7)
    for i, wd in enumerate(["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]):
        week_headers[i].markdown(f"<div style='text-align:center;font-size:10px;font-weight:700;color:#9a7a60'>{wd}</div>", unsafe_allow_html=True)

    # Build calendar grid
    # first_wd is 0=Mon in Python's calendar
    cells = [""] * first_wd + [str(d) for d in range(1, dim + 1)]
    while len(cells) % 7 != 0:
        cells.append("")

    for week_start in range(0, len(cells), 7):
        week = cells[week_start:week_start + 7]
        cols_w = st.columns(7)
        for i, cell in enumerate(week):
            with cols_w[i]:
                if cell == "":
                    st.markdown("<div style='height:44px'></div>", unsafe_allow_html=True)
                else:
                    d_num = int(cell)
                    dd = date(year_m, month_m, d_num)
                    p = completion_pct(get_day(data, dd))
                    color = get_color(p)
                    is_today = dd == today
                    border = "border:2px solid #c07a5a;" if is_today else ""
                    txt_color = "white" if p > 0 else "#9a7a60"
                    st.markdown(
                        f'<div style="background:{color};border-radius:8px;{border}'
                        f'height:44px;display:flex;align-items:center;justify-content:center;margin:1px">'
                        f'<span style="color:{txt_color};font-size:11px;font-weight:700">{d_num}</span></div>',
                        unsafe_allow_html=True
                    )

    # Legend
    st.markdown("<br>", unsafe_allow_html=True)
    leg_cols = st.columns(5)
    for col, (color, label) in zip(leg_cols, [
        ("#e8e4e0","No data"), ("#f5d5b8","1–39%"),
        ("#e8c4b0","40–69%"), ("#c07a5a","70–99%"), ("#4a9c5d","100%")
    ]):
        col.markdown(
            f'<div style="display:flex;align-items:center;gap:4px;font-size:9px;color:#9a7a60">'
            f'<div style="width:12px;height:12px;border-radius:3px;background:{color}"></div>{label}</div>',
            unsafe_allow_html=True
        )

# ════════════════════════════════════════════════════════════════════════════════
# YEARLY
# ════════════════════════════════════════════════════════════════════════════════
with tab4:
    year_y = today.year
    month_names = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]

    months_summary = []
    for m in range(1, 13):
        dim_y = calendar.monthrange(year_y, m)[1]
        days_pcts = [completion_pct(get_day(data, date(year_y, m, d))) for d in range(1, dim_y + 1)]
        tracked_y = [p for p in days_pcts if p > 0]
        avg_y = round(sum(tracked_y) / len(tracked_y)) if tracked_y else 0
        perfect_y = sum(1 for p in days_pcts if p == 100)
        months_summary.append({
            "name": month_names[m - 1], "avg": avg_y,
            "tracked": len(tracked_y), "total": dim_y, "perfect": perfect_y
        })

    all_tracked = sum(m["tracked"] for m in months_summary)
    all_perfect = sum(m["perfect"] for m in months_summary)
    with_data = [m for m in months_summary if m["tracked"] > 0]
    yr_avg = round(sum(m["avg"] for m in with_data) / len(with_data)) if with_data else 0

    c1, c2, c3 = st.columns(3)
    c1.metric("Year average", f"{yr_avg}%")
    c2.metric("Days tracked", all_tracked)
    c3.metric("Perfect days ⭐", all_perfect)

    st.divider()
    st.markdown(f'<div class="section-header">{year_y} — Month by month</div>', unsafe_allow_html=True)

    for row_start in range(0, 12, 4):
        cols_m = st.columns(4)
        for i, col in enumerate(cols_m):
            m = months_summary[row_start + i]
            color = get_color(m["avg"]) if m["tracked"] > 0 else "#e8e4e0"
            txt_c = "white" if m["tracked"] > 0 else "#9a7a60"
            val = f"{m['avg']}%" if m["avg"] > 0 else "—"
            col.markdown(
                f'<div style="background:{color};border-radius:10px;padding:12px 8px;text-align:center;margin-bottom:8px">'
                f'<div style="font-size:11px;font-weight:700;color:{txt_c}">{m["name"]}</div>'
                f'<div style="font-size:22px;font-weight:700;color:{txt_c}">{val}</div>'
                f'<div style="font-size:9px;color:{"rgba(255,255,255,0.8)" if m["tracked"]>0 else "#9a7a60"}">'
                f'{m["tracked"]}/{m["total"]} days</div>'
                f'{"<div style=font-size:9px;color:rgba(255,255,255,0.9)>⭐ "+str(m["perfect"])+" perfect</div>" if m["perfect"]>0 else ""}'
                f'</div>',
                unsafe_allow_html=True
            )

    st.divider()
    st.markdown('<div class="section-header">Best habits this year</div>', unsafe_allow_html=True)

    year_keys = [k for k in data if k.startswith(str(year_y))]
    for tid, emoji, label, _ in TASKS:
        n = sum(1 for k in year_keys if data[k].get(tid))
        tp = round((n / len(year_keys)) * 100) if year_keys else 0
        col_a, col_b = st.columns([4, 1])
        col_a.markdown(f"{emoji} {label}")
        col_b.markdown(f"<div style='text-align:right;color:#c07a5a;font-weight:600;font-size:12px'>{tp}%</div>", unsafe_allow_html=True)
        st.progress(tp / 100)
