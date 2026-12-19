
import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import random
from datetime import datetime

# =========================================================
# AQUASMART AI
# Smart Multi-Pond Fish Farm Management System
# =========================================================

st.set_page_config(
    page_title="AquaSmart AI",
    page_icon="🐟",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB_NAME = "aquasmart_new.db"

# =========================================================
# LANGUAGE
# =========================================================

if "language" not in st.session_state:
    st.session_state.language = "ar"

if "theme" not in st.session_state:
    st.session_state.theme = "light"

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

LANG = {
    "ar": {
        "dashboard": "لوحة التحكم",
        "ponds": "إدارة الأحواض",
        "monitoring": "مراقبة المياه",
        "ai": "تحليل الذكاء الاصطناعي",
        "chat": "مساعد AquaSmart AI",
        "feeding": "التغذية الذكية",
        "alerts": "مركز التنبيهات",
        "reports": "التقارير",
        "about": "عن المشروع",
        "overview": "نظرة عامة على المزرعة",
        "total_ponds": "عدد الأحواض",
        "total_readings": "إجمالي القراءات",
        "healthy_ponds": "أحواض دون تنبيهات حالية",
        "temperature": "درجة الحرارة",
        "ph": "درجة الحموضة",
        "oxygen": "الأكسجين الذائب",
        "turbidity": "عكارة المياه",
        "pond": "الحوض",
        "choose_pond": "اختاري الحوض",
        "all_ponds": "كل الأحواض",
        "add_pond": "إضافة حوض جديد",
        "pond_name": "اسم الحوض",
        "fish_type": "نوع الأسماك",
        "fish_count": "عدد الأسماك",
        "save": "حفظ",
        "delete": "حذف الحوض",
        "edit": "تعديل بيانات الحوض",
        "latest": "أحدث القراءات",
        "history": "سجل القراءات",
        "add_reading": "إضافة قراءة مياه",
        "manual": "قراءة يدوية",
        "demo": "إنشاء قراءة تجريبية",
        "saved": "تم الحفظ بنجاح",
        "date": "التاريخ والوقت",
        "source": "المصدر",
        "analysis": "نتيجة التحليل",
        "no_alerts": "لا توجد تنبيهات في القراءة الحالية",
        "attention": "توجد قراءات تحتاج إلى مراجعة",
        "chat_title": "اسألي مساعد AquaSmart AI",
        "chat_hint": "اكتبي سؤالك عن الأحواض أو المياه أو التغذية...",
        "send": "إرسال",
        "clear_chat": "مسح المحادثة",
        "feeding": "التغذية الذكية",
        "weight": "متوسط وزن السمكة بالجرام",
        "rate": "نسبة التغذية %",
        "calculate": "احسبي كمية العلف",
        "biomass": "الكتلة الحيوية",
        "feed_amount": "كمية العلف التقديرية",
        "download": "تحميل التقرير CSV",
        "no_data": "لا توجد بيانات حتى الآن",
        "system": "حالة النظام",
        "not_connected": "الأجهزة غير متصلة",
        "demo_warning": "القراءات التجريبية ليست قياسات حقيقية.",
        "refresh": "تحديث البيانات",
        "welcome": "مراقبة ذكية • أسماك أكثر صحة • مستقبل مستدام",
        "light": "الوضع النهاري",
        "dark": "الوضع الليلي",
        "assistant_note": "المساعد يقدم تحليلًا أوليًا ولا يستبدل خبير الاستزراع السمكي.",
        "about_text": "AquaSmart AI نظام ذكي لمساعدة مديري المزارع السمكية على متابعة جودة المياه وتحليل القراءات وإدارة الأحواض والتغذية.",
        "prototype": "النموذج الحالي تجريبي. يمكن ربطه مستقبلًا بحساسات ESP32 بعد تجهيز الاتصال الفعلي.",
        "status": "الحالة",
        "normal": "طبيعي مبدئيًا",
        "warning": "يحتاج إلى مراجعة",
        "pond_added": "تمت إضافة الحوض",
        "pond_exists": "اسم الحوض موجود بالفعل",
        "select_metric": "اختاري المؤشر",
        "temperature_chart": "تغير درجة الحرارة",
        "compare": "مقارنة الأحواض",
        "no_ponds": "أضيفي حوضًا أولًا للبدء",
        "question": "اكتبي سؤالك",
        "pond_health": "حالة الحوض",
        "recommendation": "التوصية",
        "water": "المياه",
        "ai_note": "التحليل الحالي يعتمد على قواعد أولية وليس نموذج تعلم آلي مدربًا.",
        "pond_details": "بيانات الحوض",
        "new_name": "الاسم الجديد",
        "update": "تحديث",
        "delete_confirm": "هل أنت متأكدة من حذف الحوض وكل قراءاته؟",
        "yes_delete": "تأكيد الحذف",
        "cancel": "إلغاء",
        "select": "اختيار",
        "report": "تقرير المزرعة",
        "no_readings": "لا توجد قراءات لهذا الحوض",
        "oxygen_low": "الأكسجين منخفض ويحتاج إلى مراجعة سريعة.",
        "temp_high": "درجة الحرارة مرتفعة عن الحد المبدئي.",
        "temp_low": "درجة الحرارة منخفضة عن الحد المبدئي.",
        "ph_issue": "قيمة pH خارج النطاق المبدئي.",
        "turbidity_high": "عكارة المياه مرتفعة.",
        "check_water": "راجعي جودة المياه وكرري القياس.",
        "feed_expert": "حددي معدل التغذية بالتعاون مع متخصص.",
        "pond_management": "إدارة الأحواض",
        "fish": "نوع السمك",
        "tilapia": "بلطي",
        "mullet": "بوري",
        "other": "أخرى",
        "ask_about": "اسألي عن حالة المزرعة أو حوض معين."
    },
    "en": {
        "dashboard": "Dashboard",
        "ponds": "Pond Management",
        "monitoring": "Water Monitoring",
        "ai": "AI Analysis",
        "chat": "AI Assistant",
        "feeding": "Smart Feeding",
        "alerts": "Alerts Center",
        "reports": "Reports",
        "about": "About",
        "overview": "Farm Overview",
        "total_ponds": "Total Ponds",
        "total_readings": "Total Readings",
        "healthy_ponds": "Ponds without current alerts",
        "temperature": "Temperature",
        "ph": "pH Level",
        "oxygen": "Dissolved Oxygen",
        "turbidity": "Turbidity",
        "pond": "Pond",
        "choose_pond": "Choose Pond",
        "all_ponds": "All Ponds",
        "add_pond": "Add New Pond",
        "pond_name": "Pond Name",
        "fish_type": "Fish Type",
        "fish_count": "Number of Fish",
        "save": "Save",
        "delete": "Delete Pond",
        "edit": "Edit Pond",
        "latest": "Latest Readings",
        "history": "Reading History",
        "add_reading": "Add Water Reading",
        "manual": "Manual Reading",
        "demo": "Generate Demo Reading",
        "saved": "Saved successfully",
        "date": "Date and Time",
        "source": "Source",
        "analysis": "Analysis Result",
        "no_alerts": "No current alerts",
        "attention": "Some readings need attention",
        "chat_title": "Ask AquaSmart AI",
        "chat_hint": "Ask about ponds, water quality or feeding...",
        "send": "Send",
        "clear_chat": "Clear Chat",
        "weight": "Average Fish Weight (g)",
        "rate": "Feeding Rate %",
        "calculate": "Calculate Feed",
        "biomass": "Estimated Biomass",
        "feed_amount": "Estimated Feed Amount",
        "download": "Download CSV Report",
        "no_data": "No data available",
        "system": "System Status",
        "not_connected": "Hardware not connected",
        "demo_warning": "Demo readings are not real measurements.",
        "refresh": "Refresh Data",
        "welcome": "Smart Monitoring • Healthier Fish • Sustainable Future",
        "light": "Light Mode",
        "dark": "Dark Mode",
        "assistant_note": "The assistant provides preliminary analysis, not expert diagnosis.",
        "about_text": "AquaSmart AI helps fish farm managers monitor water quality, analyze readings and manage ponds and feeding.",
        "prototype": "This is a demo prototype. ESP32 sensors can be connected in a future version.",
        "status": "Status",
        "normal": "Preliminarily normal",
        "warning": "Needs review",
        "pond_added": "Pond added",
        "pond_exists": "Pond name already exists",
        "select_metric": "Select metric",
        "temperature_chart": "Temperature Trend",
        "compare": "Pond Comparison",
        "no_ponds": "Add a pond to get started",
        "question": "Ask a question",
        "pond_health": "Pond Health",
        "recommendation": "Recommendation",
        "water": "Water",
        "ai_note": "Current analysis uses preliminary rules, not a trained ML model.",
        "pond_details": "Pond Details",
        "new_name": "New Name",
        "update": "Update",
        "delete_confirm": "Are you sure you want to delete this pond and its readings?",
        "yes_delete": "Confirm Delete",
        "cancel": "Cancel",
        "select": "Select",
        "report": "Farm Report",
        "no_readings": "No readings for this pond",
        "oxygen_low": "Dissolved oxygen is low and needs prompt review.",
        "temp_high": "Temperature is above the preliminary range.",
        "temp_low": "Temperature is below the preliminary range.",
        "ph_issue": "pH is outside the preliminary range.",
        "turbidity_high": "Water turbidity is high.",
        "check_water": "Review water quality and repeat the measurement.",
        "feed_expert": "Choose the feeding rate with a specialist.",
        "pond_management": "Pond Management",
        "fish": "Fish Type",
        "tilapia": "Tilapia",
        "mullet": "Mullet",
        "other": "Other",
        "ask_about": "Ask about farm or a specific pond."
    }
}

def tr(key):
    return LANG[st.session_state.language].get(key, key)

# =========================================================
# DATABASE
# =========================================================

def db():
    return sqlite3.connect(DB_NAME, check_same_thread=False)

def init_db():
    with db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS ponds (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                fish_type TEXT,
                fish_count INTEGER DEFAULT 0,
                created_at TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pond_id INTEGER NOT NULL,
                temperature REAL,
                ph REAL,
                oxygen REAL,
                turbidity REAL,
                source TEXT,
                created_at TEXT,
                FOREIGN KEY (pond_id) REFERENCES ponds(id)
            )
        """)
        conn.commit()

def get_ponds():
    with db() as conn:
        return pd.read_sql_query(
            "SELECT * FROM ponds ORDER BY id",
            conn
        )

def add_pond(name, fish_type, fish_count):
    with db() as conn:
        conn.execute(
            "INSERT INTO ponds (name, fish_type, fish_count, created_at) VALUES (?, ?, ?, ?)",
            (name.strip(), fish_type, fish_count, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        conn.commit()

def update_pond(pond_id, name, fish_type, fish_count):
    with db() as conn:
        conn.execute(
            "UPDATE ponds SET name=?, fish_type=?, fish_count=? WHERE id=?",
            (name.strip(), fish_type, fish_count, pond_id)
        )
        conn.commit()

def delete_pond(pond_id):
    with db() as conn:
        conn.execute("DELETE FROM readings WHERE pond_id=?", (pond_id,))
        conn.execute("DELETE FROM ponds WHERE id=?", (pond_id,))
        conn.commit()

def add_reading(pond_id, temperature, ph, oxygen, turbidity, source="Manual"):
    with db() as conn:
        conn.execute("""
            INSERT INTO readings
            (pond_id, temperature, ph, oxygen, turbidity, source, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            pond_id, temperature, ph, oxygen, turbidity,
            source, datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))
        conn.commit()

