
import sqlite3
from datetime import datetime

import pandas as pd
import plotly.express as px
import streamlit as st

# ============================================================
# AQUASMART AI
# Smart Multi-Pond Fish Farm Management System
# ============================================================

st.set_page_config(
    page_title="AquaSmart AI",
    page_icon="🐟",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB_NAME = "aquasmart.db"

# ============================================================
# LANGUAGE
# ============================================================

LANG = {
    "ar": {
        "dashboard": "لوحة التحكم",
        "ponds": "إدارة الأحواض",
        "monitoring": "مراقبة المياه",
        "analysis": "تحليل الذكاء الاصطناعي",
        "assistant": "المساعد الذكي",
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
        "select_pond": "اختاري الحوض",
        "all_ponds": "كل الأحواض",
        "add_pond": "إضافة حوض جديد",
        "pond_name": "اسم الحوض",
        "fish_type": "نوع الأسماك",
        "fish_count": "عدد الأسماك",
        "pond_area": "مساحة الحوض (م²)",
        "notes": "ملاحظات",
        "save": "حفظ",
        "delete": "حذف الحوض",
        "edit": "تعديل بيانات الحوض",
        "latest": "أحدث القراءات",
        "history": "سجل القراءات",
        "add_reading": "إضافة قراءة مياه",
        "manual": "قراءة يدوية",
        "demo": "قراءة تجريبية",
        "saved": "تم الحفظ بنجاح",
        "date": "التاريخ والوقت",
        "source": "المصدر",
        "status": "الحالة",
        "normal": "طبيعي مبدئيًا",
        "warning": "يحتاج إلى مراجعة",
        "no_data": "لا توجد بيانات حتى الآن",
        "no_ponds": "أضيفي حوضًا أولًا للبدء",
        "assistant_title": "اسألي مساعد AquaSmart AI",
        "assistant_hint": "اكتبي سؤالك عن الأحواض أو المياه أو التغذية...",
        "weight": "متوسط وزن السمكة (جرام)",
        "rate": "معدل التغذية (%)",
        "calculate": "احسبي كمية العلف",
        "biomass": "الكتلة الحيوية التقديرية",
        "feed_amount": "كمية العلف التقديرية",
        "download": "تحميل التقرير CSV",
        "refresh": "تحديث البيانات",
        "welcome": "مراقبة ذكية • أسماك أكثر صحة • مستقبل مستدام",
        "light": "الوضع الفاتح",
        "dark": "الوضع الداكن",
        "recommendation": "التوصية",
        "delete_confirm": "هل أنتِ متأكدة من حذف الحوض وكل قراءاته؟",
        "cancel": "إلغاء",
        "update": "تحديث",
        "ai_note": "التحليل الحالي يعتمد على قواعد مبدئية وليس نموذج تعلم آلي مدربًا.",
        "prototype": "النموذج الحالي تجريبي، ويمكن ربطه بحساسات ESP32 مستقبلًا بعد إعداد الاتصال الفعلي.",
        "hardware": "حالة الأجهزة",
        "not_connected": "الحساسات غير متصلة",
        "no_alerts": "لا توجد تنبيهات حالية",
        "water_chart": "تغير مؤشرات جودة المياه",
        "pond_comparison": "مقارنة الأحواض",
        "report": "تقرير المزرعة",
        "clear_chat": "مسح المحادثة",
        "question": "اكتبي سؤالك",
        "send": "إرسال",
        "fish": "نوع السمك",
        "tilapia": "بلطي",
        "mullet": "بوري",
        "other": "أخرى",
        "enter_name": "اكتبي اسم الحوض أولًا",
        "duplicate": "اسم الحوض موجود بالفعل",
        "pond_added": "تمت إضافة الحوض بنجاح",
        "reading_saved": "تم حفظ القراءة بنجاح",
        "no_readings": "لا توجد قراءات لهذا الحوض",
        "temperature_issue": "درجة الحرارة خارج النطاق المبدئي.",
        "oxygen_issue": "الأكسجين الذائب منخفض.",
        "ph_issue": "قيمة pH خارج النطاق المبدئي.",
        "turbidity_issue": "عكارة المياه مرتفعة.",
        "check_water": "راجعي جودة المياه وكرري القياس.",
        "expert": "استشيري متخصصًا قبل اتخاذ قرارات تشغيلية.",
        "pond_details": "بيانات الحوض",
        "farm_report": "تقرير المزرعة",
        "demo_warning": "القراءات التجريبية ليست قياسات حقيقية.",
    },

    "en": {
        "dashboard": "Dashboard",
        "ponds": "Pond Management",
        "monitoring": "Water Monitoring",
        "analysis": "AI Analysis",
        "assistant": "AI Assistant",
        "feeding": "Smart Feeding",
        "alerts": "Alerts Center",
        "reports": "Reports",
        "about": "About Project",
        "overview": "Farm Overview",
        "total_ponds": "Total Ponds",
        "total_readings": "Total Readings",
        "healthy_ponds": "Ponds without current alerts",
        "temperature": "Temperature",
        "ph": "pH Level",
        "oxygen": "Dissolved Oxygen",
        "turbidity": "Turbidity",
        "pond": "Pond",
        "select_pond": "Select Pond",
        "all_ponds": "All Ponds",
        "add_pond": "Add New Pond",
        "pond_name": "Pond Name",
        "fish_type": "Fish Species",
        "fish_count": "Estimated Fish Count",
        "pond_area": "Pond Area (m²)",
        "notes": "Notes",
        "save": "Save",
        "delete": "Delete Pond",
        "edit": "Edit Pond",
        "latest": "Latest Readings",
        "history": "Reading History",
        "add_reading": "Add Water Reading",
        "manual": "Manual Reading",
        "demo": "Demo Reading",
        "saved": "Saved successfully",
        "date": "Date and Time",
        "source": "Source",
        "status": "Status",
        "normal": "Preliminarily Normal",
        "warning": "Needs Review",
        "no_data": "No data available yet",
        "no_ponds": "Add a pond to get started",
        "assistant_title": "Ask AquaSmart AI",
        "assistant_hint": "Ask about ponds, water quality or feeding...",
        "weight": "Average Fish Weight (g)",
        "rate": "Feeding Rate (%)",
        "calculate": "Calculate Feed",
        "biomass": "Estimated Biomass",
        "feed_amount": "Estimated Feed Amount",
        "download": "Download CSV Report",
        "refresh": "Refresh Data",
        "welcome": "Smart Monitoring • Healthier Fish • Sustainable Future",
        "light": "Light Mode",
        "dark": "Dark Mode",
        "recommendation": "Recommendation",
        "delete_confirm": "Are you sure you want to delete this pond and its readings?",
        "cancel": "Cancel",
        "update": "Update",
        "ai_note": "Current analysis uses preliminary rules, not a trained machine learning model.",
        "prototype": "This is a demo prototype. ESP32 sensors can be connected in a future version after configuring the actual connection.",
        "hardware": "Hardware Status",
        "not_connected": "Sensors are not connected",
        "no_alerts": "No current alerts",
        "water_chart": "Water Quality Trends",
        "pond_comparison": "Pond Comparison",
        "report": "Farm Report",
        "clear_chat": "Clear Chat",
        "question": "Write your question",
        "send": "Send",
        "fish": "Fish Species",
        "tilapia": "Tilapia",
        "mullet": "Mullet",
        "other": "Other",
        "enter_name": "Please enter a pond name first",
        "duplicate": "A pond with this name already exists",
        "pond_added": "Pond added successfully",
        "reading_saved": "Reading saved successfully",
        "no_readings": "No readings for this pond",
        "temperature_issue": "Temperature is outside the preliminary range.",
        "oxygen_issue": "Dissolved oxygen is low.",
        "ph_issue": "pH is outside the preliminary range.",
        "turbidity_issue": "Water turbidity is high.",
        "check_water": "Review water quality and repeat the measurement.",
        "expert": "Consult a specialist before operational decisions.",
        "pond_details": "Pond Details",
        "farm_report": "Farm Report",
        "demo_warning": "Demo readings are not real measurements.",
    }
}


def tr(key):
    return LANG[st.session_state.language].get(key, key)


if "language" not in st.session_state:
    st.session_state.language = "ar"

if "theme" not in st.session_state:
    st.session_state.theme = "light"

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# ============================================================
# DATABASE
# ============================================================

def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)


