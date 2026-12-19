import os
import sqlite3
from datetime import datetime, timedelta

import pandas as pd
import plotly.express as px
import streamlit as st

# Optional packages: openai and streamlit-mic-recorder
try:
    from openai import OpenAI
except Exception:
    OpenAI = None

try:
    from streamlit_mic_recorder import speech_to_text
except Exception:
    speech_to_text = None


# ============================================================
# AquaSmart AI | Smart Multi-Pond Farm Management
# ============================================================

st.set_page_config(
    page_title="AquaSmart AI",
    page_icon="🐟",
    layout="wide",
    initial_sidebar_state="expanded",
)

DB_PATH = os.getenv("AQUASMART_DB", "aquasmart.db")
NOW = datetime.now

TEXT = {
    "ar": {
        "dashboard": "لوحة التحكم", "ponds": "إدارة الأحواض",
        "monitoring": "مراقبة المياه", "analysis": "تحليل المياه",
        "assistant": "المساعد الذكي", "feeding": "التغذية الذكية",
        "alerts": "التنبيهات", "reports": "التقارير",
        "settings": "الإعدادات", "navigation": "التنقل بين الصفحات", "overview": "نظرة عامة على المزرعة",
        "pond_count": "عدد الأحواض", "reading_count": "عدد القراءات",
        "alert_count": "أحواض تحتاج مراجعة", "healthy": "أحواض دون تنبيه",
        "latest": "أحدث القراءات", "trend": "اتجاه جودة المياه",
        "add_pond": "إضافة حوض", "edit_pond": "تعديل الحوض",
        "delete_pond": "حذف الحوض", "pond_name": "اسم الحوض",
        "species": "نوع الأسماك", "fish_count": "عدد الأسماك",
        "area": "مساحة الحوض (م²)", "notes": "ملاحظات",
        "save": "حفظ", "update": "تحديث", "cancel": "إلغاء",
        "choose_pond": "اختاري الحوض", "all_ponds": "كل الأحواض",
        "temperature": "درجة الحرارة", "ph": "الرقم الهيدروجيني pH",
        "oxygen": "الأكسجين الذائب", "turbidity": "العكارة",
        "add_reading": "إضافة قراءة", "manual": "يدوية",
        "demo": "إضافة قراءة تجريبية", "history": "سجل القراءات",
        "date": "التاريخ والوقت", "source": "المصدر",
        "status": "الحالة", "normal": "ضمن الحدود الأولية",
        "warning": "تحتاج مراجعة", "no_data": "لا توجد بيانات حتى الآن",
        "no_ponds": "لا توجد أحواض. أضيفي حوضًا للبدء.",
        "ask": "اكتبي سؤالك هنا...", "send": "إرسال",
        "clear": "مسح المحادثة", "voice": "الإدخال الصوتي",
        "speak": "🔊 قراءة آخر إجابة", "weight": "متوسط وزن السمكة (جرام)",
        "rate": "معدل التغذية اليومي (%)", "calculate": "احسبي كمية العلف",
        "biomass": "الكتلة الحيوية التقديرية", "feed": "العلف التقديري يوميًا",
        "download": "تحميل CSV", "export": "تصدير القراءات",
        "delete_confirm": "هل تريدين حذف الحوض وكل القراءات المرتبطة به؟",
        "yes": "تأكيد الحذف", "done": "تم بنجاح",
        "api_missing": "المساعد يعمل بالوضع الأساسي. أضيفي OPENAI_API_KEY لتفعيل الردود التوليدية.",
        "demo_notice": "تنبيه: القراءة التجريبية ليست قياسًا حقيقيًا من حساس.",
        "disclaimer": "التحليل إرشادي أولي ولا يغني عن مهندس الاستزراع السمكي أو القياس المعاير.",
        "settings_motion": "حركة الواجهة", "motion_on": "هادئة", "motion_off": "إيقاف الحركة",
        "language": "اللغة", "theme": "المظهر", "light": "فاتح", "dark": "داكن",
        "about": "AquaSmart AI يساعد مديري المزارع السمكية على متابعة الأحواض وجودة المياه والتغذية والتنبيهات.",
        "project_status": "حالة الاتصال", "simulated": "بيانات يدوية / تجريبية",
        "no_readings": "لا توجد قراءات لهذا الحوض.",
        "temperature_high": "درجة الحرارة أعلى من النطاق الإرشادي.",
        "temperature_low": "درجة الحرارة أقل من النطاق الإرشادي.",
        "oxygen_low": "الأكسجين الذائب منخفض.",
        "ph_out": "قيمة pH خارج النطاق الإرشادي.",
        "turbidity_high": "العكارة مرتفعة.",
        "repeat": "أعيدي القياس وتأكدي من معايرة الجهاز ومكان أخذ العينة.",
        "farm_summary": "ملخص المزرعة", "compare": "مقارنة الأحواض",
        "select_metric": "اختاري المؤشر", "no_alerts": "لا توجد تنبيهات وفق القواعد الحالية.",
        "assistant_intro": "اسأليني عن آخر قراءة، حالة حوض، الأكسجين، الحرارة، pH أو التغذية.",
        "api_info": "يمكن تفعيل نموذج لغوي بإضافة مفتاح API في Secrets. لا تضعي المفتاح داخل الكود.",
        "add_demo": "إنشاء بيانات تجريبية", "demo_created": "تم إنشاء بيانات تجريبية.",
        "name_required": "اسم الحوض مطلوب.", "duplicate": "اسم الحوض مستخدم بالفعل.",
        "invalid": "راجعي القيم المدخلة.", "confirm": "تأكيد",
        "fish_type_tilapia": "بلطي", "fish_type_mullet": "بوري",
        "fish_type_other": "أخرى", "last_7": "آخر 7 أيام",
        "all_time": "كل الفترة", "recommendation": "التوصية",
    },
    "en": {
        "dashboard": "Dashboard", "ponds": "Pond Management",
        "monitoring": "Water Monitoring", "analysis": "Water Analysis",
        "assistant": "AI Assistant", "feeding": "Smart Feeding",
        "alerts": "Alerts", "reports": "Reports",
        "settings": "Settings", "navigation": "Page navigation", "overview": "Farm Overview",
        "pond_count": "Total ponds", "reading_count": "Total readings",
        "alert_count": "Ponds needing review", "healthy": "Ponds without alerts",
        "latest": "Latest readings", "trend": "Water quality trends",
        "add_pond": "Add pond", "edit_pond": "Edit pond",
        "delete_pond": "Delete pond", "pond_name": "Pond name",
        "species": "Fish species", "fish_count": "Fish count",
        "area": "Pond area (m²)", "notes": "Notes",
        "save": "Save", "update": "Update", "cancel": "Cancel",
        "choose_pond": "Choose pond", "all_ponds": "All ponds",
        "temperature": "Temperature", "ph": "pH",
        "oxygen": "Dissolved oxygen", "turbidity": "Turbidity",
        "add_reading": "Add reading", "manual": "Manual",
        "demo": "Add demo reading", "history": "Reading history",
        "date": "Date and time", "source": "Source",
        "status": "Status", "normal": "Within preliminary range",
        "warning": "Needs review", "no_data": "No data available yet",
        "no_ponds": "No ponds yet. Add a pond to get started.",
        "ask": "Ask a question...", "send": "Send",
        "clear": "Clear conversation", "voice": "Voice input",
        "speak": "🔊 Read latest answer", "weight": "Average fish weight (g)",
        "rate": "Daily feeding rate (%)", "calculate": "Calculate feed",
        "biomass": "Estimated biomass", "feed": "Estimated daily feed",
        "download": "Download CSV", "export": "Export readings",
        "delete_confirm": "Delete this pond and all related readings?",
        "yes": "Confirm delete", "done": "Saved successfully",
        "api_missing": "Basic assistant mode is active. Add OPENAI_API_KEY for generative answers.",
        "demo_notice": "Demo readings are simulated, not real sensor measurements.",
        "disclaimer": "This is preliminary guidance, not a substitute for an aquaculture specialist or calibrated measurements.",
        "settings_motion": "Interface motion", "motion_on": "Gentle", "motion_off": "Off",
        "language": "Language", "theme": "Theme", "light": "Light", "dark": "Dark",
        "about": "AquaSmart AI helps fish-farm managers monitor ponds, water quality, feeding and alerts.",
        "project_status": "Connection status", "simulated": "Manual / demo data",
        "no_readings": "No readings for this pond.",
        "temperature_high": "Temperature is above the preliminary guidance range.",
        "temperature_low": "Temperature is below the preliminary guidance range.",
        "oxygen_low": "Dissolved oxygen is low.",
        "ph_out": "pH is outside the preliminary guidance range.",
        "turbidity_high": "Turbidity is high.",
        "repeat": "Repeat the measurement and check device calibration and sampling location.",
        "farm_summary": "Farm summary", "compare": "Pond comparison",
        "select_metric": "Select metric", "no_alerts": "No alerts under the current rules.",
        "assistant_intro": "Ask about the latest reading, a pond, oxygen, temperature, pH or feeding.",
        "api_info": "A language model can be enabled through Streamlit Secrets. Never put an API key in source code.",
        "add_demo": "Create demo data", "demo_created": "Demo data created.",
        "name_required": "Pond name is required.", "duplicate": "That pond name already exists.",
        "invalid": "Please review the entered values.", "confirm": "Confirm",
        "fish_type_tilapia": "Tilapia", "fish_type_mullet": "Mullet",
        "fish_type_other": "Other", "last_7": "Last 7 days",
        "all_time": "All time", "recommendation": "Recommendation",
    },
}