def get_readings(pond_id=None):
    query = """
        SELECT r.*, p.name AS pond_name
        FROM readings r
        JOIN ponds p ON p.id = r.pond_id
    """
    with db() as conn:
        if pond_id is not None:
            return pd.read_sql_query(
                query + " WHERE r.pond_id=? ORDER BY r.id DESC",
                conn, params=(int(pond_id),)
            )
        return pd.read_sql_query(
            query + " ORDER BY r.id DESC", conn
        )

init_db()

# Create one starter pond only on first launch.
if get_ponds().empty:
    add_pond("Pond 1", "Tilapia", 1000)

# =========================================================
# COLORS AND THEME
# =========================================================

if st.session_state.theme == "light":
    C = {
        "bg": "#EAF5FF",
        "surface": "#FFFFFF",
        "surface2": "#F4FAFF",
        "text": "#173653",
        "muted": "#526F89",
        "primary": "#176FC1",
        "secondary": "#28B9D5",
        "border": "#C9E2F4",
        "sidebar": "#DCEEFF"
    }
else:
    # Light cards and dark readable text intentionally remain.
    C = {
        "bg": "#102C46",
        "surface": "#F4FAFF",
        "surface2": "#E7F4FC",
        "text": "#173653",
        "muted": "#526F89",
        "primary": "#176FC1",
        "secondary": "#28B9D5",
        "border": "#A9D6ED",
        "sidebar": "#173B59"
    }

