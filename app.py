import random
from datetime import datetime, date, timedelta, timezone
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import firebase_admin
from firebase_admin import credentials, firestore

# ---------------------------------------------------------
# PAGE CONFIG & GLASSMORPHIC THEME
# ---------------------------------------------------------
st.set_page_config(
    page_title="Murli Quiz & 2026 Wrapped",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
  .stApp {
    background-color: #f2f2f7;
    background-image:
      radial-gradient(circle at 15% 10%, #dcd3ff 0%, transparent 40%),
      radial-gradient(circle at 85% 20%, #c4e0ff 0%, transparent 40%),
      radial-gradient(circle at 50% 80%, #ffd1e8 0%, transparent 40%);
    background-attachment: fixed;
  }
  .glass-box {
    background: rgba(255, 255, 255, 0.62);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border: 1px solid rgba(255, 255, 255, 0.85);
    border-radius: 22px;
    padding: 20px;
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.06);
    margin-bottom: 16px;
  }
  .kpi-card {
    background: rgba(255, 255, 255, 0.78);
    border: 1px solid rgba(255, 255, 255, 0.9);
    border-radius: 18px;
    padding: 14px;
    text-align: center;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.04);
  }
  .kpi-val {
    font-size: 26px;
    font-weight: 800;
    color: #007aff;
  }
  .kpi-lbl {
    font-size: 12px;
    font-weight: 600;
    color: #515154;
    text-transform: uppercase;
    letter-spacing: 0.4px;
  }
  .q-text {
    font-size: 18px;
    font-weight: 600;
    line-height: 1.6;
    color: #1d1d1f;
  }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# FIREBASE INITIALIZATION
# ---------------------------------------------------------
@st.cache_resource
def init_firebase():
    if not firebase_admin._apps:
        # On Streamlit Cloud: store your service account JSON fields in st.secrets["firebase"]
        # Locally: you can also use st.secrets or fall back to "serviceAccountKey.json"
        if "firebase" in st.secrets:
            cred = credentials.Certificate(dict(st.secrets["firebase"]))
        else:
            cred = credentials.Certificate("serviceAccountKey.json")
        firebase_admin.initialize_app(cred)
    return firestore.client()

try:
    db = init_firebase()
except Exception as e:
    st.error(
        "Firebase could not initialize. Add your `serviceAccountKey.json` locally "
        "or configure `[firebase]` in Streamlit Secrets. Details: " + str(e)
    )
    st.stop()

# ---------------------------------------------------------
# QUIZ DATA (29-12-2026)
# ---------------------------------------------------------
QUESTIONS = [
    {
        "q": "_________ வருவதால் பாவங்கள் நடைபெறுகின்றன அதனால் தேகி (ஆத்ம) அபிமானி ஆகுங்கள், இது _________ இதில் எவ்வளவு சேமிக்கிறீர்களோ அந்த அளவு 21 பிறவிகளுக்கு பலன் அடைவீர்கள்.",
        "correct": ["தேக அபிமானத்தில்", "ஈஸ்வரிய வங்கி."],
        "options": ["தேக அபிமானத்தில்", "ஈஸ்வரிய வங்கி.", "மாயையின் எண்ணத்தில்", "சிவபாபாவின் உண்டியல்.", "அகங்காரத்தில்", "தெய்வீகப் பெட்டகம்.", "கோபத்தில்", "ஞானப் பொக்கிஷம்."]
    },
    {
        "q": "சத்யுகத்தில் அனைவரின் கர்மமும் _________ ஆகி விடுகின்றது, இங்கே மனிதர்கள் செய்கின்ற கர்மம் _________ ஆகி விடுகின்றது.",
        "correct": ["அகர்மமாக (எதிர் விளைவு இல்லாததாக)", "விகர்மமாக (எதிர் விளைவு உள்ளவையாக)"],
        "options": ["அகர்மமாக (எதிர் விளைவு இல்லாததாக)", "விகர்மமாக (எதிர் விளைவு உள்ளவையாக)", "சுகர்மமாக", "பாவமாக", "புண்ணியமாக", "சாதாரணமாக", "தெய்வீகமாக", "துக்கமாக"]
    },
    {
        "q": "நீங்கள் _________ பிராமணர்கள், பாபாவின் அசலான குழந்தைகளாக இல்லை அல்லவா? அது போல் நீங்களும் _________ மூலம் பிராமணர் ஆகியிருக்கிறீர்கள்.",
        "correct": ["முகவம்சாவளி", "பிரம்மா"],
        "options": ["முகவம்சாவளி", "பிரம்மா", "சூரியவம்சாவளி", "தாதா", "குலவம்சாவளி", "சிவபாபா", "தேவவம்சாவளி", "சரஸ்வதி"]
    },
    {
        "q": "அந்தப் பண்டாக்கள் தீர்த்த யாத்திரையில் ஏமாற்றமடைய வைக்கின்றனர் நீங்கள் _________ , _________ ஆகிய சிவபாபாவின் குழந்தைகளும் பண்டாக்கள்.",
        "correct": ["ஆன்மிக வழிகாட்டிகள்.", "பாண்டவ சம்பிரதாயத்தினராகிய"],
        "options": ["ஆன்மிக வழிகாட்டிகள்.", "பாண்டவ சம்பிரதாயத்தினராகிய", "ஆன்மிக தூதர்கள்.", "பிராமண குலத்தினராகிய", "ராஜயோகிகள்.", "தேவதா வம்சத்தினராகிய", "சேவாதாரிகள்.", "சக்தி சேனையினராகிய"]
    },
    {
        "q": "பாபா புரிய வைத்துள்ளார் ஏழையின் _________ பணக்காரரின் _________ சமம்.",
        "correct": ["ஒரு பைசா,", "ஒரு ரூபாய்க்குச்"],
        "options": ["ஒரு பைசா,", "ஒரு ரூபாய்க்குச்", "ஒரு நாணயம்,", "நூறு ரூபாய்க்குச்", "ஒரு சோழி,", "ஒரு தங்கத்திற்குச்", "ஒரு துளி,", "ஒரு கடலுக்குச்"]
    },
    {
        "q": "பிரம்மா பாபா சொல்கிறார் எனக்கும் எப்போது சாட்சாத்காரம் ஆயிற்றோ அப்போது நான் _________ இருந்தேன், அங்கே எப்போதும் _________ இருக்கும்.",
        "correct": ["மலை மீது", "வசந்தகாலமாக"],
        "options": ["மலை மீது", "வசந்தகாலமாக", "மதுபனில்", "சுகதாமமாக", "ஆபு மலையில்", "சதோபிரதானமாக", "அறையில்", "மகிழ்ச்சியாக"]
    },
    {
        "q": "உண்மையான மனம் இருந்தால் _________ திருப்தியடைவார், நீங்கள் _________ (மெசஞ்சர்) குழந்தைகள்.",
        "correct": ["பிரபு", "தெய்வீக செய்தி அளிப்பவரின்"],
        "options": ["பிரபு", "தெய்வீக செய்தி அளிப்பவரின்", "பாபா", "ஞானக்கடலின்", "சிவபாபா", "பரமபிதாவின்", "தந்தை", "வழிகாட்டியின்"]
    },
    {
        "q": "உள்ளுக்குள் ஏதேனும் குறை இருக்குமானால் அதை வெளியேற்றி விட வேண்டும் _________ உள்ளவராக இருக்க வேண்டும், நேரம் கிடைக்கும் போதெல்லாம் _________ இருந்து வருமானத்தைச் சேமிக்க வேண்டும்.",
        "correct": ["உண்மையான மனம்", "நினைவு யாத்திரையில்"],
        "options": ["உண்மையான மனம்", "நினைவு யாத்திரையில்", "தூய்மையான உள்ளம்", "ஆத்ம அபிமானத்தில்", "இனிமையான சுபாவம்", "ராஜயோகத்தில்", "அமைதியான புத்தி", "சேவைக் களத்தில்"]
    },
    {
        "q": "_________ (கனெக்ஷன்) மூலம் தாக்கத்தை (கரண்டை) அனுபவம் செய்யும் எப்பொழுதும் மாயாஜீத் வெற்றியாளர் ஆகுக, _________ என்பவர் நல்ல மற்றும் தீய கர்மங்களைச் செய்பவர்களின் பிரபாவத்திலிருந்து விடுபட்டிருப்பவர்.",
        "correct": ["துண்டிக்கப்படாத தொடர்பு", "தபஸ்வி"],
        "options": ["துண்டிக்கப்படாத தொடர்பு", "தபஸ்வி", "தூய்மையான நினைவு", "கர்மயோகி", "சக்திசாலியான யோகம்", "ராஜயோகி", "நிலையான அன்பு", "சாட்சி சொரூபம்"]
    },
    {
        "q": "அசரீரி ஆவதென்பது _________ இந்திரம் ஆகும், _________ ஆவது தான் வயர்லெஸ் செட்டின் இயக்கம் (செட்டிங்) ஆகும்.",
        "correct": ["கம்பியற்ற (வயர்லெஸ் செட்)", "நிர்விகாரி"],
        "options": ["கம்பியற்ற (வயர்லெஸ் செட்)", "நிர்விகாரி", "சக்திவாய்ந்த", "ஆத்ம அபிமானி", "ஒளிமயமான", "விதேஹி", "தெய்வீக", "சம்பூரண"]
    }
]

# ---------------------------------------------------------
# HELPERS
# ---------------------------------------------------------
IST = timezone(timedelta(hours=5, minutes=30))

def format_time(total_sec: int) -> str:
    total_sec = int(total_sec or 0)
    if total_sec == 0:
        return "0s"
    hrs, rem = divmod(total_sec, 3600)
    mins, secs = divmod(rem, 60)
    parts = []
    if hrs > 0:
        parts.append(f"{hrs}h")
    if mins > 0 or hrs > 0:
        parts.append(f"{mins}m")
    parts.append(f"{secs}s")
    return " ".join(parts)

def format_display_name(raw: str) -> str:
    raw = raw.strip()
    if len(raw) <= 2:
        return raw.upper()
    return raw[0].upper() + raw[1:].lower()

@st.cache_data(ttl=120)
def fetch_range_df(start_dt: datetime, end_dt: datetime, include_short_names: bool = True) -> pd.DataFrame:
    docs = (
        db.collection("leaderboard")
        .where("timestamp", ">=", start_dt)
        .where("timestamp", "<=", end_dt)
        .stream()
    )
    rows = []
    for doc in docs:
        d = doc.to_dict()
        ts = d.get("timestamp")
        if not ts:
            continue
        if hasattr(ts, "astimezone"):
            ts_local = ts.astimezone(IST)
        else:
            ts_local = pd.to_datetime(ts, utc=True).astimezone(IST)

        raw_name = (d.get("name") or "").strip()
        lower = raw_name.lower()
        if not raw_name or lower in ("player", "testrun"):
            continue
        if not include_short_names and len(raw_name) <= 2:
            continue

        rows.append({
            "key": lower,
            "name": format_display_name(raw_name),
            "score": int(d.get("score") or 0),
            "duration": int(d.get("durationSeconds") or 0),
            "status": d.get("status", "started"),
            "timestamp": ts_local,
            "date": ts_local.date(),
            "month": ts_local.month,
            "month_name": ts_local.strftime("%B %Y"),
            "time_str": ts_local.strftime("%I:%M %p"),
        })

    if not rows:
        return pd.DataFrame()
    df = pd.DataFrame(rows).sort_values("timestamp", ascending=True).reset_index(drop=True)
    return df

def first_attempt_per_day(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    return df.sort_values("timestamp", ascending=True).drop_duplicates(subset=["key", "date"], keep="first")

# ---------------------------------------------------------
# HEADER & NAVIGATION TABS
# ---------------------------------------------------------
st.markdown("<h1 style='text-align:center; margin-bottom:4px;'>✨ Murli Quiz</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; color:#515154; margin-bottom:20px;'>Daily Practice • Live Activity • 2026 Year-End Wrapped</p>", unsafe_allow_html=True)

tab_quiz, tab_today, tab_prev_month, tab_wrapped = st.tabs([
    "🎮 Play Quiz",
    "📅 Today's Activity",
    "🏅 Previous Month Toppers",
    "✨ 2026 Year-End Wrapped (Jul–Dec)"
])

# ---------------------------------------------------------
# TAB 1: PLAY QUIZ
# ---------------------------------------------------------
with tab_quiz:
    if "quiz_started" not in st.session_state:
        st.session_state.quiz_started = False
        st.session_state.quiz_finished = False
        st.session_state.q_index = 0
        st.session_state.score = 0
        st.session_state.doc_id = None
        st.session_state.start_time = None
        st.session_state.shuffled_opts = {}
        st.session_state.last_feedback = None

    if not st.session_state.quiz_started:
        st.markdown('<div class="glass-box">', unsafe_allow_html=True)
        st.subheader("Welcome")
        st.write("Enter your name to start today's Murli quiz.")
        name_input = st.text_input("Your Name", placeholder="Enter your name")
        if st.button("Start Quiz", type="primary", use_container_width=True):
            clean = name_input.strip()
            if len(clean) < 1:
                st.warning("Please enter a valid name.")
            else:
                _, ref = db.collection("leaderboard").add({
                    "name": clean,
                    "score": 0,
                    "status": "started",
                    "timestamp": firestore.SERVER_TIMESTAMP,
                })
                st.session_state.player_name = clean
                st.session_state.doc_id = ref.id
                st.session_state.quiz_started = True
                st.session_state.quiz_finished = False
                st.session_state.q_index = 0
                st.session_state.score = 0
                st.session_state.start_time = datetime.now(IST)
                st.session_state.shuffled_opts = {}
                st.session_state.last_feedback = None
                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    elif st.session_state.quiz_finished:
        st.markdown('<div class="glass-box" style="text-align:center;">', unsafe_allow_html=True)
        st.balloons()
        st.subheader("Quiz Over!")
        st.markdown(f"<div style='font-size:48px; font-weight:800; color:#007aff;'>{st.session_state.score} / {len(QUESTIONS)}</div>", unsafe_allow_html=True)
        st.caption(f"Time taken: {format_time(st.session_state.get('total_sec', 0))}")
        if st.button("Play Again", type="primary", use_container_width=True):
            st.session_state.quiz_started = False
            st.session_state.quiz_finished = False
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    else:
        idx = st.session_state.q_index
        q_data = QUESTIONS[idx]

        st.progress(idx / len(QUESTIONS), text=f"Question {idx + 1} / {len(QUESTIONS)}  •  Score: {st.session_state.score}")

        if idx not in st.session_state.shuffled_opts:
            opts = list(q_data["options"])
            random.shuffle(opts)
            st.session_state.shuffled_opts[idx] = opts

        st.markdown(f'<div class="glass-box"><div class="q-text">{q_data["q"]}</div></div>', unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            ans1 = st.selectbox("Blank 1", ["-- Choose --"] + st.session_state.shuffled_opts[idx], key=f"b1_{idx}")
        with col2:
            ans2 = st.selectbox("Blank 2", ["-- Choose --"] + st.session_state.shuffled_opts[idx], key=f"b2_{idx}")

        if st.session_state.last_feedback:
            kind, msg = st.session_state.last_feedback
            if kind == "success":
                st.success(msg)
            else:
                st.error(msg)

        if st.button("Submit Answer", type="primary", use_container_width=True):
            if ans1 == "-- Choose --" or ans2 == "-- Choose --":
                st.warning("Please select answers for both blanks.")
            else:
                is_correct = (ans1 == q_data["correct"][0] and ans2 == q_data["correct"][1])
                if is_correct:
                    st.session_state.score += 1
                    db.collection("leaderboard").document(st.session_state.doc_id).update({
                        "score": st.session_state.score
                    })
                    st.session_state.last_feedback = ("success", f"Correct! +1 point ({q_data['correct'][0]} / {q_data['correct'][1]})")
                else:
                    st.session_state.last_feedback = ("error", f"Not quite. Correct: {q_data['correct'][0]}  |  {q_data['correct'][1]}")

                if idx + 1 >= len(QUESTIONS):
                    total_sec = int((datetime.now(IST) - st.session_state.start_time).total_seconds())
                    st.session_state.total_sec = total_sec
                    mins, secs = divmod(total_sec, 60)
                    db.collection("leaderboard").document(st.session_state.doc_id).update({
                        "status": "completed",
                        "durationSeconds": total_sec,
                        "timeTaken": f"{mins}m {secs}s",
                    })
                    st.session_state.quiz_finished = True
                    st.cache_data.clear()
                else:
                    st.session_state.q_index += 1
                st.rerun()

# ---------------------------------------------------------
# TAB 2: TODAY'S ACTIVITY
# ---------------------------------------------------------
with tab_today:
    now_ist = datetime.now(IST)
    start_today = now_ist.replace(hour=0, minute=0, second=0, microsecond=0)
    end_today = now_ist.replace(hour=23, minute=59, second=59, microsecond=999999)

    df_today = fetch_range_df(start_today, end_today, include_short_names=True)
    if df_today.empty:
        st.info("No quiz attempts recorded yet today.")
    else:
        df_disp = df_today.sort_values(["score", "duration"], ascending=[False, True]).head(15).copy()
        df_disp["Time Taken"] = df_disp["duration"].apply(format_time)
        df_disp["Status"] = df_disp["status"].map({"completed": "Finished"}).fillna("Incomplete")
        st.dataframe(
            df_disp[["name", "score", "Status", "Time Taken", "time_str"]].rename(
                columns={"name": "Player", "score": "Score", "time_str": "Attempt Time"}
            ),
            use_container_width=True,
            hide_index=True,
        )

# ---------------------------------------------------------
# TAB 3: PREVIOUS MONTH TOPPERS
# ---------------------------------------------------------
with tab_prev_month:
    now_ist = datetime.now(IST)
    first_this_month = now_ist.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    end_prev = first_this_month - timedelta(microseconds=1)
    start_prev = end_prev.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    df_prev_raw = fetch_range_df(start_prev, end_prev, include_short_names=False)
    df_prev = first_attempt_per_day(df_prev_raw)

    st.subheader(f"Top 5 — {start_prev.strftime('%B %Y')}")
    if df_prev.empty:
        st.info(f"No toppers found for {start_prev.strftime('%B %Y')}.")
    else:
        summary = (
            df_prev.groupby(["key", "name"], as_index=False)
            .agg(score=("score", "sum"), duration=("duration", "sum"), days=("date", "nunique"))
            .sort_values(["score", "duration"], ascending=[False, True])
            .head(5)
        )
        summary["Rank"] = [f"🥇 1" if i == 0 else f"🥈 2" if i == 1 else f"🥉 3" if i == 2 else f"#{i+1}" for i in range(len(summary))]
        summary["Total Time"] = summary["duration"].apply(format_time)
        st.dataframe(
            summary[["Rank", "name", "score", "days", "Total Time"]].rename(
                columns={"name": "Player", "score": "Points", "days": "Days"}
            ),
            use_container_width=True,
            hide_index=True,
        )

# ---------------------------------------------------------
# TAB 4: 2026 YEAR-END WRAPPED (JUL 1 – DEC 31, 2026)
# ---------------------------------------------------------
with tab_wrapped:
    st.subheader("✨ 2026 Year-End Wrapped (July 1 – December 31, 2026)")

    start_2026 = datetime(2026, 7, 1, 0, 0, 0, tzinfo=IST)
    end_2026 = datetime(2026, 12, 31, 23, 59, 59, 999999, tzinfo=IST)

    df_raw = fetch_range_df(start_2026, end_2026, include_short_names=True)
    df_first = first_attempt_per_day(df_raw)

    if df_first.empty:
        st.info("No records found between July 1 and December 31, 2026.")
    else:
        # Aggregate full leaderboard (includes 1-letter & 2-letter names)
        lb = (
            df_first.groupby(["key", "name"], as_index=False)
            .agg(score=("score", "sum"), duration=("duration", "sum"), days=("date", "nunique"))
            .sort_values(["score", "duration"], ascending=[False, True])
            .reset_index(drop=True)
        )
        lb["Rank"] = lb.index + 1
        lb["Total Time"] = lb["duration"].apply(format_time)

        # Top row: Full Leaderboard Table + Modern Player Dropdown side-by-side
        left_col, right_col = st.columns([1.45, 1])

        with left_col:
            st.markdown("##### 🏆 Full Leaderboard (All Players)")
            lb_display = lb[["Rank", "name", "days", "score", "Total Time"]].rename(
                columns={"name": "Player", "days": "Days", "score": "Score"}
            )
            st.dataframe(lb_display, use_container_width=True, hide_index=True, height=310)

        with right_col:
            st.markdown("##### 🎯 Customize Your View")
            sorted_players = lb.sort_values("name")
            options = ["-- Select a Player --"] + [
                f"{row['name']}  ({row['score']} pts • {row['Total Time']})"
                for _, row in sorted_players.iterrows()
            ]
            label_to_key = {
                f"{row['name']}  ({row['score']} pts • {row['Total Time']})": row["key"]
                for _, row in sorted_players.iterrows()
            }
            selected_label = st.selectbox(
                "Choose any player (including 1- & 2-letter names)",
                options=options,
                index=0,
            )
            st.caption("Select a player above to reveal their personal monthly trend, accuracy doughnut, and daily score vs. time charts below.")

        # Monthly Toppers Table (Jul – Dec 2026)
        st.markdown("##### 📅 Monthly Toppers (July – December 2026)")
        month_rows = []
        for m in [7, 8, 9, 10, 11, 12]:
            m_label = datetime(2026, m, 1).strftime("%B 2026")
            sub = df_first[df_first["month"] == m]
            if sub.empty:
                month_rows.append({"Month": m_label, "Top Scorer": "—", "Days": "—", "Score": "—", "Time Spent": "—"})
            else:
                agg = (
                    sub.groupby(["key", "name"], as_index=False)
                    .agg(score=("score", "sum"), duration=("duration", "sum"), days=("date", "nunique"))
                    .sort_values(["score", "duration"], ascending=[False, True])
                    .iloc[0]
                )
                month_rows.append({
                    "Month": m_label,
                    "Top Scorer": f"👑 {agg['name']}",
                    "Days": int(agg["days"]),
                    "Score": f"{int(agg['score'])} pts",
                    "Time Spent": format_time(agg["duration"]),
                })
        st.dataframe(pd.DataFrame(month_rows), use_container_width=True, hide_index=True)

        # Dynamic Player Spotlight & Interactive Plotly Charts (shown ONLY after selection)
        st.divider()
        if selected_label == "-- Select a Player --":
            st.info("👆 Select a player from the dropdown above to view their personalized charts and stats.")
        else:
            p_key = label_to_key[selected_label]
            p_row = lb[lb["key"] == p_key].iloc[0]
            p_df = df_first[df_first["key"] == p_key].sort_values("timestamp").copy()

            max_possible = int(p_row["days"]) * len(QUESTIONS)
            missed = max(0, max_possible - int(p_row["score"]))
            accuracy = round((p_row["score"] / max_possible) * 100) if max_possible > 0 else 0
            avg_score = round(p_row["score"] / p_row["days"], 1) if p_row["days"] > 0 else 0.0

            st.markdown(f"<h3 style='text-align:center; margin-bottom:2px;'>{p_row['name']}</h3>", unsafe_allow_html=True)
            st.markdown(
                f"<p style='text-align:center; color:#515154;'>Rank #{int(p_row['Rank'])} of {len(lb)}  •  {accuracy}% Overall Accuracy</p>",
                unsafe_allow_html=True,
            )

            k1, k2, k3, k4 = st.columns(4)
            k1.markdown(f'<div class="kpi-card"><div class="kpi-val">{int(p_row["score"])}</div><div class="kpi-lbl">Total Points</div></div>', unsafe_allow_html=True)
            k2.markdown(f'<div class="kpi-card"><div class="kpi-val">{p_row["Total Time"]}</div><div class="kpi-lbl">Total Time</div></div>', unsafe_allow_html=True)
            k3.markdown(f'<div class="kpi-card"><div class="kpi-val">{int(p_row["days"])}</div><div class="kpi-lbl">Days Played</div></div>', unsafe_allow_html=True)
            k4.markdown(f'<div class="kpi-card"><div class="kpi-val">{avg_score}</div><div class="kpi-lbl">Avg / Day</div></div>', unsafe_allow_html=True)

            st.write("")
            c1, c2 = st.columns([1.4, 1])

            with c1:
                month_labels = ["Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
                month_scores = [int(p_df[p_df["month"] == m]["score"].sum()) for m in [7, 8, 9, 10, 11, 12]]
                fig_month = px.area(
                    x=month_labels,
                    y=month_scores,
                    markers=True,
                    labels={"x": "Month", "y": "Points"},
                    title="Monthly Score Trend (Jul–Dec 2026)",
                )
                fig_month.update_traces(line_color="#007aff", fillcolor="rgba(0,122,255,0.18)")
                fig_month.update_layout(height=320, margin=dict(l=20, r=20, t=45, b=20), paper_bgcolor="rgba(255,255,255,0.65)", plot_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig_month, use_container_width=True)

            with c2:
                fig_acc = go.Figure(data=[go.Pie(
                    labels=["Correct Points", "Missed"],
                    values=[int(p_row["score"]), missed],
                    hole=0.62,
                    marker_colors=["#34c759", "#e5e5ea"],
                )])
                fig_acc.update_layout(
                    title=f"Accuracy Breakdown ({accuracy}%)",
                    height=320,
                    margin=dict(l=20, r=20, t=45, b=20),
                    paper_bgcolor="rgba(255,255,255,0.65)",
                    legend=dict(orientation="h", yanchor="bottom", y=-0.15, xanchor="center", x=0.5),
                )
                st.plotly_chart(fig_acc, use_container_width=True)

            # Daily Score vs Minutes Dual-Axis Chart
            recent_df = p_df.tail(25).copy()
            recent_df["Date"] = recent_df["timestamp"].dt.strftime("%b %d")
            recent_df["Minutes"] = (recent_df["duration"] / 60).round(2)

            fig_daily = go.Figure()
            fig_daily.add_trace(go.Bar(
                x=recent_df["Date"],
                y=recent_df["score"],
                name="Score (pts)",
                marker_color="#5856d6",
                yaxis="y",
            ))
            fig_daily.add_trace(go.Scatter(
                x=recent_df["Date"],
                y=recent_df["Minutes"],
                name="Time (mins)",
                mode="lines+markers",
                line=dict(color="#ff2d55", width=2.5),
                yaxis="y2",
            ))
            fig_daily.update_layout(
                title="Daily Performance: Score vs. Minutes Spent",
                height=340,
                hovermode="x unified",
                paper_bgcolor="rgba(255,255,255,0.65)",
                plot_bgcolor="rgba(0,0,0,0)",
                yaxis=dict(title="Points", rangemode="tozero"),
                yaxis2=dict(title="Minutes", overlaying="y", side="right", rangemode="tozero", showgrid=False),
                legend=dict(orientation="h", yanchor="bottom", y=-0.22, xanchor="center", x=0.5),
                margin=dict(l=40, r=40, t=50, b=40),
            )
            st.plotly_chart(fig_daily, use_container_width=True)