def t(key):
    return TEXT[st.session_state.lang].get(key, key)


# ----------------------------- State -----------------------------

if "lang" not in st.session_state:
    st.session_state.lang = "ar"
if "theme" not in st.session_state:
    st.session_state.theme = "light"
if "motion" not in st.session_state:
    st.session_state.motion = True
if "chat" not in st.session_state:
    st.session_state.chat = []
if "delete_id" not in st.session_state:
    st.session_state.delete_id = None


# ----------------------------- Database -----------------------------

def connect():
    conn = sqlite3.connect(DB_PATH, timeout=20)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with connect() as con:
        con.execute("""
        CREATE TABLE IF NOT EXISTS ponds(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            species TEXT NOT NULL DEFAULT 'Tilapia',
            fish_count INTEGER NOT NULL DEFAULT 0,
            area REAL NOT NULL DEFAULT 0,
            notes TEXT DEFAULT '',
            created_at TEXT NOT NULL
        )""")
        con.execute("""
        CREATE TABLE IF NOT EXISTS readings(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pond_id INTEGER NOT NULL,
            temperature REAL NOT NULL,
            ph REAL NOT NULL,
            oxygen REAL NOT NULL,
            turbidity REAL NOT NULL,
            source TEXT NOT NULL DEFAULT 'Manual',
            created_at TEXT NOT NULL,
            FOREIGN KEY(pond_id) REFERENCES ponds(id) ON DELETE CASCADE
        )""")
        con.execute("CREATE INDEX IF NOT EXISTS idx_readings_pond_date ON readings(pond_id, created_at)")
        con.commit()