# =========================================================
# ANIMATED AQUATIC DESIGN
# =========================================================

st.markdown(f"""
<style>
.stApp {{
    background:
      radial-gradient(ellipse at 10% 15%, rgba(40,185,213,.12), transparent 35%),
      radial-gradient(ellipse at 90% 80%, rgba(23,111,193,.10), transparent 35%),
      {C["bg"]};
    color: {C["text"]};
}}

.block-container {{
    max-width: 1500px;
    padding-top: 1.2rem;
    padding-bottom: 3rem;
}}

[data-testid="stSidebar"] {{
    background: {C["sidebar"]};
    border-right: 1px solid {C["border"]};
}}

[data-testid="stSidebar"] * {{
    color: {"#FFFFFF" if st.session_state.theme == "dark" else C["text"]};
}}

h1, h2, h3, h4 {{
    color: {C["text"]} !important;
    font-weight: 800 !important;
}}

p, label, li {{
    color: {C["text"]};
}}

[data-testid="stCaptionContainer"] {{
    color: {C["muted"]} !important;
}}

.aqua-header {{
    position: relative;
    overflow: hidden;
    min-height: 190px;
    padding: 30px 22px 52px;
    margin-bottom: 22px;
    text-align: center;
    border-radius: 25px;
    color: white;
    background: linear-gradient(120deg, #07345B, #0879BD, #24B9D4);
    box-shadow: 0 12px 30px rgba(0,75,130,.20);
}}

.aqua-header h1 {{
    color: white !important;
    font-size: clamp(28px, 4vw, 44px);
    font-weight: 900;
    margin: 0;
}}

.aqua-header p {{
    color: #E7FAFF !important;
    font-size: 15px;
    margin-top: 8px;
}}

.fish {{
    position: absolute;
    font-size: 30px;
    animation: swim 13s linear infinite;
    opacity: .85;
    pointer-events: none;
}}

.fish.one {{
    top: 24px;
    left: -60px;
}}

.fish.two {{
    top: 95px;
    right: -60px;
    animation: swimback 17s linear infinite;
    font-size: 24px;
}}

.fish.three {{
    top: 130px;
    left: -60px;
    animation-duration: 21s;
    font-size: 20px;
}}

@keyframes swim {{
    from {{ transform: translateX(0); }}
    to {{ transform: translateX(115vw); }}
}}

@keyframes swimback {{
    from {{ transform: translateX(0) scaleX(-1); }}
    to {{ transform: translateX(-115vw) scaleX(-1); }}
}}

.wave {{
    position: absolute;
    bottom: 0;
    left: 0;
    width: 200%;
    height: 35px;
    opacity: .55;
    background:
      radial-gradient(ellipse at 50% 100%, #A8F2FF 0 42%, transparent 44%);
    background-size: 100px 45px;
    animation: waveMove 7s linear infinite;
}}

.wave.second {{
    bottom: 7px;
    opacity: .25;
    animation-duration: 11s;
}}

@keyframes waveMove {{
    from {{ transform: translateX(0); }}
    to {{ transform: translateX(-50%); }}
}}

div[data-testid="stMetric"] {{
    background: {C["surface"]};
    border: 1px solid {C["border"]};
    border-radius: 18px;
    padding: 17px;
    box-shadow: 0 5px 18px rgba(15,75,115,.07);
}}

div[data-testid="stMetric"] label,
div[data-testid="stMetric"] [data-testid="stMetricValue"] {{
    color: {C["text"]} !important;
}}

div[data-testid="stMetric"] [data-testid="stMetricValue"] {{
    font-weight: 850;
}}

.stButton > button,
.stDownloadButton > button,
.stFormSubmitButton > button {{
    background: linear-gradient(110deg, #176FC1, #28B9D5);
    color: white !important;
    border: none;
    border-radius: 12px;
    min-height: 44px;
    font-weight: 700;
    transition: .2s ease;
}}

.stButton > button:hover,
.stDownloadButton > button:hover,
.stFormSubmitButton > button:hover {{
    background: linear-gradient(110deg, #10599D, #159DBB);
    transform: translateY(-2px);
}}

.stTextInput input,
.stNumberInput input,
.stTextArea textarea {{
    background: white !important;
    color: #173653 !important;
    border: 1px solid #B8D7EA !important;
    border-radius: 10px !important;
}}

[data-baseweb="select"] > div {{
    background: white !important;
    color: #173653 !important;
    border-radius: 10px !important;
}}

[data-testid="stForm"] {{
    background: {C["surface"]};
    border: 1px solid {C["border"]};
    border-radius: 17px;
    padding: 18px;
}}

[data-testid="stDataFrame"] {{
    border-radius: 14px;
    overflow: hidden;
}}

[data-testid="stPlotlyChart"] {{
    background: {C["surface"]};
    border: 1px solid {C["border"]};
    border-radius: 16px;
    padding: 8px;
}}

[data-testid="stAlert"] {{
    border-radius: 13px;
}}

.aqua-card {{
    background: {C["surface"]};
    border: 1px solid {C["border"]};
    border-radius: 17px;
    padding: 17px;
    margin-bottom: 12px;
    color: #173653;
}}

.aqua-card h3 {{
    color: #176FC1 !important;
}}

div[data-testid="stChatMessage"] {{
    background: {C["surface"]};
    border: 1px solid {C["border"]};
    border-radius: 15px;
}}

hr {{
    border-color: {C["border"]} !important;
}}

@media(max-width: 700px) {{
    .block-container {{
        padding-left: .7rem;
        padding-right: .7rem;
    }}
    .aqua-header {{
        min-height: 165px;
        padding: 25px 10px 45px;
        border-radius: 17px;
    }}
    .fish {{
        font-size: 21px;
    }}
    div[data-testid="stMetric"] {{
        padding: 11px;
    }}
}}
</style>
""", unsafe_allow_html=True)

