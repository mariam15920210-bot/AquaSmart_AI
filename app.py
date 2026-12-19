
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