def load_ponds():
    with connect() as con:
        return pd.read_sql_query("SELECT * FROM ponds ORDER BY name", con)


def load_readings(pond_id=None):
    sql = """SELECT r.*, p.name AS pond_name
             FROM readings r JOIN ponds p ON p.id=r.pond_id"""
    params = ()
    if pond_id is not None:
        sql += " WHERE r.pond_id=?"
        params = (int(pond_id),)
    sql += " ORDER BY r.created_at DESC, r.id DESC"
    with connect() as con:
        return pd.read_sql_query(sql, con, params=params)


def insert_pond(name, species, fish_count, area, notes):
    with connect() as con:
        con.execute(
            "INSERT INTO ponds(name,species,fish_count,area,notes,created_at) VALUES(?,?,?,?,?,?)",
            (name.strip(), species, int(fish_count), float(area), notes.strip(), NOW().strftime("%Y-%m-%d %H:%M:%S")),
        )
        con.commit()


def update_pond(pond_id, name, species, fish_count, area, notes):
    with connect() as con:
        con.execute(
            "UPDATE ponds SET name=?,species=?,fish_count=?,area=?,notes=? WHERE id=?",
            (name.strip(), species, int(fish_count), float(area), notes.strip(), int(pond_id)),
        )
        con.commit()


def remove_pond(pond_id):
    with connect() as con:
        con.execute("DELETE FROM readings WHERE pond_id=?", (int(pond_id),))
        con.execute("DELETE FROM ponds WHERE id=?", (int(pond_id),))
        con.commit()


def insert_reading(pond_id, temp, ph, oxygen, turbidity, source="Manual"):
    with connect() as con:
        con.execute(
            """INSERT INTO readings(pond_id,temperature,ph,oxygen,turbidity,source,created_at)
               VALUES(?,?,?,?,?,?,?)""",
            (int(pond_id), float(temp), float(ph), float(oxygen), float(turbidity),
             source, NOW().strftime("%Y-%m-%d %H:%M:%S")),
        )
        con.commit()


init_db()


# ----------------------------- Analysis -----------------------------

def analyze(row):
    issues = []
    # These are configurable prototype alert thresholds, not universal fish-health standards.
    if float(row["oxygen"]) < 5.0:
        issues.append(t("oxygen_low"))
    if float(row["temperature"]) > 32:
        issues.append(t("temperature_high"))
    elif float(row["temperature"]) < 20:
        issues.append(t("temperature_low"))
    if float(row["ph"]) < 6.5 or float(row["ph"]) > 9.0:
        issues.append(t("ph_out"))
    if float(row["turbidity"]) > 50:
        issues.append(t("turbidity_high"))
    return issues


def latest_by_pond(readings):
    if readings.empty:
        return readings
    return readings.sort_values(["created_at", "id"], ascending=False).drop_duplicates("pond_id")


def assistant_rules(question):
    q = question.lower()
    ar = st.session_state.lang == "ar"
    ponds = load_ponds()
    readings = load_readings()

    if any(x in q for x in ["مرحبا", "السلام", "اهلا", "أهلا", "hello", "hi"]):
        return "أهلًا بك في AquaSmart AI 🐟" if ar else "Welcome to AquaSmart AI 🐟"

    if any(x in q for x in ["حوض", "أحواض", "pond"]):
        return (f"عدد الأحواض المسجلة: {len(ponds)}." if ar else f"Registered ponds: {len(ponds)}.")

    if readings.empty:
        return t("no_data")

    latest = latest_by_pond(readings)
    if any(x in q for x in ["أكسجين", "oxygen", "o2"]):
        row = latest.sort_values("oxygen").iloc[0]
        return (f"أقل قراءة أكسجين حديثة هي {row['oxygen']:.2f} mg/L في {row['pond_name']}."
                if ar else f"The lowest latest oxygen reading is {row['oxygen']:.2f} mg/L in {row['pond_name']}.")
    if any(x in q for x in ["حرارة", "temperature"]):
        row = latest.iloc[0]
        return (f"آخر درجة حرارة مسجلة في {row['pond_name']} هي {row['temperature']:.1f} °C."
                if ar else f"Latest temperature in {row['pond_name']} is {row['temperature']:.1f} °C.")
    if "ph" in q or "حموضة" in q:
        row = latest.iloc[0]
        return (f"آخر قراءة pH في {row['pond_name']} هي {row['ph']:.2f}."
                if ar else f"Latest pH in {row['pond_name']} is {row['ph']:.2f}.")
    if any(x in q for x in ["علف", "تغذية", "feed"]):
        return ("تعتمد كمية العلف على النوع والوزن ومرحلة النمو وحرارة المياه والشهية الفعلية. استخدمي حاسبة التغذية كنقطة بداية وراجعي المعدل مع متخصص."
                if ar else "Feed depends on species, weight, growth stage, water temperature and observed appetite. Treat the calculator as a starting estimate and verify the rate with a specialist.")
    if any(x in q for x in ["مشكلة", "تنبيه", "problem", "alert"]):
        alerts = []
        for _, row in latest.iterrows():
            issues = analyze(row)
            if issues:
                alerts.append(f"{row['pond_name']}: " + "، ".join(issues))
        if not alerts:
            return t("no_alerts")
        return "\n".join(alerts)
    return t("assistant_intro")