# =========================================================
# HEADER AND TOP CONTROLS
# =========================================================

top1, top2, top3 = st.columns([5, 2, 2])

with top2:
    language = st.selectbox(
        "🌐 Language",
        ["العربية", "English"],
        index=0 if st.session_state.language == "ar" else 1,
        key="language_control"
    )
    selected_language = "ar" if language == "العربية" else "en"
    if selected_language != st.session_state.language:
        st.session_state.language = selected_language
        st.rerun()

with top3:
    theme_text = "🌙" if st.session_state.theme == "light" else "☀️"
    if st.button(theme_text + " " + tr("dark" if st.session_state.theme == "light" else "light"), use_container_width=True):
        st.session_state.theme = (
            "dark" if st.session_state.theme == "light" else "light"
        )
        st.rerun()

st.markdown("""
<div class="aqua-header">
    <div class="fish one">🐠</div>
    <div class="fish two">🐟</div>
    <div class="fish three">🐡</div>
    <h1>🐟 AquaSmart AI</h1>
    <p>Smart Monitoring • Healthier Fish • Sustainable Future</p>
    <div class="wave"></div>
    <div class="wave second"></div>
</div>
""", unsafe_allow_html=True)

# =========================================================
# SIDEBAR
# =========================================================

# =========================================================
# SIDEBAR
# =========================================================