def init_database():
    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS ponds (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                fish_type TEXT DEFAULT 'Tilapia',
                fish_count INTEGER DEFAULT 0,
                area REAL DEFAULT 0,
                notes TEXT DEFAULT '',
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


def load_ponds():
    with get_connection() as conn:
        return pd.read_sql_query(
            "SELECT * FROM ponds ORDER BY id",
            conn
        )


def load_readings(pond_id=None):
    query = """
        SELECT
            r.*,
            p.name AS pond_name
        FROM readings r
        JOIN ponds p ON p.id = r.pond_id
    """

    with get_connection() as conn:

        if pond_id is not None:
            return pd.read_sql_query(
                query + " WHERE r.pond_id = ? ORDER BY r.id DESC",
                conn,
                params=(int(pond_id),)
            )

        return pd.read_sql_query(
            query + " ORDER BY r.id DESC",
            conn
        )


def insert_pond(name, fish_type, fish_count, area, notes):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO ponds
            (name, fish_type, fish_count, area, notes, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            name.strip(),
            fish_type,
            int(fish_count),
            float(area),
            notes.strip(),
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))
        conn.commit()


def update_pond(pond_id, name, fish_type, fish_count, area, notes):
    with get_connection() as conn:
        conn.execute("""
            UPDATE ponds
            SET name = ?,
                fish_type = ?,
                fish_count = ?,
                area = ?,
                notes = ?
            WHERE id = ?
        """, (
            name.strip(),
            fish_type,
            int(fish_count),
            float(area),
            notes.strip(),
            int(pond_id)
        ))
        conn.commit()