def ask_ai(question, ponds, readings):
    # Optional OpenAI integration. Uses Streamlit secrets/environment only.
    api_key = None
    try:
        api_key = st.secrets.get("OPENAI_API_KEY")
    except Exception:
        api_key = os.getenv("OPENAI_API_KEY")

    if OpenAI is None or not api_key:
        return assistant_rules(question), False

    try:
        client = OpenAI(api_key=api_key)
        recent = readings.head(12).to_dict(orient="records") if not readings.empty else []
        context = {
            "ponds": ponds.to_dict(orient="records"),
            "recent_readings": recent,
        }
        language = "Arabic" if st.session_state.lang == "ar" else "English"
        response = client.chat.completions.create(
            model=os.getenv("AQUASMART_MODEL", "gpt-4o-mini"),
            temperature=0.3,
            messages=[
                {"role": "system", "content":
                 "You are AquaSmart AI, a cautious aquaculture farm assistant. "
                 "Answer in " + language + ". Use supplied farm data only for claims about this farm. "
                 "Do not diagnose disease or prescribe chemicals/medicines. "
                 "Explain uncertainty and advise contacting an aquaculture specialist for urgent issues. "
                 "Water thresholds are preliminary prototype rules, not universal standards. "
                 "Farm data: " + str(context)},
                {"role": "user", "content": question},
            ],
        )
        return response.choices[0].message.content.strip(), True
    except Exception:
        return assistant_rules(question), False


# ----------------------------- Visual design -----------------------------

dark = st.session_state.theme == "dark"
BG = "#071C31" if dark else "#EAF5FC"
PANEL = "#102D49" if dark else "#FFFFFF"
PANEL2 = "#153957" if dark else "#F5FAFE"
INK = "#ECF7FF" if dark else "#173B56"
MUTED = "#A8C4D8" if dark else "#5B7890"
BORDER = "#28516F" if dark else "#CDE2F0"

extra_css = """
/* AquaSmart refinement layer */
.stApp { min-height: 100vh; }
[data-testid="stSidebar"] > div:first-child { padding-top: 1.1rem; }
[data-testid="stSidebar"] [data-testid="stRadio"] > div { gap: .38rem; }
[data-testid="stSidebar"] [data-testid="stRadio"] label {
 border: 1px solid transparent; border-radius: 12px; padding: .48rem .62rem;
 transition: background .18s ease, border-color .18s ease;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
 background: linear-gradient(100deg, rgba(20,118,184,.17), rgba(37,182,204,.12));
 border-color: #28A9C8; font-weight: 700;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover { background: rgba(37,182,204,.12); }
div[data-testid="stMetric"] { min-height: 112px; box-shadow: 0 5px 18px rgba(0,75,120,.06); }
div[data-testid="stMetric"] label { font-weight: 650 !important; }
div[data-testid="stMetric"] [data-testid="stMetricValue"] {
 font-size: clamp(1.35rem, 2.5vw, 2rem); font-weight: 750;
}
[data-testid="stVerticalBlockBorderWrapper"] {
 border-radius: 16px !important; border-color: var(--aqua-border, #CDE2F0) !important;
}
.stTextInput input:focus, .stNumberInput input:focus, .stTextArea textarea:focus,
[data-baseweb="select"] > div:focus-within {
 border-color: #25B6CC !important; box-shadow: 0 0 0 2px rgba(37,182,204,.16) !important;
}
[data-testid="stDataFrame"], [data-testid="stTable"] {
 border: 1px solid var(--aqua-border, #CDE2F0); border-radius: 13px; overflow: hidden;
}
div[data-testid="stAlert"] {
 border-radius: 13px !important; border: 1px solid rgba(90,150,190,.25) !important;
 box-shadow: 0 3px 12px rgba(0,45,80,.05);
}
div[data-testid="stAlert"] p { font-weight: 560; }
.stTabs [data-baseweb="tab-list"] { gap: .35rem; border-bottom: 1px solid var(--aqua-border, #CDE2F0); }
.stTabs [data-baseweb="tab"] { border-radius: 10px 10px 0 0; padding: .55rem .9rem; }
.stProgress > div > div > div > div { background: linear-gradient(90deg, #1476B8, #35C2D2); }
a { color: #168DBB !important; }
button[kind="secondary"] { border: 1px solid #55A9C9 !important; }
@media (max-width: 900px) {
 .block-container { padding-top: .7rem; padding-bottom: 1.5rem; }
 div[data-testid="stMetric"] { min-height: 96px; padding: 11px; }
}
@media (max-width: 560px) {
 .aqua-hero h1 { font-size: 27px !important; }
 .aqua-hero p { max-width: 78%; font-size: .88rem; }
 [data-testid="stSidebar"] [data-testid="stRadio"] label { padding: .42rem .5rem; }
}
"""