pages = {
    "dashboard": "📊 " + tr("dashboard"),
    "ponds": "🐟 " + tr("ponds"),
    "monitoring": "💧 " + tr("monitoring"),
    "ai": "🧠 " + tr("ai"),
    "chat": "🤖 " + tr("chat"),
    "feeding": "🍽️ " + tr("feeding"),
    "alerts": "🚨 " + tr("alerts"),
    "reports": "📄 " + tr("reports"),
    "about": "ℹ️ " + tr("about")
}

with st.sidebar:
    st.markdown("# 🐟 AquaSmart AI")
    st.caption(tr("welcome"))
    st.divider()

    page_key = st.radio(
        tr("navigation"),
        options=list(pages.keys()),
        format_func=lambda key: pages[key],
        key="selected_page"
    )
    
# =========================================================
# PAGE FUNCTIONS AND AQUASMART AI LOGIC
# =========================================================

def analyze_reading(row):
    issues = []

    if row["oxygen"] < 5:
        issues.append(tr("oxygen_low"))

    if row["temperature"] > 32:
        issues.append(tr("temp_high"))
    elif row["temperature"] < 20:
        issues.append(tr("temp_low"))

    if row["ph"] < 6.5 or row["ph"] > 9:
        issues.append(tr("ph_issue"))

    if row["turbidity"] > 50:
        issues.append(tr("turbidity_high"))

    return issues


def get_latest_pond_reading(pond_id):
    data = get_readings(pond_id)

    if data.empty:
        return None

    return data.iloc[0]