def delete_pond(pond_id):
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM readings WHERE pond_id = ?",
            (int(pond_id),)
        )

        conn.execute(
            "DELETE FROM ponds WHERE id = ?",
            (int(pond_id),)
        )

        conn.commit()


def insert_reading(
    pond_id,
    temperature,
    ph_value,
    oxygen,
    turbidity,
    source
):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO readings
            (
                pond_id,
                temperature,
                ph,
                oxygen,
                turbidity,
                source,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            int(pond_id),
            float(temperature),
            float(ph_value),
            float(oxygen),
            float(turbidity),
            source,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

        conn.commit()


init_database()


# ============================================================
# AQUASMART ANALYSIS
# ============================================================

def analyze_reading(row):

    issues = []

    if float(row["oxygen"]) < 5:
        issues.append(tr("oxygen_issue"))

    if (
        float(row["temperature"]) < 20
        or float(row["temperature"]) > 32
    ):
        issues.append(tr("temperature_issue"))

    if (
        float(row["ph"]) < 6.5
        or float(row["ph"]) > 9
    ):
        issues.append(tr("ph_issue"))

    if float(row["turbidity"]) > 50:
        issues.append(tr("turbidity_issue"))

    return issues


def get_latest_reading(pond_id):
    data = load_readings(pond_id)

    if data.empty:
        return None

    return data.iloc[0]


def get_pond_alerts():
    ponds = load_ponds()
    alerts = []

    for _, pond in ponds.iterrows():

        latest = get_latest_reading(pond["id"])

        if latest is None:
            continue

        issues = analyze_reading(latest)

        for issue in issues:
            alerts.append({
                "pond": pond["name"],
                "issue": issue,
                "date": latest["created_at"]
            })

    return alerts


# ============================================================
# COLORS AND DESIGN
# ============================================================

if st.session_state.theme == "light":

    BG = "#EAF5FC"
    PANEL = "#FFFFFF"
    TEXT = "#173B56"
    MUTED = "#5B7890"
    BORDER = "#CDE2F0"
    SIDEBAR = "#DCEEFF"

else:

    BG = "#102C46"
    PANEL = "#173B59"
    TEXT = "#F0F8FF"
    MUTED = "#B6D0E2"
    BORDER = "#315A78"
    SIDEBAR = "#0B2238"


st.markdown(
    f"""
    <style>

    .stApp {{
        background:
            radial-gradient(
                circle at 10% 15%,
                rgba(40,185,213,.12),
                transparent 35%
            ),
            radial-gradient(
                circle at 90% 80%,
                rgba(23,111,193,.10),
                transparent 35%
            ),
            {BG};
        color: {TEXT};
    }}

    .block-container {{
        max-width: 1450px;
        padding-top: 1.1rem;
        padding-bottom: 3rem;
    }}

    [data-testid="stSidebar"] {{
        background: {SIDEBAR};
        border-right: 1px solid {BORDER};
    }}

    [data-testid="stSidebar"] * {{
        color: {"#FFFFFF" if st.session_state.theme == "dark" else TEXT};
    }}

    h1, h2, h3, h4 {{
        color: {TEXT} !important;
        font-weight: 800 !important;
    }}

    p, label, li {{
        color: {TEXT};
    }}

    [data-testid="stCaptionContainer"] {{
        color: {MUTED} !important;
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
        background: linear-gradient(
            120deg,
            #07345B,
            #0879BD,
            #24B9D4
        );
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
            radial-gradient(
                ellipse at 50% 100%,
                #A8F2FF 0 42%,
                transparent 44%
            );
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
        background: {PANEL};
        border: 1px solid {BORDER};
        border-radius: 18px;
        padding: 17px;
        box-shadow: 0 5px 18px rgba(15,75,115,.07);
    }}

    div[data-testid="stMetric"] label,
    div[data-testid="stMetric"] [data-testid="stMetricValue"] {{
        color: {TEXT} !important;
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
        background: {PANEL};
        border: 1px solid {BORDER};
        border-radius: 17px;
        padding: 18px;
    }}

    [data-testid="stDataFrame"] {{
        border-radius: 14px;
        overflow: hidden;
    }}

    [data-testid="stPlotlyChart"] {{
        background: {PANEL};
        border: 1px solid {BORDER};
        border-radius: 16px;
        padding: 8px;
    }}

    [data-testid="stAlert"] {{
        border-radius: 13px;
    }}

    .aqua-card {{
        background: {PANEL};
        border: 1px solid {BORDER};
        border-radius: 17px;
        padding: 17px;
        margin-bottom: 12px;
        color: {TEXT};
    }}

    .app-footer {{
        text-align: center;
        padding: 25px;
        margin-top: 35px;
        border-top: 1px solid {BORDER};
        color: {MUTED};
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
    """,
    unsafe_allow_html=True
)


# ============================================================
# HEADER AND LANGUAGE / THEME CONTROLS
# ============================================================

top1, top2, top3 = st.columns([5, 2, 2])

with top2:

    language = st.selectbox(
        "🌐 Language",
        ["العربية", "English"],
                index=0 if st.session_state.language == "ar" else 1,
        key="language_control"
    )

    new_language = "ar" if language == "العربية" else "en"

    if new_language != st.session_state.language:
        st.session_state.language = new_language
        st.rerun()


with top3:

    theme_label = (
        "🌙 " + tr("dark")
        if st.session_state.theme == "light"
        else "☀️ " + tr("light")
    )

    if st.button(theme_label, use_container_width=True):

        st.session_state.theme = (
            "dark"
            if st.session_state.theme == "light"
            else "light"
        )

        st.rerun()


st.markdown(
    """
    <div class="aqua-header">

        <div class="fish one">🐠</div>
        <div class="fish two">🐟</div>
        <div class="fish three">🐡</div>

        <h1>🐟 AquaSmart AI</h1>

        <p>
            Smart Monitoring • Healthier Fish • Sustainable Future
        </p>

        <div class="wave"></div>
        <div class="wave second"></div>

    </div>
    """,
    unsafe_allow_html=True
)


# ============================================================
# NAVIGATION
# ============================================================

pages = {
    "dashboard": "📊 " + tr("dashboard"),
    "ponds": "🐟 " + tr("ponds"),
    "monitoring": "💧 " + tr("monitoring"),
    "analysis": "🧠 " + tr("analysis"),
    "assistant": "🤖 " + tr("assistant"),
    "feeding": "🍽️ " + tr("feeding"),
    "alerts": "🚨 " + tr("alerts"),
    "reports": "📄 " + tr("reports"),
    "about": "ℹ️ " + tr("about")
}

with st.sidebar:

    st.markdown("# 🐟 AquaSmart AI")
    st.caption(tr("welcome"))
    st.divider()

    current_page = st.radio(
        "Navigation",
        options=list(pages.keys()),
        format_func=lambda key: pages[key],
        key="selected_page"
    )

    st.divider()

    st.caption("💧 AquaSmart AI")
    st.caption("Prototype Version 2.0")


# ============================================================
# LOAD DATA
# ============================================================

ponds_df = load_ponds()
readings_df = load_readings()


def show_section_title(title, subtitle):

    st.markdown(f"## {title}")
    st.caption(subtitle)
    st.markdown("---")


def show_reading_metrics(row):

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "🌡️ " + tr("temperature"),
        f"{row['temperature']} °C"
    )

    col2.metric(
        "🧪 " + tr("ph"),
        f"{row['ph']}"
    )

    col3.metric(
        "💨 " + tr("oxygen"),
        f"{row['oxygen']} mg/L"
    )

    col4.metric(
        "🌊 " + tr("turbidity"),
        f"{row['turbidity']} NTU"
    )