rtl_css = """
/* Arabic layout */
.stApp, [data-testid="stAppViewContainer"], [data-testid="stSidebar"] {
 direction: rtl; text-align: right;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label,
[data-testid="stSidebar"] [data-testid="stRadio"] label p { text-align: right; }
.stMarkdown, .stText, [data-testid="stCaptionContainer"],
[data-testid="stHeader"], [data-testid="stSubheader"] { text-align: right; }
.stTextInput input, .stTextArea textarea, .stNumberInput input {
 direction: rtl; text-align: right;
}
[data-baseweb="select"] * { text-align: right; }
"""

motion_css = """
@keyframes calmWave { from { transform: translateX(0); } to { transform: translateX(-24%); } }
@keyframes calmFish { from { transform: translateX(-12px); } to { transform: translateX(12px); } }
""" if st.session_state.motion else ""

st.markdown(f"""
<style>
.stApp {{ background: {BG}; color: {INK}; }}
.block-container {{ max-width: 1450px; padding-top: 1.1rem; padding-bottom: 2.5rem; }}
[data-testid="stSidebar"] {{ background: {PANEL2}; border-right: 1px solid {BORDER}; }}
h1,h2,h3,h4,p,label,li {{ color: {INK}; }}
[data-testid="stCaptionContainer"] {{ color: {MUTED} !important; }}
.aqua-hero {{
 position:relative; overflow:hidden; border-radius:24px; padding:26px 24px 38px;
 background:linear-gradient(115deg,#07345A 0%,#087DB5 58%,#36C3D2 100%);
 color:#fff; margin:4px 0 22px; box-shadow:0 10px 28px rgba(0,70,120,.14);
}}
.aqua-hero h1 {{ color:#fff !important; margin:0; font-size:clamp(27px,4vw,42px); }}
.aqua-hero p {{ color:#E4FAFF !important; margin:6px 0 0; }}
.wave-line {{ position:absolute; left:-8%; bottom:-18px; width:120%; height:48px;
 background:radial-gradient(ellipse at 50% 0%,rgba(220,250,255,.55) 0 35%,transparent 37%);
 background-size:120px 48px; opacity:.45; { "animation:calmWave 22s linear infinite;" if st.session_state.motion else ""} }}
.hero-fish {{ position:absolute; right:5%; bottom:27px; font-size:25px; opacity:.7;
 { "animation:calmFish 9s ease-in-out infinite alternate;" if st.session_state.motion else ""} }}
div[data-testid="stMetric"] {{ background:{PANEL}; border:1px solid {BORDER}; border-radius:16px; padding:14px; }}
div[data-testid="stMetric"] * {{ color:{INK} !important; }}
.stButton>button,.stDownloadButton>button,.stFormSubmitButton>button {{
 border:0; border-radius:11px; min-height:42px; font-weight:650;
 background:linear-gradient(110deg,#1476B8,#25B6CC); color:white !important;
}}
.stButton>button:hover,.stDownloadButton>button:hover {{ filter:brightness(1.07); }}
.stTextInput input,.stNumberInput input,.stTextArea textarea {{
 background:{PANEL} !important; color:{INK} !important; border:1px solid {BORDER} !important; border-radius:10px !important;
}}
[data-baseweb="select"]>div {{ background:{PANEL} !important; color:{INK} !important; border-color:{BORDER} !important; }}
[data-testid="stForm"],[data-testid="stExpander"] {{
 background:{PANEL}; border:1px solid {BORDER}; border-radius:15px;
}}
[data-testid="stChatMessage"] {{ background:{PANEL}; border:1px solid {BORDER}; border-radius:14px; }}
hr {{ border-color:{BORDER} !important; }}
.small-note {{ color:{MUTED}; font-size:.88rem; }}
@media (prefers-reduced-motion: reduce) {{
 *,*::before,*::after {{ animation:none !important; transition:none !important; scroll-behavior:auto !important; }}
}}
@media(max-width:700px) {{
 .block-container {{ padding-left:.7rem; padding-right:.7rem; }}
 .aqua-hero {{ border-radius:17px; padding:22px 16px 34px; }}
}}
{motion_css}
{extra_css}
{rtl_css if st.session_state.lang == "ar" else ""}
</style>
""", unsafe_allow_html=True)


# ----------------------------- Header / controls -----------------------------

h1, h2, h3 = st.columns([5, 2, 2])
with h2:
    chosen = st.selectbox(
        "🌐 " + t("language"), ["العربية", "English"],
        index=0 if st.session_state.lang == "ar" else 1,
        key="lang_picker",
    )
    new_lang = "ar" if chosen == "العربية" else "en"
    if new_lang != st.session_state.lang:
        st.session_state.lang = new_lang
        st.rerun()