def answer_question(question):
    q = question.lower()
    ar = st.session_state.language == "ar"

    ponds = get_ponds()
    readings = get_readings()

    if any(x in q for x in ["مرحبا", "السلام", "اهلا", "hello", "hi"]):
        return "أهلًا بك في AquaSmart AI 🐟" if ar else "Welcome to AquaSmart AI! 🐟"

    if any(x in q for x in ["حوض", "أحواض", "pond"]):
        if ar:
            return f"عدد الأحواض المسجلة حاليًا هو {len(ponds)} حوضًا."
        return f"There are currently {len(ponds)} registered ponds."

    if any(x in q for x in ["أكسجين", "oxygen", "o2"]):
        if readings.empty:
            return tr("no_data")

        latest = readings.iloc[0]
        value = latest["oxygen"]

        if value < 5:
            return f"الأكسجين في {latest['pond_name']} منخفض ({value}). راجعي التهوية وأعيدي القياس." if ar else f"Oxygen in {latest['pond_name']} is low ({value}). Review aeration and measure again."

        return f"آخر قراءة للأكسجين هي {value}." if ar else f"The latest oxygen reading is {value}."

    if any(x in q for x in ["حرارة", "درجة الحرارة", "temperature"]):
        if readings.empty:
            return tr("no_data")

        latest = readings.iloc[0]
        return f"آخر درجة حرارة مسجلة هي {latest['temperature']} °C في {latest['pond_name']}." if ar else f"Latest temperature is {latest['temperature']} °C in {latest['pond_name']}."

    if any(x in q for x in ["ph", "حموضة"]):
        if readings.empty:
            return tr("no_data")

        latest = readings.iloc[0]
        return f"آخر قراءة pH هي {latest['ph']}." if ar else f"The latest pH reading is {latest['ph']}."

    if any(x in q for x in ["علف", "تغذية", "feed"]):
        return "كمية العلف تعتمد على عدد الأسماك ومتوسط وزنها ونوعها ومرحلة نموها. استخدمي قسم التغذية الذكية، وراجعي المعدل مع متخصص." if ar else "Feed quantity depends on fish count, average weight, species and growth stage. Use Smart Feeding and verify the rate with a specialist."

    if any(x in q for x in ["مشكلة", "تنبيه", "مشاكل", "alert", "problem"]):
        if readings.empty:
            return tr("no_data")

        issues = analyze_reading(readings.iloc[0])

        if issues:
            return "الملاحظات على أحدث قراءة:\n" + "\n".join("• " + x for x in issues)

        return tr("no_alerts")

    return (
        "أقدر أساعدك في فهم قراءات المياه والأحواض والتغذية. اسأليني عن الأكسجين أو الحرارة أو pH أو التنبيهات."
        if ar else
        "I can help with water readings, ponds and feeding. Ask about oxygen, temperature, pH or alerts."
    )


# =========================================================
# DASHBOARD
# =========================================================

if page_key == "dashboard":

    st.title("📊 " + tr("overview"))

    ponds = get_ponds()
    readings = get_readings()

    total_ponds = len(ponds)
    total_readings = len(readings)

    alert_count = 0

    if not readings.empty:
        latest_per_pond = readings.drop_duplicates("pond_id")

        for _, item in latest_per_pond.iterrows():
            if analyze_reading(item):
                alert_count += 1

    healthy = total_ponds - alert_count

    c1, c2, c3 = st.columns(3)

    c1.metric(tr("total_ponds"), total_ponds)
    c2.metric(tr("total_readings"), total_readings)
    c3.metric(tr("healthy_ponds"), healthy)

    st.divider()

    st.subheader("🐟 " + tr("pond_management"))

    if ponds.empty:
        st.info(tr("no_ponds"))
    else:
        for _, pond in ponds.iterrows():

            latest = get_latest_pond_reading(pond["id"])

            with st.container(border=True):
                st.subheader("🐟 " + str(pond["name"]))

                st.write(
                    f"{tr('fish_type')}: {pond['fish_type']} | "
                    f"{tr('fish_count')}: {pond['fish_count']}"
                )

                if latest is None:
                    st.info(tr("no_readings"))
                else:
                    a, b, c, d = st.columns(4)

                    a.metric(tr("temperature"), f"{latest['temperature']} °C")
                    b.metric(tr("ph"), latest["ph"])
                    c.metric(tr("oxygen"), latest["oxygen"])
                    d.metric(tr("turbidity"), latest["turbidity"])

                    issues = analyze_reading(latest)

                    if issues:
                        st.warning(" • ".join(issues))
                    else:
                        st.success(tr("no_alerts"))

    if not readings.empty:
        st.subheader("📈 " + tr("temperature_chart"))

        chart_data = readings.sort_values("created_at")

        fig = px.line(
            chart_data,
            x="created_at",
            y="temperature",
            color="pond_name",
            markers=True,
            labels={
                "created_at": tr("date"),
                "temperature": tr("temperature")
            }
        )

        fig.update_layout(
            template="plotly_white",
            margin=dict(l=15, r=15, t=25, b=15)
        )

        st.plotly_chart(fig, use_container_width=True)


# =========================================================
# POND MANAGEMENT
# =========================================================

