# ============================================================
# AQUASMART AI | PROTOTYPE VERSION 3.0
# PART 1/3 — CORE + DATABASE + DESIGN + POND MANAGEMENT
# ============================================================

import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import random
import time
import json

from datetime import datetime, timedelta

# ============================================================
# 1. PAGE SETTINGS
# ============================================================

st.set_page_config(
    page_title="AquaSmart AI",
    page_icon="🐟",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB_NAME = "aquasmart.db"

# ============================================================
# 2. DATABASE
# ============================================================

def get_connection():
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS ponds (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            fish_type TEXT DEFAULT 'Tilapia',
            fish_count INTEGER DEFAULT 0,
            average_weight REAL DEFAULT 0,
            area REAL DEFAULT 0,
            status TEXT DEFAULT 'Active',
            created_at TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS water_readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pond_id INTEGER,
            temperature REAL,
            ph REAL,
            oxygen REAL,
            turbidity REAL,
            source TEXT DEFAULT 'Manual',
            created_at TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pond_id INTEGER,
            alert_type TEXT,
            message TEXT,
            severity TEXT DEFAULT 'Warning',
            is_read INTEGER DEFAULT 0,
            created_at TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS feeding_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pond_id INTEGER,
            feed_amount REAL,
            feed_type TEXT,
            notes TEXT,
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()


initialize_database()


def execute_query(query, params=()):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(query, params)
    conn.commit()
    conn.close()


def fetch_data(query, params=()):
    conn = get_connection()
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df


def load_ponds():
    return fetch_data("SELECT * FROM ponds ORDER BY id DESC")


def load_readings(pond_id=None):
    if pond_id is None:
        return fetch_data("""
            SELECT water_readings.*,
                   ponds.name AS pond_name
            FROM water_readings
            LEFT JOIN ponds
            ON water_readings.pond_id = ponds.id
            ORDER BY water_readings.id DESC
        """)

    return fetch_data("""
        SELECT * FROM water_readings
        WHERE pond_id = ?
        ORDER BY id DESC
    """, (pond_id,))


def load_alerts():
    return fetch_data("""
        SELECT alerts.*, ponds.name AS pond_name
        FROM alerts
        LEFT JOIN ponds ON alerts.pond_id = ponds.id
        ORDER BY alerts.id DESC
    """)


# ============================================================
# 3. SESSION STATE
# ============================================================

if "language" not in st.session_state:
    st.session_state.language = "العربية"

if "theme" not in st.session_state:
    st.session_state.theme = "Light"

if "current_page" not in st.session_state:
    st.session_state.current_page = "dashboard"

if "simulation_running" not in st.session_state:
    st.session_state.simulation_running = False

if "simulation_data" not in st.session_state:
    st.session_state.simulation_data = []

if "simulation_readings" not in st.session_state:
    st.session_state.simulation_readings = {
        "temperature": 27.0,
        "ph": 7.5,
        "oxygen": 6.5,
        "turbidity": 20.0
    }

# ============================================================
# 4. TRANSLATIONS
# ============================================================

TEXT = {
    "dashboard": ("لوحة التحكم", "Dashboard"),
    "ponds": ("إدارة الأحواض", "Pond Management"),
    "monitoring": ("مراقبة المياه", "Water Monitoring"),
    "ai_analysis": ("تحليل الذكاء الاصطناعي", "AI Analysis"),
    "assistant": ("المساعد الذكي", "AI Assistant"),
    "feeding": ("التغذية الذكية", "Smart Feeding"),
    "alerts": ("مركز التنبيهات", "Alert Center"),
    "reports": ("التقارير", "Reports"),
    "simulation": ("المحاكاة التفاعلية", "Simulation"),
    "presentation": ("العرض التقديمي", "Presentation"),
    "about": ("عن المشروع", "About Project"),
    "language": ("اللغة", "Language"),
    "theme": ("المظهر", "Theme"),
    "no_data": ("لا توجد بيانات حتى الآن", "No data available yet"),
    "pond_name": ("اسم الحوض", "Pond Name"),
    "fish_type": ("نوع الأسماك", "Fish Type"),
    "fish_count": ("عدد الأسماك", "Fish Count"),
    "weight": ("متوسط الوزن (جرام)", "Average Weight (g)"),
    "area": ("مساحة الحوض", "Pond Area"),
    "add_pond": ("إضافة حوض", "Add Pond"),
    "save": ("حفظ", "Save"),
    "delete": ("حذف", "Delete"),
    "select_pond": ("اختر الحوض", "Select Pond"),
    "temperature": ("درجة الحرارة", "Temperature"),
    "ph": ("درجة الحموضة pH", "pH Level"),
    "oxygen": ("الأكسجين", "Dissolved Oxygen"),
    "turbidity": ("العكارة", "Turbidity"),
    "live": ("بيانات فعلية", "Live Data"),
    "demo": ("بيانات تجريبية", "Demo Data")
}


def t(key):
    lang = 0 if st.session_state.language == "العربية" else 1
    return TEXT.get(key, (key, key))[lang]


def tx(ar, en):
    return ar if st.session_state.language == "العربية" else en


# ============================================================
# 5. THEME COLORS
# ============================================================

if st.session_state.theme == "Light":
    COLORS = {
        "bg": "#EAF6FF",
        "card": "#FFFFFF",
        "primary": "#1266A5",
        "secondary": "#35B8D5",
        "text": "#173B59",
        "muted": "#56758E",
        "border": "#CDE7F7",
        "soft": "#D8F0FF"
    }
else:
    COLORS = {
        "bg": "#092C4B",
        "card": "#12466D",
        "primary": "#78C7FF",
        "secondary": "#35B8D5",
        "text": "#FFFFFF",
        "muted": "#D5EEFF",
        "border": "#28618A",
        "soft": "#1B6591"
    }

# ============================================================
# 6. PROFESSIONAL CSS
# ============================================================

# ============================================================
# 6. PROFESSIONAL CSS
# ============================================================

DIRECTION = "rtl" if st.session_state.language == "العربية" else "ltr"
TEXT_ALIGN = "right" if st.session_state.language == "العربية" else "left"

st.markdown(f"""
<style>

.stApp {{
    background-color: {COLORS["bg"]};
    color: {COLORS["text"]};
    direction: {DIRECTION};
}}

section[data-testid="stSidebar"] {{
    background-color: {COLORS["card"]};
    direction: {DIRECTION};
}}

section[data-testid="stSidebar"] * {{
    color: {COLORS["text"]};
}}

.stMarkdown, .stText, label, p {{
    color: {COLORS["text"]};
    text-align: {TEXT_ALIGN};
}}

.aqua-banner {{
    background: linear-gradient(130deg, #075985, #087EAD, #35B8D5);
    border-radius: 22px;
    padding: 28px;
    text-align: center;
    color: white !important;
    margin-bottom: 25px;
}}

.aqua-banner h1,
.aqua-banner p {{
    color: white !important;
}}

.section-heading {{
    color: {COLORS["primary"]};
    font-size: 26px;
    font-weight: 800;
    margin: 15px 0;
}}

.aqua-card {{
    background: {COLORS["card"]};
    border: 1px solid {COLORS["border"]};
    border-radius: 18px;
    padding: 22px;
    color: {COLORS["text"]};
}}

.alert-critical {{
    background: #C62828 !important;
    border: 2px solid #FF7777 !important;
    border-inline-start: 7px solid #8E0000 !important;
    border-radius: 14px;
    padding: 18px;
    margin: 12px 0;
    color: #FFFFFF !important;
    font-weight: 700;
}}

.alert-warning {{
    background: #D97706 !important;
    border: 2px solid #FFC45C !important;
    border-inline-start: 7px solid #A95700 !important;
    border-radius: 14px;
    padding: 18px;
    margin: 12px 0;
    color: #FFFFFF !important;
    font-weight: 700;
}}

.alert-normal {{
    background: #087C91 !important;
    border: 2px solid #4DD6E8 !important;
    border-inline-start: 7px solid #07566D !important;
    border-radius: 14px;
    padding: 18px;
    margin: 12px 0;
    color: #FFFFFF !important;
    font-weight: 700;
}}

.alert-critical *,
.alert-warning *,
.alert-normal * {{
    color: #FFFFFF !important;
}}

[data-testid="stSidebar"] .stButton button {{
    width: 100%;
    background: {COLORS["soft"]} !important;
    color: {COLORS["text"]} !important;
    border: 1px solid {COLORS["border"]} !important;
    border-radius: 10px;
    text-align: {TEXT_ALIGN} !important;
}}

[data-testid="stSidebar"] .stButton button p {{
    color: {COLORS["text"]} !important;
}}

.stButton button,
.stDownloadButton button {{
    border-radius: 10px;
    font-weight: 600;
}}

.footer {{
    background: {COLORS["card"]};
    border: 1px solid {COLORS["border"]};
    border-radius: 15px;
    padding: 20px;
    text-align: center;
    color: {COLORS["text"]};
    margin-top: 30px;
}}

</style>
""", unsafe_allow_html=True)

# ============================================================
# 7. SIDEBAR NAVIGATION
# ======================================
NAVIGATION = [
    ("dashboard", "📊"),
    ("ponds", "🐟"),
    ("monitoring", "💧"),
    ("ai_analysis", "🧠"),
    ("assistant", "🤖"),
    ("feeding", "🍽️"),
    ("alerts", "🚨"),
    ("reports", "📄"),
    ("simulation", "🔬"),
    ("presentation", "🎤"),
    ("about", "ℹ️")
]

with st.sidebar:

    st.markdown(f"""
    <div style="text-align:center;padding:15px">
        <div style="font-size:48px">🐟</div>
        <h2 style="color:#168BC1">AquaSmart AI</h2>
        <p>{tx("نظام إدارة المزارع السمكية الذكي",
                "Smart Fish Farm Management")}</p>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    new_language = st.selectbox(
        "🌐 " + tx("اللغة", "Language"),
        ["العربية", "English"],
        index=0 if st.session_state.language == "العربية" else 1
    )

    if new_language != st.session_state.language:
        st.session_state.language = new_language
        st.rerun()

    new_theme = st.selectbox(
        "🎨 " + tx("المظهر", "Theme"),
        ["Light", "Dark"],
        index=0 if st.session_state.theme == "Light" else 1,
        format_func=lambda x: (
            tx("فاتح", "Light") if x == "Light"
            else tx("داكن", "Dark")
        )
    )

    if new_theme != st.session_state.theme:
        st.session_state.theme = new_theme
        st.rerun()

    st.divider()

    st.markdown("### " + tx("القائمة الرئيسية", "Navigation"))

    for page, emoji in NAVIGATION:

        if st.button(
            f"{emoji}  {t(page)}",
            key=f"nav_{page}",
            use_container_width=True
        ):
            st.session_state.current_page = page
            st.rerun()

    st.divider()

    st.caption("Prototype Version 3.0 | 2026")

# ============================================================
# 8. HEADER
# ============================================================

st.markdown(f"""
<div class="aqua-banner">
    <div style="font-size:28px">🐠 🐟 🐡 🐟 🐠</div>
    <h1>🐟 AquaSmart AI</h1>
    <p>Smart Monitoring • Healthier Fish • Sustainable Future</p>
    <p>Prototype Version 3.0</p>
</div>
""", unsafe_allow_html=True)

# ============================================================
# 9. COMMON HELPERS
# ============================================================

def section_title(title, description=""):
    st.markdown(
        f'<div class="section-heading">{title}</div>',
        unsafe_allow_html=True
    )
    if description:
        st.caption(description)


def get_pond_options():
    df = load_ponds()
    if df.empty:
        return {}
    return {
        f'{row["name"]} (ID: {row["id"]})': int(row["id"])
        for _, row in df.iterrows()
    }


def add_alert(pond_id, alert_type, message, severity):
    execute_query("""
        INSERT INTO alerts
        (pond_id, alert_type, message, severity, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (
        pond_id,
        alert_type,
        message,
        severity,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))


def assess_water(temp, ph, oxygen, turbidity):
    problems = []

    if oxygen < 4:
        problems.append(("Critical", "Low dissolved oxygen"))

    elif oxygen < 5:
        problems.append(("Warning", "Oxygen level is low"))

    if temp < 20 or temp > 32:
        problems.append(("Warning", "Temperature outside demo range"))

    if ph < 6.5 or ph > 8.5:
        problems.append(("Warning", "pH outside demo range"))

    if turbidity > 50:
        problems.append(("Warning", "High turbidity"))

    return problems


def record_water_reading(
    pond_id, temp, ph, oxygen, turbidity, source="Manual"
):
    execute_query("""
        INSERT INTO water_readings
        (pond_id, temperature, ph, oxygen, turbidity, source, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        pond_id,
        temp,
        ph,
        oxygen,
        turbidity,
        source,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))


# ============================================================
# 10. POND MANAGEMENT
# ============================================================

def show_pond_management():

    section_title(
        "🐟 " + t("ponds"),
        tx(
            "إدارة الأحواض ومعلومات المزرعة السمكية.",
            "Manage fish ponds and farm information."
        )
    )

    with st.expander(
        "➕ " + tx("إضافة حوض جديد", "Add New Pond"),
        expanded=True
    ):

        with st.form("add_pond_form"):

            name = st.text_input(t("pond_name"))

            fish_type = st.selectbox(
                t("fish_type"),
                ["Tilapia", "Mullet", "Tobar", "Other"],
                format_func=lambda x: {
                    "Tilapia": tx("بلطي", "Tilapia"),
                    "Mullet": tx("بوري", "Mullet"),
                    "Tobar": tx("طوبار", "Tobar"),
                    "Other": tx("أخرى", "Other")
                }[x]
            )

            col1, col2 = st.columns(2)

            with col1:

                fish_count = st.number_input(
                    t("fish_count"),
                    min_value=0,
                    step=100
                )

                area = st.number_input(
                    t("area"),
                    min_value=0.0,
                    step=0.5
                )

            with col2:

                weight = st.number_input(
                    t("weight"),
                    min_value=0.0,
                    step=10.0
                )

            submitted = st.form_submit_button(
                "💾 " + t("add_pond"),
                use_container_width=True
            )

            if submitted:

                if not name.strip():

                    st.error(
                        tx("من فضلك أدخلي اسم الحوض.",
                           "Please enter a pond name.")
                    )

                else:

                    execute_query("""
                        INSERT INTO ponds
                        (name, fish_type, fish_count,
                         average_weight, area, status, created_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (
                        name.strip(),
                        fish_type,
                        int(fish_count),
                        float(weight),
                        float(area),
                        "Active",
                        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    ))

                    st.success(
                        tx("تمت إضافة الحوض بنجاح!",
                           "Pond added successfully!")
                    )

                    st.rerun()

    ponds = load_ponds()

    if ponds.empty:

        st.info(t("no_data"))
        return

    st.subheader(
        "📋 " + tx("الأحواض المسجلة", "Registered Ponds")
    )

    display_ponds = ponds.rename(columns={
        "id": tx("رقم الحوض", "Pond ID"),
        "name": tx("اسم الحوض", "Pond Name"),
        "fish_type": tx("نوع الأسماك", "Fish Type"),
        "fish_count": tx("عدد الأسماك", "Fish Count"),
        "average_weight": tx("متوسط الوزن", "Average Weight"),
        "area": tx("المساحة", "Area"),
        "status": tx("الحالة", "Status"),
        "created_at": tx("تاريخ الإنشاء", "Created At")
    })

    st.dataframe(
        display_ponds,
        use_container_width=True,
        hide_index=True
    )

    selected = st.selectbox(
        tx("اختاري الحوض المراد حذفه",
           "Select pond to delete"),
        options=ponds["id"].tolist(),
        format_func=lambda x: (
            ponds.loc[ponds["id"] == x, "name"].iloc[0]
        )
    )

    if st.button(
        "🗑️ " + tx("حذف الحوض المحدد", "Delete Selected Pond")
    ):

        execute_query("DELETE FROM ponds WHERE id = ?", (selected,))
        execute_query(
            "DELETE FROM water_readings WHERE pond_id = ?",
            (selected,)
        )
        execute_query(
            "DELETE FROM alerts WHERE pond_id = ?",
            (selected,)
        )
        execute_query(
            "DELETE FROM feeding_records WHERE pond_id = ?",
            (selected,)
        )

        st.success(
            tx("تم حذف الحوض وسجلاته المرتبطة.",
               "Pond and related records deleted.")
        )

        st.rerun()

    
             

# ============================================================
# END OF PART 1
# PART 2 GOES BELOW THIS LINE
# ============================================================

# ============================================================
# AQUASMART AI — PART 2/3
# DASHBOARD + MONITORING + AI + ASSISTANT
# FEEDING + ALERTS + REPORTS
# ============================================================

# ============================================================
# 1. DASHBOARD
# ============================================================

def show_dashboard():

    section_title(
        "📊 Farm Dashboard",
        "Smart Fish Farm Management Overview"
    )

    ponds = load_ponds()
    readings = load_readings()
    alerts = load_alerts()

    total_ponds = len(ponds)
    total_readings = len(readings)
    critical_alerts = (
        len(alerts[alerts["severity"] == "Critical"])
        if not alerts.empty else 0
    )

    unread_alerts = (
        len(alerts[alerts["is_read"] == 0])
        if not alerts.empty else 0
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("🐟 Total Ponds", total_ponds)
    c2.metric("💧 Water Readings", total_readings)
    c3.metric("🚨 Critical Alerts", critical_alerts)
    c4.metric("📩 Unread Alerts", unread_alerts)

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📈 Latest Water Readings")

        if readings.empty:
            st.info("No water readings available.")

        else:
            latest = readings.head(10)

            fig = px.line(
                latest.sort_values("id"),
                x="created_at",
                y="temperature",
                color="pond_name",
                markers=True,
                title="Water Temperature"
            )

            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color=COLORS["text"]
            )

            st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("🐟 Pond Distribution")

        if ponds.empty:
            st.info("No ponds registered.")

        else:
            fig = px.pie(
                ponds,
                names="fish_type",
                values="fish_count",
                hole=0.55,
                title="Fish Population"
            )

            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                font_color=COLORS["text"]
            )

            st.plotly_chart(fig, use_container_width=True)

    st.subheader("🚨 Recent Alerts")

    if alerts.empty:
        st.success("No alerts recorded.")

    else:
        for _, alert in alerts.head(5).iterrows():

            css = (
                "alert-critical"
                if alert["severity"] == "Critical"
                else "alert-warning"
            )

            st.markdown(f"""
            <div class="{css}">
                <b>{alert['severity']}</b><br>
                {alert['message']}<br>
                <small>{alert['pond_name']} | {alert['created_at']}</small>
            </div>
            """, unsafe_allow_html=True)


# ============================================================
# 2. WATER MONITORING
# ============================================================

def show_monitoring():

    section_title(
        "💧 Water Monitoring",
        "Record and review water quality measurements."
    )

    options = get_pond_options()

    if not options:
        st.warning("Please add a pond first.")
        return

    selected = st.selectbox(
        "Select Pond",
        list(options.keys())
    )

    pond_id = options[selected]

    with st.form("water_form"):

        col1, col2 = st.columns(2)

        with col1:
            temp = st.number_input(
                "🌡️ Temperature (°C)",
                0.0, 50.0, 27.0
            )

            ph = st.number_input(
                "🧪 pH Level",
                0.0, 14.0, 7.5
            )

        with col2:
            oxygen = st.number_input(
                "💨 Dissolved Oxygen (mg/L)",
                0.0, 20.0, 6.5
            )

            turbidity = st.number_input(
                "💧 Turbidity (NTU)",
                0.0, 500.0, 20.0
            )

        submitted = st.form_submit_button(
            "Save Water Reading",
            use_container_width=True
        )

        if submitted:

            record_water_reading(
                pond_id,
                temp,
                ph,
                oxygen,
                turbidity,
                "Manual"
            )

            problems = assess_water(
                temp, ph, oxygen, turbidity
            )

            for severity, message in problems:
                add_alert(
                    pond_id,
                    "Water Quality",
                    message,
                    severity
                )

            st.success("Water reading saved.")

            if problems:
                st.warning(
                    "Water quality needs attention. "
                    "Review the alerts and verify measurements."
                )
            else:
                st.info("No abnormal values detected by demo rules.")

    readings = load_readings(pond_id)

    st.subheader("📊 Reading History")

    if readings.empty:
        st.info("No readings available.")

    else:

        st.dataframe(
            readings,
            use_container_width=True,
            hide_index=True
        )

        fig = px.line(
            readings.sort_values("id"),
            x="created_at",
            y=["temperature", "ph", "oxygen", "turbidity"],
            markers=True,
            title="Water Parameters History"
        )

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color=COLORS["text"]
        )

        st.plotly_chart(fig, use_container_width=True)


# ============================================================
# 3. AI ANALYSIS
# ============================================================

def show_ai_analysis():

    section_title(
        "🧠 AI Water Analysis",
        "Rule-based prototype analysis of water quality."
    )

    readings = load_readings()

    if readings.empty:
        st.info("Add water readings to start the analysis.")
        return

    reading = readings.iloc[0]

    temp = float(reading["temperature"])
    ph = float(reading["ph"])
    oxygen = float(reading["oxygen"])
    turbidity = float(reading["turbidity"])

    st.subheader("Latest Recorded Parameters")

    cols = st.columns(4)

    values = [
        ("Temperature", temp, "°C"),
        ("pH", ph, ""),
        ("Oxygen", oxygen, "mg/L"),
        ("Turbidity", turbidity, "NTU")
    ]

    for col, (name, value, unit) in zip(cols, values):
        col.metric(name, f"{value} {unit}")

    problems = assess_water(temp, ph, oxygen, turbidity)

    st.divider()

    if not problems:
        st.success("No abnormal values detected by prototype rules.")

    else:
        st.warning("Potential water quality issues detected.")

        for severity, message in problems:

            if severity == "Critical":
                st.error(message)
            else:
                st.warning(message)

    st.info(
        "Prototype note: This analysis uses threshold-based rules. "
        "It is not a trained machine-learning model or a substitute "
        "for expert aquaculture assessment."
    )


# ============================================================
# 4. AI ASSISTANT
# ============================================================

def show_assistant():

    section_title(
        "🤖 AquaSmart Assistant",
        "Basic educational water-quality assistant."
    )

    question = st.text_input(
        "Ask about fish farming or water quality:"
    )

    if st.button("Ask Assistant"):

        if not question.strip():
            st.warning("Please enter a question.")

        else:

            q = question.lower()

            if any(word in q for word in [
                "oxygen", "أكسجين", "الاكسجين"
            ]):
                answer = (
                    "Dissolved oxygen is important for fish health. "
                    "Low readings should be verified and reviewed "
                    "by the farm manager."
                )

            elif any(word in q for word in [
                "temperature", "حرارة", "الحرارة"
            ]):
                answer = (
                    "Water temperature affects fish activity, "
                    "growth and oxygen availability. Monitor "
                    "changes and follow species-specific guidance."
                )

            elif any(word in q for word in [
                "ph", "حموضة"
            ]):
                answer = (
                    "pH measures how acidic or alkaline water is. "
                    "Sudden changes should be investigated."
                )

            elif any(word in q for word in [
                "turbidity", "عكارة"
            ]):
                answer = (
                    "Turbidity describes water cloudiness. "
                    "High values may indicate suspended particles."
                )

            else:
                answer = (
                    "AquaSmart AI helps monitor water parameters, "
                    "review readings and identify potential issues. "
                    "Please consult an aquaculture specialist "
                    "for farm-specific decisions."
                )

            st.info(answer)


# ============================================================
# 5. SMART FEEDING
# ============================================================

def show_feeding():

    section_title(
        "🍽️ Smart Feeding",
        "Estimate feed quantities using farm information."
    )

    options = get_pond_options()

    if not options:
        st.warning("Please add a pond first.")
        return

    selected = st.selectbox(
        "Select Pond",
        list(options.keys()),
        key="feeding_pond"
    )

    pond_id = options[selected]

    pond = load_ponds()
    pond = pond[pond["id"] == pond_id].iloc[0]

    count = int(pond["fish_count"])
    weight = float(pond["average_weight"])

    col1, col2 = st.columns(2)

    with col1:
        fish_count = st.number_input(
            "Fish Count",
            min_value=0,
            value=count
        )

        avg_weight = st.number_input(
            "Average Fish Weight (g)",
            min_value=0.0,
            value=weight
        )

    with col2:
        feeding_rate = st.number_input(
            "Estimated Feeding Rate (%)",
            min_value=0.1,
            max_value=10.0,
            value=2.0,
            step=0.1
        )

        feed_type = st.selectbox(
            "Feed Type",
            ["Floating Feed", "Sinking Feed", "Other"]
        )

    biomass = fish_count * avg_weight / 1000

    estimated_feed = biomass * feeding_rate / 100

    st.metric(
        "Estimated Daily Feed",
        f"{estimated_feed:.2f} kg"
    )

    st.caption(
        "This is an illustrative estimate, not an automatic "
        "feeding instruction. Confirm feeding rates with "
        "species, age, temperature and expert guidance."
    )

    if st.button("Save Feeding Record"):

        execute_query("""
            INSERT INTO feeding_records
            (pond_id, feed_amount, feed_type, notes, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            pond_id,
            estimated_feed,
            feed_type,
            "Prototype estimate",
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

        st.success("Feeding estimate saved.")


# ============================================================
# 6. ALERT CENTER
# ============================================================

def show_alerts():

    section_title(
        "🚨 Alert Center",
        "Review water-quality alerts and their status."
    )

    alerts = load_alerts()

    if alerts.empty:
        st.success("No alerts recorded.")
        return

    critical = len(alerts[alerts["severity"] == "Critical"])
    warning = len(alerts[alerts["severity"] == "Warning"])

    c1, c2 = st.columns(2)

    c1.metric("🔴 Critical Alerts", critical)
    c2.metric("🟠 Warnings", warning)

    st.divider()

    for _, alert in alerts.iterrows():

        if alert["severity"] == "Critical":
            st.markdown(f"""
            <div class="alert-critical">
                <b>🔴 CRITICAL ALERT</b><br>
                {alert['message']}<br>
                Pond: {alert['pond_name']}<br>
                <small>{alert['created_at']}</small>
            </div>
            """, unsafe_allow_html=True)

        else:
            st.markdown(f"""
            <div class="alert-warning">
                <b>🟠 WARNING</b><br>
                {alert['message']}<br>
                Pond: {alert['pond_name']}<br>
                <small>{alert['created_at']}</small>
            </div>
            """, unsafe_allow_html=True)

        if not alert["is_read"]:

            if st.button(
                "Mark as Read",
                key=f"read_{alert['id']}"
            ):

                execute_query(
                    "UPDATE alerts SET is_read=1 WHERE id=?",
                    (int(alert["id"]),)
                )

                st.rerun()


# ============================================================
# 7. REPORTS
# ============================================================

def show_reports():

    section_title(
        "📄 Farm Reports",
        "View and export project records."
    )

    ponds = load_ponds()
    readings = load_readings()
    alerts = load_alerts()

    st.subheader("Farm Summary")

    st.metric("Total Ponds", len(ponds))
    st.metric("Total Readings", len(readings))
    st.metric("Total Alerts", len(alerts))

    if not ponds.empty:

        st.subheader("Pond Records")

        st.dataframe(
            ponds,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "⬇️ Download Pond Report CSV",
            ponds.to_csv(index=False).encode("utf-8-sig"),
            file_name="aquasmart_ponds.csv",
            mime="text/csv"
        )

    if not readings.empty:

        st.subheader("Water Reading Records")

        st.download_button(
            "⬇️ Download Water Report CSV",
            readings.to_csv(index=False).encode("utf-8-sig"),
            file_name="aquasmart_water_readings.csv",
            mime="text/csv"
        )

    if not alerts.empty:

        st.subheader("Alert Records")

        st.download_button(
            "⬇️ Download Alerts CSV",
            alerts.to_csv(index=False).encode("utf-8-sig"),
            file_name="aquasmart_alerts.csv",
            mime="text/csv"
        )


# ============================================================
# END OF PART 2
# PART 3 GOES BELOW THIS LINE
# ============================================================

# ============================================================
# AQUASMART AI — PART 3/3
# SIMULATION + PRESENTATION + ABOUT + FINAL ROUTING
# ============================================================

# ============================================================
# 1. SIMULATION MODE
# ============================================================

def show_simulation():

    section_title(
        "🔬 AquaSmart AI Simulation",
        "Interactive demonstration using simulated water readings."
    )

    st.info(
        "SIMULATION MODE: All readings on this page are generated "
        "for demonstration. They are not measurements from physical sensors."
    )

    options = get_pond_options()

    if not options:
        st.warning("Add a pond before starting the simulation.")
        return

    selected = st.selectbox(
        "Select Simulation Pond",
        list(options.keys()),
        key="simulation_pond"
    )

    pond_id = options[selected]

    st.subheader("⚙️ Simulation Controls")

    current = st.session_state.simulation_readings

    col1, col2 = st.columns(2)

    with col1:

        temperature = st.slider(
            "🌡️ Temperature (°C)",
            10.0, 40.0,
            float(current["temperature"]),
            0.5,
            key="sim_temp"
        )

        ph = st.slider(
            "🧪 pH Level",
            4.0, 11.0,
            float(current["ph"]),
            0.1,
            key="sim_ph"
        )

    with col2:

        oxygen = st.slider(
            "💨 Dissolved Oxygen (mg/L)",
            0.0, 15.0,
            float(current["oxygen"]),
            0.1,
            key="sim_oxygen"
        )

        turbidity = st.slider(
            "💧 Turbidity (NTU)",
            0.0, 100.0,
            float(current["turbidity"]),
            1.0,
            key="sim_turbidity"
        )

    # Save current slider values in session state.

    st.session_state.simulation_readings = {
        "temperature": temperature,
        "ph": ph,
        "oxygen": oxygen,
        "turbidity": turbidity
    }

    st.divider()

    st.subheader("📊 Simulated Water Readings")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Temperature", f"{temperature:.1f} °C")
    c2.metric("pH", f"{ph:.1f}")
    c3.metric("Oxygen", f"{oxygen:.1f} mg/L")
    c4.metric("Turbidity", f"{turbidity:.1f} NTU")

    # Analyze the simulated values.

    problems = assess_water(
        temperature,
        ph,
        oxygen,
        turbidity
    )

    st.subheader("🧠 Simulation Analysis")

    if not problems:

        st.markdown("""
        <div class="alert-normal">
            <b>🟢 NORMAL STATUS</b><br>
            No abnormal values detected by the prototype rules.
        </div>
        """, unsafe_allow_html=True)

    else:

        for severity, message in problems:

            if severity == "Critical":

                st.markdown(f"""
                <div class="alert-critical">
                    <b>🔴 CRITICAL ALERT</b><br>
                    {message}
                </div>
                """, unsafe_allow_html=True)

            else:

                st.markdown(f"""
                <div class="alert-warning">
                    <b>🟠 WARNING</b><br>
                    {message}
                </div>
                """, unsafe_allow_html=True)

    # Simulation actions.

    st.divider()

    col1, col2, col3 = st.columns(3)

    with col1:

        if st.button(
            "🎲 Generate Random Reading",
            use_container_width=True
        ):

            st.session_state.simulation_readings = {
                "temperature": round(random.uniform(18, 36), 1),
                "ph": round(random.uniform(5.5, 9.5), 1),
                "oxygen": round(random.uniform(2, 10), 1),
                "turbidity": round(random.uniform(5, 75), 1)
            }

            st.rerun()

    with col2:

        if st.button(
            "💾 Save Simulation Reading",
            use_container_width=True
        ):

            record_water_reading(
                pond_id,
                temperature,
                ph,
                oxygen,
                turbidity,
                "Simulation"
            )

            for severity, message in problems:

                add_alert(
                    pond_id,
                    "Simulation",
                    message,
                    severity
                )

            st.success(
                "Simulation reading saved and marked as Simulation."
            )

            st.rerun()

    with col3:

        if st.button(
            "🔄 Reset Values",
            use_container_width=True
        ):

            st.session_state.simulation_readings = {
                "temperature": 27.0,
                "ph": 7.5,
                "oxygen": 6.5,
                "turbidity": 20.0
            }

            st.rerun()

    # Simulation history.

    st.divider()

    st.subheader("📈 Simulation History")

    all_readings = load_readings(pond_id)

    if not all_readings.empty:

        simulation_history = all_readings[
            all_readings["source"] == "Simulation"
        ].head(30)

        if not simulation_history.empty:

            st.dataframe(
                simulation_history,
                use_container_width=True,
                hide_index=True
            )

            fig = px.line(
                simulation_history.sort_values("id"),
                x="created_at",
                y=["temperature", "ph", "oxygen", "turbidity"],
                markers=True,
                title="Simulation Parameters Over Time"
            )

            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color=COLORS["text"]
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.info("No simulation readings saved yet.")

    else:

        st.info("No simulation history available.")


# ============================================================
# 2. PRESENTATION MODE
# ============================================================

def show_presentation():

    section_title(
        "🎤 AquaSmart AI Presentation",
        "Project presentation for evaluation and demonstration."
    )

    st.info(
        "Presentation Mode introduces the project and its "
        "proposed technology. Simulation data is clearly identified."
    )

    slides = [

        {
            "title": "🐟 AquaSmart AI",
            "subtitle": "Smart Fish Farm Management System",
            "content": [
                "Smart Monitoring",
                "Healthier Fish",
                "Sustainable Future"
            ]
        },

        {
            "title": "🌍 The Problem",
            "subtitle": "Challenges in Fish Farming",
            "content": [
                "Water quality can change over time.",
                "Low dissolved oxygen can threaten fish health.",
                "Manual monitoring may delay the discovery of problems.",
                "Feed management requires accurate farm information."
            ]
        },

        {
            "title": "💡 Our Solution",
            "subtitle": "Introducing AquaSmart AI",
            "content": [
                "A smart fish farm management system.",
                "Water quality monitoring.",
                "Data analysis and anomaly detection.",
                "Alerts to support farm managers.",
                "Smart feeding estimates."
            ]
        },

        {
            "title": "⚙️ How It Works",
            "subtitle": "IoT and Data Processing",
            "content": [
                "1. Sensors collect water data.",
                "2. ESP32 collects sensor readings.",
                "3. Wi-Fi transfers data.",
                "4. Python processes the readings.",
                "5. The dashboard displays information.",
                "6. The system identifies potential problems."
            ]
        },

        {
            "title": "🧠 Artificial Intelligence",
            "subtitle": "AI in AquaSmart",
            "content": [
                "Analyzing water-quality measurements.",
                "Detecting unusual readings.",
                "Supporting farm management decisions.",
                "Providing information for better monitoring."
            ]
        },

        {
            "title": "📊 Smart Dashboard",
            "subtitle": "One Place for Farm Information",
            "content": [
                "Pond management.",
                "Water monitoring.",
                "Alerts and reports.",
                "Feeding records.",
                "Arabic and English interface."
            ]
        },

        {
            "title": "🌱 Sustainable Development",
            "subtitle": "Supporting Sustainable Aquaculture",
            "content": [
                "SDG 2: Zero Hunger.",
                "SDG 9: Industry, Innovation and Infrastructure.",
                "SDG 12: Responsible Consumption and Production.",
                "SDG 14: Life Below Water."
            ]
        },

        {
            "title": "🚀 Our Future Vision",
            "subtitle": "From Prototype to Smart Farm",
            "content": [
                "Connecting physical water sensors.",
                "Improving AI analysis using collected data.",
                "Developing automated data collection.",
                "Supporting healthier and more sustainable fish farms."
            ]
        },

        {
            "title": "💙 Thank You",
            "subtitle": "AquaSmart AI",
            "content": [
                "Smart Monitoring",
                "Healthier Fish",
                "Sustainable Future",
                "Thank you for your attention!"
            ]
        }

    ]

    if "presentation_slide" not in st.session_state:
        st.session_state.presentation_slide = 0

    total_slides = len(slides)

    current_slide = st.session_state.presentation_slide

    slide = slides[current_slide]

    st.progress(
        (current_slide + 1) / total_slides
    )

    st.markdown(f"""
    <div style="
        background:linear-gradient(130deg,#075985,#087EAD,#35B8D5);
        border-radius:22px;
        padding:35px 25px;
        color:white;
        text-align:center;
        min-height:320px;
    ">

        <div style="font-size:45px;">🐟 💧 🐠</div>

        <h1 style="
            color:white;
            font-size:32px;
            margin-top:25px;
        ">{slide["title"]}</h1>

        <h3 style="
            color:#E0F7FF;
            font-size:18px;
        ">{slide["subtitle"]}</h3>

        <div style="
            margin-top:30px;
            font-size:16px;
            line-height:2.1;
            color:white;
        ">
            {"<br>".join(slide["content"])}
        </div>

        <div style="
            margin-top:25px;
            color:#E0F7FF;
        ">
            Slide {current_slide + 1} / {total_slides}
        </div>

    </div>
    """, unsafe_allow_html=True)

    st.divider()

    col1, col2, col3 = st.columns(3)

    with col1:

        if st.button(
            "⬅️ Previous",
            use_container_width=True,
            disabled=current_slide == 0
        ):

            st.session_state.presentation_slide -= 1
            st.rerun()

    with col2:

        if st.button(
            "🔄 Start Again",
            use_container_width=True
        ):

            st.session_state.presentation_slide = 0
            st.rerun()

    with col3:

        if st.button(
            "Next ➡️",
            use_container_width=True,
            disabled=current_slide == total_slides - 1
        ):

            st.session_state.presentation_slide += 1
            st.rerun()

    st.caption(
        "Tip: Use the Simulation page to demonstrate "
        "water-quality changes during your presentation."
    )


# ============================================================
# 3. ABOUT PROJECT
# ============================================================

def show_about():

    section_title(
        "ℹ️ About AquaSmart AI",
        "Smart Fish Farm Management System"
    )

    st.markdown("""
    <div class="aqua-card">

        <h2 style="color:#168BC1;">🐟 AquaSmart AI</h2>

        <p>
        AquaSmart AI is a smart fish farm management system
        designed to support aquaculture through water monitoring,
        data analysis, alerts and smart feeding estimates.
        </p>

        <h3>🎯 Project Goals</h3>

        <ul>
            <li>Improve water-quality monitoring.</li>
            <li>Support early identification of unusual readings.</li>
            <li>Organize fish farm information.</li>
            <li>Support responsible feed management.</li>
            <li>Promote sustainable aquaculture.</li>
        </ul>

        <h3>⚙️ Technologies</h3>

        <ul>
            <li>Python</li>
            <li>Streamlit</li>
            <li>SQLite</li>
            <li>Pandas</li>
            <li>Plotly</li>
            <li>ESP32 and IoT — planned hardware integration</li>
        </ul>

        <h3>🌱 Sustainable Development Goals</h3>

        <p>
        SDG 2 • SDG 9 • SDG 12 • SDG 14
        </p>

        <h3>🚀 Prototype Version 3.0</h3>

        <p>
        Smart Monitoring • Healthier Fish • Sustainable Future
        </p>

    </div>
    """, unsafe_allow_html=True)

    st.caption(
        "Note: The current software prototype can use manual "
        "and simulated data. Physical sensor integration must "
        "be completed separately."
    )


# ============================================================
# 4. FINAL PAGE ROUTING
# ============================================================

current_page = st.session_state.current_page

if current_page == "dashboard":

    show_dashboard()

elif current_page == "ponds":

    show_pond_management()

elif current_page == "monitoring":

    show_monitoring()

elif current_page == "ai_analysis":

    show_ai_analysis()

elif current_page == "assistant":

    show_assistant()

elif current_page == "feeding":

    show_feeding()

elif current_page == "alerts":

    show_alerts()

elif current_page == "reports":

    show_reports()

elif current_page == "simulation":

    show_simulation()

elif current_page == "presentation":

    show_presentation()

elif current_page == "about":

    show_about()


# ============================================================
# 5. FOOTER
# ============================================================

st.markdown("""
<div class="footer">

    🐟 AquaSmart AI<br>

    Smart Monitoring • Healthier Fish • Sustainable Future<br>

    Prototype Version 3.0 | 2026

</div>
""", unsafe_allow_html=True)

# ============================================================
# END OF AQUASMART AI VERSION 3.0
# ============================================================