with h3:
    theme_label = t("dark") if not dark else t("light")
    if st.button(("🌙 " if not dark else "☀️ ") + theme_label, use_container_width=True):
        st.session_state.theme = "dark" if not dark else "light"
        st.rerun()

st.markdown("""
<div class="aqua-hero">
  <h1>🐟 AquaSmart AI</h1>
  <p>Smart Monitoring • Healthier Fish • Sustainable Future</p>
  <span class="hero-fish">🐠</span><div class="wave-line"></div>
</div>
""", unsafe_allow_html=True)


# ----------------------------- Sidebar -----------------------------

NAV = {
    "dashboard": "📊 " + t("dashboard"),
    "ponds": "🐟 " + t("ponds"),
    "monitoring": "💧 " + t("monitoring"),
    "analysis": "🧠 " + t("analysis"),
    "assistant": "🤖 " + t("assistant"),
    "feeding": "🍽️ " + t("feeding"),
    "alerts": "🚨 " + t("alerts"),
    "reports": "📄 " + t("reports"),
    "settings": "⚙️ " + t("settings"),
}
with st.sidebar:
    st.markdown("## 🐟 AquaSmart AI")
    st.caption("Smart Monitoring • Healthier Fish")
    st.divider()
    page = st.radio(t("navigation"), list(NAV.keys()), format_func=lambda k: NAV[k], label_visibility="collapsed")
    st.divider()
    st.caption("🌊 " + t("project_status"))
    st.info(t("simulated"))


ponds = load_ponds()
readings = load_readings()
latest = latest_by_pond(readings)


# ----------------------------- Dashboard -----------------------------

if page == "dashboard":
    st.title("📊 " + t("overview"))
    alert_ponds = 0
    for _, row in latest.iterrows():
        if analyze(row):
            alert_ponds += 1
    healthy = max(len(ponds) - alert_ponds, 0)

    a, b, c, d = st.columns(4)
    a.metric(t("pond_count"), len(ponds))
    b.metric(t("reading_count"), len(readings))
    c.metric(t("alert_count"), alert_ponds)
    d.metric(t("healthy"), healthy)

    st.subheader("🌊 " + t("farm_summary"))
    if ponds.empty:
        st.info(t("no_ponds"))
    else:
        for _, pond in ponds.iterrows():
            row = latest[latest["pond_id"] == pond["id"]]
            with st.container(border=True):
                left, right = st.columns([3, 2])
                with left:
                    st.markdown(f"### 🐟 {pond['name']}")
                    st.caption(f"{pond['species']} • {int(pond['fish_count']):,} fish • {pond['area']:g} m²")
                with right:
                    if row.empty:
                        st.info(t("no_readings"))
                    else:
                        r = row.iloc[0]
                        issues = analyze(r)
                        if issues:
                            st.warning(t("warning"))
                        else:
                            st.success(t("normal"))
                        st.caption(f"🌡 {r['temperature']:.1f} °C  ·  pH {r['ph']:.2f}  ·  O₂ {r['oxygen']:.2f} mg/L")

    if not readings.empty:
        st.subheader("📈 " + t("trend"))
        metric = st.selectbox(t("select_metric"), ["temperature", "ph", "oxygen", "turbidity"],
                              format_func=lambda x: {"temperature":t("temperature"),"ph":"pH","oxygen":t("oxygen"),"turbidity":t("turbidity")}[x])
        plot_data = readings.copy()
        plot_data["created_at"] = pd.to_datetime(plot_data["created_at"], errors="coerce")
        fig = px.line(plot_data.sort_values("created_at"), x="created_at", y=metric, color="pond_name", markers=True)
        fig.update_layout(template="plotly_dark" if dark else "plotly_white", paper_bgcolor=PANEL, plot_bgcolor=PANEL,
                          font_color=INK, margin=dict(l=15,r=15,t=25,b=15), legend_title_text="")
        st.plotly_chart(fig, use_container_width=True)


# ----------------------------- Pond management -----------------------------