elif page_key == "ponds":

    st.title("🐟 " + tr("pond_management"))

    with st.expander("➕ " + tr("add_pond"), expanded=True):

        with st.form("add_pond_form"):

            name = st.text_input(tr("pond_name"))

            fish_type = st.selectbox(
                tr("fish_type"),
                ["Tilapia", "Mullet", "Other"]
            )

            fish_count = st.number_input(
                tr("fish_count"),
                min_value=0,
                value=1000,
                step=100
            )

            submitted = st.form_submit_button(
                tr("save"),
                use_container_width=True
            )

            if submitted:

                if not name.strip():
                    st.error("اكتبي اسم الحوض أولًا.")
                else:
                    try:
                        add_pond(name, fish_type, int(fish_count))
                        st.success(tr("pond_added"))
                        st.rerun()

                    except sqlite3.IntegrityError:
                        st.error(tr("pond_exists"))

    ponds = get_ponds()

    st.subheader("📋 " + tr("pond_details"))

    if not ponds.empty:

        selected_id = st.selectbox(
            tr("choose_pond"),
            ponds["id"].tolist(),
            format_func=lambda x: ponds.loc[
                ponds["id"] == x, "name"
            ].iloc[0]
        )

        selected = ponds[ponds["id"] == selected_id].iloc[0]

        with st.form("edit_pond_form"):

            new_name = st.text_input(
                tr("new_name"),
                value=selected["name"]
            )

            new_type = st.selectbox(
                tr("fish_type"),
                ["Tilapia", "Mullet", "Other"],
                index=["Tilapia", "Mullet", "Other"].index(
                    selected["fish_type"]
                    if selected["fish_type"] in ["Tilapia", "Mullet", "Other"]
                    else "Other"
                )
            )

            new_count = st.number_input(
                tr("fish_count"),
                min_value=0,
                value=int(selected["fish_count"])
            )

            update_button = st.form_submit_button(tr("update"))

            if update_button:
                try:
                    update_pond(
                        selected_id,
                        new_name,
                        new_type,
                        int(new_count)
                    )
                    st.success(tr("saved"))
                    st.rerun()

                except sqlite3.IntegrityError:
                    st.error(tr("pond_exists"))

        if st.button("🗑️ " + tr("delete")):

            st.session_state.confirm_delete = selected_id

        if st.session_state.get("confirm_delete") == selected_id:

            st.warning(tr("delete_confirm"))

            if st.button(tr("yes_delete"), type="primary"):
                delete_pond(selected_id)
                st.session_state.pop("confirm_delete", None)
                st.success(tr("saved"))
                st.rerun()


# =========================================================
# WATER MONITORING
# =========================================================

elif page_key == "monitoring":

    st.title("💧 " + tr("monitoring"))

    ponds = get_ponds()

    if ponds.empty:
        st.warning(tr("no_ponds"))

    else:

        selected_id = st.selectbox(
            tr("choose_pond"),
            ponds["id"].tolist(),
            format_func=lambda x: ponds.loc[
                ponds["id"] == x, "name"
            ].iloc[0]
        )

        with st.form("reading_form"):

            st.subheader("💧 " + tr("add_reading"))

            temperature = st.number_input(
                tr("temperature") + " °C",
                min_value=-5.0,
                max_value=60.0,
                value=28.0
            )

            ph_value = st.number_input(
                "pH",
                min_value=0.0,
                max_value=14.0,
                value=7.5
            )

            oxygen = st.number_input(
                tr("oxygen") + " mg/L",
                min_value=0.0,
                max_value=30.0,
                value=6.0
            )

            turbidity = st.number_input(
                tr("turbidity"),
                min_value=0.0,
                max_value=1000.0,
                value=20.0
            )

            save_reading = st.form_submit_button(tr("save"))

            if save_reading:

                add_reading(
                    selected_id,
                    temperature,
                    ph_value,
                    oxygen,
                    turbidity,
                    "Manual"
                )

                st.success(tr("saved"))
                st.rerun()

        if st.button("🎲 " + tr("demo")):

            add_reading(
                selected_id,
                round(random.uniform(24, 31), 1),
                round(random.uniform(6.8, 8.5), 1),
                round(random.uniform(4, 8), 1),
                round(random.uniform(10, 60), 1),
                "Demo"
            )

            st.warning(tr("demo_warning"))
            st.rerun()

        history = get_readings(selected_id)

        st.subheader("📋 " + tr("history"))

        if history.empty:
            st.info(tr("no_readings"))
        else:
            st.dataframe(
                history,
                use_container_width=True,
                hide_index=True
            )


# =========================================================
# AI ANALYSIS
# =========================================================

elif page_key == "ai":

    st.title("🧠 " + tr("ai"))

    ponds = get_ponds()

    if ponds.empty:
        st.info(tr("no_ponds"))

    else:

        selected_id = st.selectbox(
            tr("choose_pond"),
            ponds["id"].tolist(),
            format_func=lambda x: ponds.loc[
                ponds["id"] == x, "name"
            ].iloc[0],
            key="analysis_pond"
        )

        latest = get_latest_pond_reading(selected_id)

        if latest is None:
            st.info(tr("no_readings"))

        else:

            st.subheader("🔍 " + tr("analysis"))

            issues = analyze_reading(latest)

            if issues:
                st.warning(tr("attention"))

                for issue in issues:
                    st.write("⚠️ " + issue)

                st.info(tr("check_water"))

            else:
                st.success(tr("normal"))
                st.write(tr("no_alerts"))

            st.caption(tr("ai_note"))