# ============================================================
# PAGE 1 — DASHBOARD
# ============================================================

if current_page == "dashboard":

    show_section_title(
        "📊 " + tr("overview"),
        "AquaSmart AI — Smart Fish Farm Management"
    )

    ponds_df = load_ponds()
    readings_df = load_readings()

    alerts = get_pond_alerts()

    healthy_count = max(
        len(ponds_df) - len({
            item["pond"] for item in alerts
        }),
        0
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "🐟 " + tr("total_ponds"),
        len(ponds_df)
    )

    col2.metric(
        "💧 " + tr("total_readings"),
        len(readings_df)
    )

    col3.metric(
        "✅ " + tr("healthy_ponds"),
        healthy_count
    )

    st.markdown("### " + tr("latest"))

    if readings_df.empty:

        st.info(tr("no_data"))

    else:

        latest = readings_df.iloc[0]

        st.markdown(
            f"### 🐠 {latest['pond_name']}"
        )

        show_reading_metrics(latest)

        latest_issues = analyze_reading(latest)

        if latest_issues:

            for issue in latest_issues:
                st.warning(issue)

        else:

            st.success(tr("normal"))

        st.caption(
            f"{tr('date')}: {latest['created_at']}"
        )

    st.markdown("---")

    st.markdown("### 📈 " + tr("pond_comparison"))

    if not readings_df.empty:

        latest_per_pond = (
            readings_df
            .sort_values("created_at")
            .groupby("pond_name")
            .tail(1)
        )

        fig = px.bar(
            latest_per_pond,
            x="pond_name",
            y="oxygen",
            color="pond_name",
            title=tr("oxygen")
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:

        st.info(tr("no_data"))

    st.info(
        "🔌 " + tr("hardware") + ": " + tr("not_connected")
    )
    # ============================================================
# PAGE 2 — POND MANAGEMENT
# ============================================================

elif current_page == "ponds":

    show_section_title(
        "🐟 " + tr("ponds"),
        "Manage all fish ponds in your farm."
    )

    ponds_df = load_ponds()

    tab1, tab2 = st.tabs([
        "➕ Add New Pond",
        "📋 Manage Ponds"
    ])

    # --------------------------------------------------------
    # ADD NEW POND
    # --------------------------------------------------------

    with tab1:

        st.markdown("### 🐠 Add a New Fish Pond")

        with st.form("add_pond_form"):

            pond_name = st.text_input(
                "Pond Name",
                placeholder="Example: Pond 1"
            )

            pond_area = st.number_input(
                "Pond Area (m²)",
                min_value=1.0,
                value=1000.0,
                step=100.0
            )

            fish_type = st.selectbox(
                "Fish Type",
                [
                    "Tilapia",
                    "Mullet",
                    "Tobar",
                    "Carp",
                    "Other"
                ]
            )

            fish_count = st.number_input(
                "Number of Fish",
                min_value=1,
                value=1000,
                step=100
            )

            average_weight = st.number_input(
                "Average Fish Weight (g)",
                min_value=1.0,
                value=100.0,
                step=10.0
            )

            submitted = st.form_submit_button(
                "➕ Add Pond",
                use_container_width=True
            )

            if submitted:

                if not pond_name.strip():

                    st.error("Please enter a pond name.")

                else:

                    conn = sqlite3.connect(DB_NAME)
                    cursor = conn.cursor()

                    cursor.execute(
                        """
                        INSERT INTO ponds
                        (name, area, fish_type, fish_count, average_weight)
                        VALUES (?, ?, ?, ?, ?)
                        """,
                        (
                            pond_name.strip(),
                            pond_area,
                            fish_type,
                            fish_count,
                            average_weight
                        )
                    )

                    conn.commit()
                    conn.close()

                    st.success("Pond added successfully! 🐟")
                    st.rerun()

    # --------------------------------------------------------
    # MANAGE EXISTING PONDS
    # --------------------------------------------------------

    with tab2:

        st.markdown("### 📋 Your Fish Ponds")

        if ponds_df.empty:

            st.info("No ponds have been added yet.")

        else:

            for _, pond in ponds_df.iterrows():

                with st.expander(
                    f"🐟 {pond['name']} — {pond['fish_type']}"
                ):

                    col1, col2 = st.columns(2)

                    col1.metric(
                        "Area",
                        f"{pond['area']} m²"
                    )

                    col2.metric(
                        "Fish Count",
                        int(pond['fish_count'])
                    )

                    st.write(
                        f"**Average Weight:** "
                        f"{pond['average_weight']} g"
                    )

                    st.write(
                        f"**Pond ID:** {pond['id']}"
                    )

                    st.markdown("---")

                    if st.button(
                        "🗑️ Delete Pond",
                        key=f"delete_pond_{pond['id']}"
                    ):

                        conn = sqlite3.connect(DB_NAME)
                        cursor = conn.cursor()

                        cursor.execute(
                            "DELETE FROM readings WHERE pond_id = ?",
                            (int(pond['id']),)
                        )

                        cursor.execute(
                            "DELETE FROM ponds WHERE id = ?",
                            (int(pond['id']),)
                        )

                        conn.commit()
                        conn.close()

                        st.success("Pond deleted successfully.")
                        st.rerun()


# ============================================================
# PAGE 3 — WATER MONITORING
# ============================================================

elif current_page == "monitoring":

    show_section_title(
        "💧 " + tr("monitoring"),
        "Record and review water quality measurements."
    )

    ponds_df = load_ponds()

    if ponds_df.empty:

        st.warning(
            "Please add a pond before recording measurements."
        )

    else:

        pond_choices = {
            f"{row['name']} (ID: {row['id']})": int(row['id'])
            for _, row in ponds_df.iterrows()
        }

        st.markdown("### 💧 Add Water Measurements")

        with st.form("water_reading_form"):

            selected_pond = st.selectbox(
                "Select Pond",
                list(pond_choices.keys())
            )

            col1, col2 = st.columns(2)

            with col1:

                temperature = st.number_input(
                    "🌡️ Temperature (°C)",
                    min_value=0.0,
                    max_value=50.0,
                    value=25.0,
                    step=0.5
                )

                ph = st.number_input(
                    "🧪 pH Level",
                    min_value=0.0,
                    max_value=14.0,
                    value=7.0,
                    step=0.1
                )

            with col2:

                oxygen = st.number_input(
                    "💨 Dissolved Oxygen (mg/L)",
                    min_value=0.0,
                    max_value=30.0,
                    value=6.0,
                    step=0.1
                )

                turbidity = st.number_input(
                    "🌊 Turbidity (NTU)",
                    min_value=0.0,
                    max_value=1000.0,
                    value=10.0,
                    step=1.0
                )

            save_reading = st.form_submit_button(
                "💾 Save Reading",
                use_container_width=True
            )

            if save_reading:

                pond_id = pond_choices[selected_pond]

                conn = sqlite3.connect(DB_NAME)
                cursor = conn.cursor()

                cursor.execute(
                    """
                    INSERT INTO readings
                    (
                        pond_id,
                        temperature,
                        ph,
                        oxygen,
                        turbidity,
                        source,
                        created_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        pond_id,
                        temperature,
                        ph,
                        oxygen,
                        turbidity,
                        "Manual",
                        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    )
                )

                conn.commit()
                conn.close()

                st.success("Water measurement saved successfully! 💧")
                st.rerun()

    st.markdown("---")

    st.markdown("### 📊 Measurement History")

    readings_df = load_readings()

    if readings_df.empty:

        st.info("No water measurements available.")

    else:

        display_columns = [
            "pond_name",
            "temperature",
            "ph",
            "oxygen",
            "turbidity",
            "source",
            "created_at"
        ]

        available_columns = [
            col for col in display_columns
            if col in readings_df.columns
        ]

        st.dataframe(
            readings_df[available_columns],
            use_container_width=True,
            hide_index=True
        )

        st.markdown("### 📈 Water Quality Trends")

        selected_metric = st.selectbox(
            "Choose measurement",
            [
                "temperature",
                "ph",
                "oxygen",
                "turbidity"
            ]
        )

        fig = px.line(
            readings_df.sort_values("created_at"),
            x="created_at",
            y=selected_metric,
            color="pond_name",
            markers=True,
            title=f"{selected_metric.title()} History"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )
# ============================================================
# PAGE 4 — AI ANALYSIS
# ============================================================

elif current_page == "analysis":

    show_section_title(
        "🧠 " + tr("analysis"),
        "Analyze water quality and detect unusual measurements."
    )

    readings_df = load_readings()

    if readings_df.empty:

        st.info("No readings available for AI analysis.")

    else:

        st.markdown("### 🔍 Select a Pond")

        pond_names = readings_df["pond_name"].dropna().unique().tolist()

        selected_pond = st.selectbox(
            "Choose Pond",
            pond_names
        )

        pond_data = readings_df[
            readings_df["pond_name"] == selected_pond
        ].copy()

        pond_data = pond_data.sort_values(
            "created_at",
            ascending=False
        )

        latest = pond_data.iloc[0]

        st.markdown("### 📊 Latest Water Quality")

        show_reading_metrics(latest)

        st.markdown("---")

        st.markdown("### 🧠 Water Quality Analysis")

        issues = analyze_reading(latest)

        if issues:

            st.warning(
                "⚠️ Potential water quality issues were detected."
            )

            for issue in issues:

                st.error("• " + str(issue))

        else:

            st.success(
                "✅ No unusual values detected by the current rule-based checks."
            )

        st.markdown("---")

        st.markdown("### 📈 Measurement History")

        metric = st.selectbox(
            "Select a parameter",
            [
                "temperature",
                "ph",
                "oxygen",
                "turbidity"
            ],
            key="analysis_metric"
        )

        fig = px.line(
            pond_data.sort_values("created_at"),
            x="created_at",
            y=metric,
            markers=True,
            title=f"{metric.title()} Trend"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.caption(
            "Note: This prototype uses rule-based checks. "
            "It does not currently train or run a machine-learning model."
        )


# ============================================================
# PAGE 5 — AI ASSISTANT
# ============================================================

def answer_question(question):

    q = question.lower()

    if any(word in q for word in ["oxygen", "أكسجين", "الاكسجين"]):

        return (
            "Dissolved oxygen is important for fish health. "
            "Low oxygen may cause stress and reduce fish activity. "
            "Check the water measurements and consult an aquaculture expert."
        )

    elif any(word in q for word in ["temperature", "حرارة", "درجة"]):

        return (
            "Water temperature affects fish growth and oxygen availability. "
            "Monitor temperature regularly and compare it with the needs "
            "of your fish species."
        )

    elif any(word in q for word in ["ph", "حموضة"]):

        return (
            "pH indicates how acidic or alkaline the water is. "
            "Sudden changes may affect fish health. "
            "Monitor pH regularly."
        )

    elif any(word in q for word in ["turbidity", "عكارة", "عكر"]):

        return (
            "High turbidity may indicate suspended particles in the water. "
            "Check the pond and investigate possible causes."
        )

    elif any(word in q for word in ["feeding", "feed", "تغذية", "علف"]):

        return (
            "Fish feeding depends on fish count, average weight, "
            "species, growth stage, water temperature and feeding history. "
            "Use the feeding calculator as an estimate and verify it "
            "with an aquaculture specialist."
        )

    elif any(word in q for word in ["disease", "مرض", "أمراض"]):

        return (
            "Changes in fish behavior may indicate a health problem. "
            "Observe the fish and consult a qualified aquaculture specialist "
            "for diagnosis and treatment."
        )

    else:

        return (
            "I can help explain water quality, oxygen, temperature, pH, "
            "turbidity, fish feeding and general pond monitoring. "
            "Please ask a more specific question."
        )


# ============================================================
# PAGE 5 — ASSISTANT INTERFACE
# ============================================================

if current_page == "assistant":

    show_section_title(
        "🤖 " + tr("assistant"),
        "Ask questions about fish farming and water quality."
    )

    st.markdown(
        """
        <div class="info-card">
            <h3>🐟 AquaSmart AI Assistant</h3>
            <p>
                Your smart guide for fish farm monitoring
                and water quality information.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    question = st.text_area(
        "💬 Ask your question",
        placeholder="Example: What happens when oxygen is low?"
    )

    if st.button(
        "🤖 Ask AquaSmart",
        use_container_width=True
    ):

        if question.strip():

            response = answer_question(question)

            st.markdown("### 💡 Assistant Answer")

            st.info(response)

        else:

            st.warning("Please enter a question first.")

    st.markdown("---")

    st.markdown("### 💭 Suggested Questions")

    suggestions = [
        "Why is dissolved oxygen important?",
        "What does pH mean?",
        "How does temperature affect fish?",
        "What causes high turbidity?",
        "How can I improve fish feeding?"
    ]

    for suggestion in suggestions:

        st.write("• " + suggestion)


# ============================================================
# PAGE 6 — SMART FEEDING
# ============================================================

elif current_page == "feeding":

    show_section_title(
        "🍽️ " + tr("feeding"),
        "Estimate daily fish feed requirements."
    )

    st.info(
        "This calculator provides an estimate only. "
        "Actual feeding should be adjusted according to fish species, "
        "growth stage, water conditions and expert guidance."
    )

    col1, col2 = st.columns(2)

    with col1:

        fish_count = st.number_input(
            "🐟 Number of Fish",
            min_value=1,
            value=1000,
            step=100
        )

        average_weight = st.number_input(
            "⚖️ Average Fish Weight (g)",
            min_value=1.0,
            value=100.0,
            step=10.0
        )

    with col2:

        feeding_rate = st.number_input(
            "🍽️ Estimated Feeding Rate (%)",
            min_value=0.1,
            max_value=10.0,
            value=2.0,
            step=0.1
        )

        feeding_times = st.number_input(
            "🕒 Feeding Times Per Day",
            min_value=1,
            max_value=10,
            value=2
        )

    if st.button(
        "🧮 Calculate Feed",
        use_container_width=True
    ):

        total_biomass = (
            fish_count * average_weight
        ) / 1000

        daily_feed = (
            total_biomass * feeding_rate
        ) / 100

        feed_per_meal = (
            daily_feed / feeding_times
        )

        st.markdown("---")

        st.markdown("### 📊 Feeding Estimate")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Biomass",
            f"{total_biomass:.2f} kg"
        )

        col2.metric(
            "Daily Feed",
            f"{daily_feed:.2f} kg"
        )

        col3.metric(
            "Feed Per Meal",
            f"{feed_per_meal:.2f} kg"
        )

        st.success(
            "Calculation completed successfully! 🐟"
        )


# ============================================================
# PAGE 7 — ALERTS
# ============================================================

elif current_page == "alerts":

    show_section_title(
        "🚨 " + tr("alerts"),
        "Review potential water quality warnings."
    )

    alerts = get_pond_alerts()

    if not alerts:

        st.success(
            "✅ No potential alerts detected in the available readings."
        )

    else:

        st.warning(
            f"⚠️ {len(alerts)} potential alert(s) detected."
        )

        for item in alerts:

            st.markdown(
                f"""
                <div class="info-card">
                    <h4>🐟 {item['pond']}</h4>
                    <p>{item['message']}</p>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.caption(
        "Alerts are generated from the prototype's rule-based checks."
    )
    # ============================================================
# PAGE 8 — REPORTS
# ============================================================

elif current_page == "reports":

    show_section_title(
        "📄 " + tr("reports"),
        "View and export your fish farm data."
    )

    readings_df = load_readings()
    ponds_df = load_ponds()

    st.markdown("### 📊 Farm Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "🐟 Total Ponds",
        len(ponds_df)
    )

    col2.metric(
        "💧 Total Readings",
        len(readings_df)
    )

    col3.metric(
        "🐠 Fish Species",
        ponds_df["fish_type"].nunique()
        if not ponds_df.empty else 0
    )

    st.markdown("---")

    st.markdown("### 🐟 Pond Information")

    if ponds_df.empty:

        st.info("No pond information available.")

    else:

        st.dataframe(
            ponds_df,
            use_container_width=True,
            hide_index=True
        )

        ponds_csv = ponds_df.to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            label="📥 Download Ponds Report (CSV)",
            data=ponds_csv,
            file_name="aquasmart_ponds_report.csv",
            mime="text/csv",
            use_container_width=True
        )

    st.markdown("---")

    st.markdown("### 💧 Water Measurements Report")

    if readings_df.empty:

        st.info("No water measurements available.")

    else:

        st.dataframe(
            readings_df,
            use_container_width=True,
            hide_index=True
        )

        readings_csv = readings_df.to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            label="📥 Download Water Report (CSV)",
            data=readings_csv,
            file_name="aquasmart_water_report.csv",
            mime="text/csv",
            use_container_width=True
        )

    st.markdown("---")

    st.markdown("### 📈 Water Quality Statistics")

    if not readings_df.empty:

        numeric_columns = [
            "temperature",
            "ph",
            "oxygen",
            "turbidity"
        ]

        available_numeric = [
            col for col in numeric_columns
            if col in readings_df.columns
        ]

        if available_numeric:

            statistics = (
                readings_df[available_numeric]
                .describe()
                .round(2)
            )

            st.dataframe(
                statistics,
                use_container_width=True
            )

    st.caption(
        "Reports are generated from the data currently stored "
        "in the AquaSmart AI database."
    )


# ============================================================
# PAGE 9 — ABOUT
# ============================================================

elif current_page == "about":

    show_section_title(
        "ℹ️ " + tr("about"),
        "Learn more about AquaSmart AI."
    )

    st.markdown(
        """
        <div class="info-card">

            <h2>🐟 AquaSmart AI</h2>

            <h4>
                Smart Fish Farm Management System
            </h4>

            <p>
                Smart Monitoring • Healthier Fish • Sustainable Future
            </p>

            <p>
                AquaSmart AI is a prototype designed to support
                fish farm owners and aquaculture professionals
                in monitoring water quality and managing ponds.
            </p>

        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("### 🎯 Our Goals")

    st.write(
        "💧 Monitor important water quality parameters."
    )

    st.write(
        "🧠 Identify unusual measurements using analysis rules."
    )

    st.write(
        "🐟 Support better fish farm management."
    )

    st.write(
        "🍽️ Estimate fish feeding requirements."
    )

    st.write(
        "🌍 Encourage sustainable aquaculture."
    )

    st.markdown("---")

    st.markdown("### 🔬 Technology Used")

    technologies = [
        "Python",
        "Streamlit",
        "SQLite",
        "Pandas",
        "Plotly",
        "IoT — Planned Integration",
        "Artificial Intelligence — Planned Development"
    ]

    for technology in technologies:

        st.write("• " + technology)

    st.markdown("---")

    st.markdown("### 🔌 Hardware Status")

    st.info(
        "Current Version: Prototype Mode. "
        "The dashboard currently uses manually entered or demo data. "
        "ESP32 sensor integration is planned for a future version."
    )

    st.markdown("---")

    st.markdown("### 🌍 Sustainable Development Goals")

    st.write(
        "🎯 SDG 2 — Zero Hunger: Supporting sustainable food production."
    )

    st.write(
        "🎯 SDG 9 — Industry, Innovation and Infrastructure."
    )

    st.write(
        "🎯 SDG 12 — Responsible Consumption and Production."
    )

    st.write(
        "🎯 SDG 14 — Life Below Water."
    )

    st.markdown("---")

    st.markdown("### 💙 Project Message")

    st.success(
        "A smarter way to monitor water, "
        "support fish health and build a sustainable future."
    )


# ============================================================
# FOOTER
# ============================================================

st.markdown(
    """
    <div class="footer">

        <h4>🐟 AquaSmart AI</h4>

        <p>
            Smart Monitoring • Healthier Fish • Sustainable Future
        </p>

        <p>
            Prototype Version 2.0 | 2026
        </p>

    </div>
    """,
    unsafe_allow_html=True
)
    
   