elif page == "ponds":
    st.title("🐟 " + t("ponds"))
    with st.expander("➕ " + t("add_pond"), expanded=ponds.empty):
        with st.form("new_pond_form", clear_on_submit=True):
            name = st.text_input(t("pond_name"))
            species_options = ["Tilapia", "Mullet", "Other"]
            species = st.selectbox(
                t("species"), species_options,
                format_func=lambda value: t({"Tilapia": "fish_type_tilapia", "Mullet": "fish_type_mullet", "Other": "fish_type_other"}[value])
            )
            fish_count = st.number_input(t("fish_count"), min_value=0, value=1000, step=100)
            area = st.number_input(t("area"), min_value=0.0, value=100.0, step=10.0)
            notes = st.text_area(t("notes"), height=70)
            submitted = st.form_submit_button(t("save"), use_container_width=True)
        if submitted:
            if not name.strip():
                st.error(t("name_required"))
            else:
                try:
                    insert_pond(name, species, fish_count, area, notes)
                    st.success(t("done"))
                    st.rerun()
                except sqlite3.IntegrityError:
                    st.error(t("duplicate"))

    ponds = load_ponds()
    if not ponds.empty:
        st.subheader(t("edit_pond"))
        ids = ponds["id"].tolist()
        selected = st.selectbox(t("choose_pond"), ids, format_func=lambda i: ponds.loc[ponds.id == i, "name"].iloc[0], key="edit_pond_id")
        p = ponds[ponds.id == selected].iloc[0]
        with st.form("edit_pond_form"):
            name2 = st.text_input(t("pond_name"), value=p["name"])
            species_options = ["Tilapia", "Mullet", "Other"]
            species2 = st.selectbox(
                t("species"), species_options,
                index=species_options.index(p["species"]) if p["species"] in species_options else 0,
                format_func=lambda value: t({"Tilapia": "fish_type_tilapia", "Mullet": "fish_type_mullet", "Other": "fish_type_other"}[value])
            )
            count2 = st.number_input(t("fish_count"), min_value=0, value=int(p["fish_count"]), step=100)
            area2 = st.number_input(t("area"), min_value=0.0, value=float(p["area"]), step=10.0)
            notes2 = st.text_area(t("notes"), value=p["notes"] or "", height=70)
            save2 = st.form_submit_button(t("update"))
        if save2:
            try:
                update_pond(selected, name2, species2, count2, area2, notes2)
                st.success(t("done"))
                st.rerun()
            except sqlite3.IntegrityError:
                st.error(t("duplicate"))

        if st.button("🗑️ " + t("delete_pond"), key="ask_delete"):
            st.session_state.delete_id = int(selected)
        if st.session_state.delete_id == int(selected):
            st.warning(t("delete_confirm"))
            yes, no = st.columns(2)
            if yes.button(t("yes"), type="primary"):
                remove_pond(selected)
                st.session_state.delete_id = None
                st.rerun()
            if no.button(t("cancel")):
                st.session_state.delete_id = None
                st.rerun()


# ----------------------------- Water monitoring -----------------------------

elif page == "monitoring":
    st.title("💧 " + t("monitoring"))
    ponds = load_ponds()
    if ponds.empty:
        st.info(t("no_ponds"))
    else:
        selected = st.selectbox(t("choose_pond"), ponds.id.tolist(),
                                format_func=lambda i: ponds.loc[ponds.id == i, "name"].iloc[0])
        with st.form("reading_form"):
            st.subheader("➕ " + t("add_reading"))
            x1, x2 = st.columns(2)
            temp = x1.number_input(t("temperature") + " (°C)", min_value=0.0, max_value=50.0, value=28.0, step=0.1)
            phv = x2.number_input("pH", min_value=0.0, max_value=14.0, value=7.5, step=0.1)
            x3, x4 = st.columns(2)
            oxy = x3.number_input(t("oxygen") + " (mg/L)", min_value=0.0, max_value=30.0, value=6.0, step=0.1)
            turb = x4.number_input(t("turbidity"), min_value=0.0, max_value=1000.0, value=20.0, step=1.0)
            save_reading = st.form_submit_button(t("save"), use_container_width=True)
        if save_reading:
            insert_reading(selected, temp, phv, oxy, turb, "Manual")
            st.success(t("done"))
            st.rerun()

        if st.button("🎲 " + t("demo"), key="demo_reading"):
            import random
            insert_reading(selected, round(random.uniform(24,31),1), round(random.uniform(6.8,8.5),1),
                           round(random.uniform(4,8),1), round(random.uniform(10,60),1), "Demo")
            st.warning(t("demo_notice"))
            st.rerun()

        hist = load_readings(selected)
        st.subheader("📋 " + t("history"))
        if hist.empty:
            st.info(t("no_readings"))
        else:
            st.dataframe(hist[["created_at","temperature","ph","oxygen","turbidity","source"]],
                         use_container_width=True, hide_index=True)


# ----------------------------- Analysis -----------------------------

elif page == "analysis":
    st.title("🧠 " + t("analysis"))
    ponds = load_ponds()
    if ponds.empty:
        st.info(t("no_ponds"))
    else:
        selected = st.selectbox(t("choose_pond"), ponds.id.tolist(),
                                format_func=lambda i: ponds.loc[ponds.id == i, "name"].iloc[0], key="analysis_id")
        data = load_readings(selected)
        if data.empty:
            st.info(t("no_readings"))
        else:
            row = data.iloc[0]
            st.markdown(f"### 🐟 {row['pond_name']}")
            metrics = st.columns(4)
            metrics[0].metric(t("temperature"), f"{row['temperature']:.1f} °C")
            metrics[1].metric("pH", f"{row['ph']:.2f}")
            metrics[2].metric(t("oxygen"), f"{row['oxygen']:.2f} mg/L")
            metrics[3].metric(t("turbidity"), f"{row['turbidity']:.1f}")
            issues = analyze(row)
            if issues:
                st.warning(t("warning"))
                for issue in issues:
                    st.write("⚠️ " + issue)
                st.info(t("repeat"))
            else:
                st.success(t("normal"))
            st.caption(t("disclaimer"))


# ----------------------------- AI Assistant -----------------------------