# =========================================================
# CHAT ASSISTANT
# =========================================================

elif page_key == "chat":

    st.title("🤖 " + tr("chat_title"))

    st.info(tr("assistant_note"))

    if st.button("🗑️ " + tr("clear_chat")):
        st.session_state.chat_history = []
        st.rerun()

    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):
            st.write(message["content"])

    question = st.chat_input(tr("chat_hint"))

    if question:

        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })

        response = answer_question(question)

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": response
        })

        st.rerun()

    # Browser speech output for the latest assistant reply
    if st.session_state.chat_history:

        last = st.session_state.chat_history[-1]

        if last["role"] == "assistant":

            import json

            speech_text = json.dumps(
                last["content"],
                ensure_ascii=False
            )

            speech_lang = (
                "ar-EG"
                if st.session_state.language == "ar"
                else "en-US"
            )

            st.components.v1.html(
                f"""
                <button onclick="speakReply()"
                    style="
                    background:#176FC1;
                    color:white;
                    border:0;
                    border-radius:12px;
                    padding:12px 20px;
                    font-size:15px;
                    cursor:pointer;">
                    🔊 Read Answer Aloud
                </button>

                <script>
                function speakReply() {{
                    const text = {speech_text};
                    const utterance = new SpeechSynthesisUtterance(text);
                    utterance.lang = "{speech_lang}";
                    utterance.rate = 0.85;
                    window.speechSynthesis.cancel();
                    window.speechSynthesis.speak(utterance);
                }}
                </script>
                """,
                height=65
            )


# =========================================================
# SMART FEEDING
# =========================================================

elif page_key == "feeding":

    st.title("🍽️ " + tr("feeding"))

    ponds = get_ponds()

    if ponds.empty:
        st.info(tr("no_ponds"))

    else:

        selected_id = st.selectbox(
            tr("choose_pond"),
            ponds["id"].tolist(),
            format_func=lambda x: ponds.loc[
                ponds["id"] == x, "name"
            ].iloc[0],
            key="feeding_pond"
        )

        pond = ponds[ponds["id"] == selected_id].iloc[0]

        st.write(
            f"{tr('fish_count')}: {pond['fish_count']}"
        )

        avg_weight = st.number_input(
            tr("weight"),
            min_value=0.1,
            value=100.0
        )

        feeding_rate = st.number_input(
            tr("rate"),
            min_value=0.1,
            max_value=10.0,
            value=2.0
        )

        if st.button(tr("calculate")):

            biomass = pond["fish_count"] * avg_weight / 1000
            feed = biomass * feeding_rate / 100

            st.metric(
                tr("biomass"),
                f"{biomass:.2f} kg"
            )

            st.metric(
                tr("feed_amount"),
                f"{feed:.2f} kg/day"
            )

            st.warning(tr("feed_expert"))


# =========================================================
# ALERTS CENTER
# =========================================================

elif page_key == "alerts":

    st.title("🚨 " + tr("alerts"))

    readings = get_readings()

    if readings.empty:
        st.info(tr("no_data"))

    else:

        latest_per_pond = readings.drop_duplicates("pond_id")

        found = False

        for _, item in latest_per_pond.iterrows():

            issues = analyze_reading(item)

            if issues:

                found = True

                st.error("🐟 " + item["pond_name"])

                for issue in issues:
                    st.write("⚠️ " + issue)

        if not found:
            st.success(tr("no_alerts"))


# =========================================================
# REPORTS
# =========================================================

elif page_key == "reports":

    st.title("📄 " + tr("report"))

    readings = get_readings()

    if readings.empty:
        st.info(tr("no_data"))

    else:

        st.dataframe(
            readings,
            use_container_width=True,
            hide_index=True
        )

        csv_data = readings.to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            label="📥 " + tr("download"),
            data=csv_data,
            file_name="AquaSmart_Report.csv",
            mime="text/csv",
            use_container_width=True
        )


# =========================================================
# ABOUT
# =========================================================

elif page_key == "about":

    st.title("ℹ️ AquaSmart AI")

    st.write(tr("about_text"))

    st.info(tr("prototype"))

    st.markdown("""
    ### 🐟 AquaSmart AI
    **Smart Monitoring • Healthier Fish • Sustainable Future**
    """)

    st.caption(
        "AquaSmart AI | Smart Fish Farm Management System"
    )

# =========================================================
# FOOTER
# =========================================================

st.divider()

st.caption(
    "🐟 AquaSmart AI | Smart Monitoring • Healthier Fish • Sustainable Future"
)