elif page == "assistant":
    st.title("🤖 " + t("assistant"))
    st.write(t("assistant_intro"))
    ponds = load_ponds()
    readings = load_readings()

    if st.button("🧹 " + t("clear")):
        st.session_state.chat = []
        st.rerun()

    for msg in st.session_state.chat:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    typed = st.chat_input(t("ask"))
    voice_text = None
    if speech_to_text is not None:
        voice_text = speech_to_text(
            language="ar" if st.session_state.lang == "ar" else "en",
            start_prompt="🎙️ " + t("voice"),
            stop_prompt="⏹️",
            just_once=True,
            key="voice_input",
        )
    else:
        st.caption("Voice input package is not installed. See requirements.txt.")

    prompt = typed or voice_text
    if prompt:
        st.session_state.chat.append({"role": "user", "content": prompt})
        answer, used_ai = ask_ai(prompt, ponds, readings)
        st.session_state.chat.append({"role": "assistant", "content": answer})
        st.rerun()

    st.caption(t("api_info"))
    if st.session_state.chat and st.session_state.chat[-1]["role"] == "assistant":
        import json
        speech = json.dumps(st.session_state.chat[-1]["content"], ensure_ascii=False)
        lang_code = "ar-EG" if st.session_state.lang == "ar" else "en-US"
        st.components.v1.html(f"""
        <button onclick="speakAqua()" style="border:0;border-radius:10px;padding:11px 17px;background:#1686BD;color:white;font-weight:700">
        {t("speak")}
        </button>
        <script>
        function speakAqua(){{
          const u = new SpeechSynthesisUtterance({speech});
          u.lang = "{lang_code}"; u.rate = 0.9;
          window.speechSynthesis.cancel(); window.speechSynthesis.speak(u);
        }}
        </script>
        """, height=58)


# ----------------------------- Feeding -----------------------------

elif page == "feeding":
    st.title("🍽️ " + t("feeding"))
    ponds = load_ponds()
    if ponds.empty:
        st.info(t("no_ponds"))
    else:
        selected = st.selectbox(t("choose_pond"), ponds.id.tolist(),
                                format_func=lambda i: ponds.loc[ponds.id == i, "name"].iloc[0])
        p = ponds[ponds.id == selected].iloc[0]
        st.caption(f"{p['name']} • {int(p['fish_count']):,} fish")
        avg_weight = st.number_input(t("weight"), min_value=0.1, value=100.0, step=10.0)
        rate = st.number_input(t("rate"), min_value=0.1, max_value=10.0, value=2.0, step=0.1)
        if st.button("🧮 " + t("calculate")):
            biomass = int(p["fish_count"]) * avg_weight / 1000
            feed_kg = biomass * rate / 100
            c1, c2 = st.columns(2)
            c1.metric(t("biomass"), f"{biomass:,.2f} kg")
            c2.metric(t("feed"), f"{feed_kg:,.2f} kg/day")
            st.info(t("disclaimer"))


# ----------------------------- Alerts -----------------------------

elif page == "alerts":
    st.title("🚨 " + t("alerts"))
    current = latest_by_pond(load_readings())
    if current.empty:
        st.info(t("no_data"))
    else:
        count = 0
        for _, row in current.iterrows():
            issues = analyze(row)
            if issues:
                count += 1
                with st.container(border=True):
                    st.error(f"🐟 {row['pond_name']} — {t('warning')}")
                    for issue in issues:
                        st.write("• " + issue)
                    st.caption(f"{t('date')}: {row['created_at']}")
        if count == 0:
            st.success(t("no_alerts"))
    st.caption(t("disclaimer"))


# ----------------------------- Reports -----------------------------

elif page == "reports":
    st.title("📄 " + t("reports"))
    data = load_readings()
    if data.empty:
        st.info(t("no_data"))
    else:
        pond_names = [t("all_ponds")] + sorted(data["pond_name"].dropna().unique().tolist())
        chosen_pond = st.selectbox(t("choose_pond"), pond_names)
        if chosen_pond != t("all_ponds"):
            data = data[data["pond_name"] == chosen_pond]
        st.dataframe(data, use_container_width=True, hide_index=True)
        csv = data.to_csv(index=False).encode("utf-8-sig")
        st.download_button("⬇️ " + t("download"), csv, "aquasmart_report.csv", "text/csv", use_container_width=True)


# ----------------------------- Settings -----------------------------

elif page == "settings":
    st.title("⚙️ " + t("settings"))
    motion = st.toggle(t("settings_motion"), value=st.session_state.motion)
    if motion != st.session_state.motion:
        st.session_state.motion = motion
        st.rerun()
    st.caption(t("api_info"))
    st.info(t("about"))
    if st.button("🧪 " + t("add_demo")):
        ponds = load_ponds()
        if ponds.empty:
            insert_pond("Pond 1", "Tilapia", 1000, 100, "Demo pond")
            ponds = load_ponds()
        import random
        for _, pond in ponds.iterrows():
            for day in range(7):
                insert_reading(
                    pond["id"],
                    round(random.uniform(25, 30), 1),
                    round(random.uniform(7.0, 8.5), 1),
                    round(random.uniform(5.0, 7.5), 1),
                    round(random.uniform(10, 40), 1),
                    "Demo",
                )
        st.success(t("demo_created"))
        st.rerun()


# ----------------------------- Footer -----------------------------

st.divider()
st.caption("🐟 AquaSmart AI  |  Smart Monitoring • Healthier Fish • Sustainable Future")
st.caption(t("disclaimer"))
