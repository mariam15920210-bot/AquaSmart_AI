
import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import random
from datetime import datetime
# ==================================================
# AQUASMART AI - SMART FISH FARM MANAGEMENT SYSTEM
# ==================================================
st.set_page_config(
    page_title="AquaSmart AI",
    page_icon="🐟",
    layout="wide",
    initial_sidebar_state="expanded"
)
DB_NAME = "aquasmart.db"
# -------------------- TRANSLATIONS --------------------
T = {
    "en": {
        "dashboard": "Dashboard",
        "monitoring": "Water Monitoring",
        "ai": "AI Analysis",
        "feeding": "Smart Feeding",
        "alerts": "Alerts",
        "reports": "Reports",
        "about": "About Project",
        "overview": "Farm Overview",
        "temperature": "Temperature",
        "ph": "pH Level",
        "oxygen": "Dissolved Oxygen",
        "turbidity": "Turbidity",
        "pond": "Pond",
        "select_pond": "Select Pond",
        "latest": "Latest Readings",
        "history": "Readings History",
        "add_reading": "Add New Reading",
        "new_demo": "Generate Demo Reading",
        "saved": "Reading saved successfully!",
        "demo_warning": "Demo readings are simulated, not real sensor measurements.",
        "source": "Source",
        "simulated": "Simulated",
        "manual": "Manual",
        "analysis": "Preliminary AI Analysis",
        "no_alerts": "No unusual readings found.",
        "attention": "Some readings need attention.",
        "not_diagnosis": "Alerts are indicators for review, not a fish disease diagnosis.",
        "fish_count": "Number of Fish",
        "weight": "Average Fish Weight (grams)",
        "rate": "Feeding Rate (%)",
        "calculate": "Calculate Feed",
        "biomass": "Estimated Biomass",
        "feed": "Estimated Feed Amount",
        "expert": "Choose the feeding rate with an aquaculture specialist.",
        "download": "Download CSV Report",
        "no_data": "No readings available.",
        "status": "System Status",
        "hardware": "Hardware Connection",
        "not_connected": "Not connected",
        "records": "Total Readings",
        "advice": "Check readings regularly and consult a qualified aquaculture specialist.",
        "add_manual": "Add Manual Reading",
        "save": "Save Reading",
        "date": "Date and Time",
        "temperature_help": "Water temperature in Celsius",
        "ph_help": "Water pH value",
        "oxygen_help": "Dissolved oxygen in mg/L",
        "turbidity_help": "Turbidity in NTU",
        "welcome": "Smart Monitoring • Healthier Fish • Sustainable Future",
        "language": "Language",
        "light": "Light Mode",
        "dark": "Dark Mode",
        "page": "Choose Page",
        "prototype": "Prototype Information",
        "prototype_text": "The prototype is planned to use an ESP32 and a waterproof DS18B20 temperature sensor. Other sensors can be added later.",
        "status_note": "This application is not connected to physical sensors yet.",
        "temp_alert": "High temperature reading",
        "ph_alert": "pH reading needs checking",
        "oxygen_alert": "Low dissolved oxygen reading",
        "turbidity_alert": "High turbidity reading",
        "about_text": "AquaSmart AI is a smart fish farm management system. It aims to monitor water quality, detect unusual readings, and support better feeding decisions.",
        "technologies": "Project Technologies",
        "goals": "Sustainable Development Goals",
        "refresh": "Refresh Data",
        "pond_name": "Pond Name",
        "no_history": "No history for this pond.",
        "all_ponds": "All Ponds",
        "clear_note": "The current analysis uses preliminary rules. A trained machine learning model can be added when enough real data is collected."
    },
    "ar": {
        "dashboard": "لوحة التحكم",
        "monitoring": "مراقبة المياه",
        "ai": "تحليل الذكاء الاصطناعي",
        "feeding": "التغذية الذكية",
        "alerts": "التنبيهات",
        "reports": "التقارير",
        "about": "عن المشروع",
        "overview": "نظرة عامة على المزرعة",
        "temperature": "درجة الحرارة",
        "ph": "درجة الحموضة",
        "oxygen": "الأكسجين الذائب",
        "turbidity": "عكارة المياه",
        "pond": "الحوض",
        "select_pond": "اختاري الحوض",
        "latest": "أحدث القراءات",
        "history": "سجل القراءات",
        "add_reading": "إضافة قراءة جديدة",
        "new_demo": "إنشاء قراءة تجريبية",
        "saved": "تم حفظ القراءة بنجاح!",
        "demo_warning": "القراءات التجريبية محاكاة وليست قياسات حقيقية من الحساسات.",
        "source": "مصدر القراءة",
        "simulated": "تجريبية",
        "manual": "يدوية",
        "analysis": "التحليل المبدئي الذكي",
        "no_alerts": "لم يتم اكتشاف قراءات غير معتادة.",
        "attention": "بعض القراءات تحتاج إلى مراجعة.",
        "not_diagnosis": "التنبيهات مؤشرات للمراجعة وليست تشخيصًا لأمراض الأسماك.",
        "fish_count": "عدد الأسماك",
        "weight": "متوسط وزن السمكة (جرام)",
        "rate": "نسبة التغذية (%)",
        "calculate": "احسبي كمية العلف",
        "biomass": "الكتلة الحيوية التقديرية",
        "feed": "كمية العلف التقديرية",
        "expert": "يجب تحديد نسبة التغذية بالتعاون مع متخصص في الاستزراع السمكي.",
        "download": "تحميل تقرير CSV",
        "no_data": "لا توجد قراءات متاحة.",
        "status": "حالة النظام",
        "hardware": "اتصال الأجهزة",
        "not_connected": "غير متصل",
        "records": "إجمالي القراءات",
        "advice": "راجعي القراءات باستمرار واستشيري متخصصًا في الاستزراع السمكي.",
        "add_manual": "إضافة قراءة يدوية",
        "save": "حفظ القراءة",
        "date": "التاريخ والوقت",
        "temperature_help": "درجة حرارة المياه بالسيلسيوس",
        "ph_help": "قيمة درجة الحموضة",
        "oxygen_help": "الأكسجين الذائب بوحدة mg/L",
        "turbidity_help": "العكارة بوحدة NTU",
        "welcome": "مراقبة ذكية • أسماك أكثر صحة • مستقبل مستدام",
        "language": "اللغة",
        "light": "الوضع النهاري",
        "dark": "الوضع الليلي",
        "page": "اختاري الصفحة",
        "prototype": "معلومات النموذج الأولي",
        "prototype_text": "من المخطط أن يستخدم النموذج الأولي لوحة ESP32 وحساس حرارة مقاومًا للماء DS18B20، ويمكن إضافة حساسات أخرى لاحقًا.",
        "status_note": "التطبيق الحالي غير متصل بالحساسات الفعلية حتى الآن.",
        "temp_alert": "قراءة درجة الحرارة مرتفعة",
        "ph_alert": "قراءة درجة الحموضة تحتاج إلى مراجعة",
        "oxygen_alert": "قراءة الأكسجين الذائب منخفضة",
        "turbidity_alert": "قراءة عكارة المياه مرتفعة",
        "about_text": "AquaSmart AI هو نظام ذكي لإدارة المزارع السمكية. يهدف إلى مراقبة جودة المياه واكتشاف القراءات غير المعتادة والمساعدة في اتخاذ قرارات أفضل بشأن التغذية.",
        "technologies": "تقنيات المشروع",
        "goals": "أهداف التنمية المستدامة",
        "refresh": "تحديث البيانات",
        "pond_name": "اسم الحوض",
        "no_history": "لا يوجد سجل لهذا الحوض.",
        "all_ponds": "كل الأحواض",
        "clear_note": "يعتمد التحليل الحالي على قواعد مبدئية. يمكن إضافة نموذج تعلم آلي مدرّب بعد جمع بيانات حقيقية كافية."
    }
}
if "language" not in st.session_state:
    st.session_state.language = "en"
if "theme" not in st.session_state:
    st.session_state.theme = "light"
def tr(key):
    return T[st.session_state.language][key]
# -------------------- DATABASE --------------------
def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)
def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pond TEXT NOT NULL,
                temperature REAL NOT NULL,
                ph REAL NOT NULL,
                oxygen REAL NOT NULL,
                turbidity REAL NOT NULL,
                source TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        conn.commit()
def save_reading(pond, temperature, ph, oxygen, turbidity, source):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO readings
            (pond, temperature, ph, oxygen, turbidity, source, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            pond, temperature, ph, oxygen, turbidity,
            source, datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))
        conn.commit()
def get_readings(pond=None):
    with get_connection() as conn:
        if pond and pond != "All":
            df = pd.read_sql_query(
                "SELECT * FROM readings WHERE pond = ? ORDER BY id DESC",
                conn, params=(pond,)
            )
        else:
            df = pd.read_sql_query(
                "SELECT * FROM readings ORDER BY id DESC", conn
            )
    return df
initialize_database()
# Add sample readings only if the database is empty.
if get_readings().empty:
    for i in range(8):
        save_reading(
            "Pond 1",
            round(random.uniform(25, 29), 1),
            round(random.uniform(7.0, 8.2), 2),
            round(random.uniform(5.5, 8.0), 2),
            round(random.uniform(5, 25), 1),
            "Simulated"
        )
# -------------------- THEME --------------------
if st.session_state.theme == "light":
    C = {
        "bg": "#EAF5FF",
        "sidebar": "#DCEEFF",
        "card": "#FFFFFF",
        "text": "#18324F",
        "muted": "#5C7188",
        "primary": "#1976D2",
        "secondary": "#35B8D5",
        "border": "#D4E6F6",
        "chart": "#FFFFFF"
    }
else:
    C = {
        "bg": "#101E32",
        "sidebar": "#172B43",
        "card": "#1D3049",
        "text": "#F0F6FC",
        "muted": "#B7CBE0",
        "primary": "#75B9FF",
        "secondary": "#48C7DE",
        "border": "#38516D",
        "chart": "#1D3049"
    }
# -------------------- CUSTOM CSS --------------------

# -------------------- RESPONSIVE CUSTOM CSS --------------------

st.markdown(f"""
<style>

/* Main application */
.stApp {{
    background-color: {C["bg"]};
    color: {C["text"]};
}}

[data-testid="stSidebar"] {{
    background-color: {C["sidebar"]};
}}

[data-testid="stHeader"] {{
    background-color: transparent;
}}

/* Main title */
.main-title {{
    background: linear-gradient(115deg, #15365B, #1976D2, #35B8D5);
    border-radius: 20px;
    padding: 25px;
    text-align: center;
    margin-bottom: 20px;
    width: 100%;
    box-sizing: border-box;
}}

.main-title h1 {{
    color: white !important;
    font-size: clamp(24px, 4vw, 38px);
    font-weight: 800;
    margin: 0;
}}

.main-title p {{
    color: #E4F7FF !important;
    font-size: clamp(12px, 2vw, 15px);
    margin-top: 8px;
}}

/* Metric cards */
div[data-testid="stMetric"] {{
    background: {C["card"]};
    border: 1px solid {C["border"]};
    padding: 16px;
    border-radius: 16px;
    min-width: 0;
    box-sizing: border-box;
}}

div[data-testid="stMetric"] label,
div[data-testid="stMetric"] [data-testid="stMetricValue"] {{
    color: {C["text"]} !important;
    overflow-wrap: anywhere;
}}

/* Buttons */
.stButton > button,
.stDownloadButton > button,
.stFormSubmitButton > button {{
    border-radius: 12px;
    min-height: 44px;
    font-weight: 600;
    border: 1px solid {C["border"]};
    width: 100%;
    white-space: normal;
}}

/* Inputs */
.stTextInput input,
.stNumberInput input,
.stSelectbox div[data-baseweb="select"] {{
    border-radius: 10px;
}}

/* Cards */
.info-box {{
    background: {C["card"]};
    border: 1px solid {C["border"]};
    border-radius: 16px;
    padding: 18px;
    margin-bottom: 12px;
    box-sizing: border-box;
}}

/* Tables */
[data-testid="stDataFrame"] {{
    width: 100%;
    overflow-x: auto;
}}

/* Charts */
[data-testid="stPlotlyChart"] {{
    width: 100%;
    max-width: 100%;
    overflow: hidden;
}}

/* General layout */
.block-container {{
    width: 100%;
    max-width: 1500px;
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}}

hr {{
    border-color: {C["border"]};
}}

/* Tablet screens */
@media screen and (max-width: 900px) {{
    .block-container {{
        padding-left: 1.2rem;
        padding-right: 1.2rem;
    }}

    [data-testid="stHorizontalBlock"] {{
        flex-wrap: wrap;
        gap: 12px;
    }}

    [data-testid="stHorizontalBlock"] > [data-testid="column"] {{
        min-width: 45% !important;
    }}
}}

/* Mobile screens */
@media screen and (max-width: 600px) {{
    .block-container {{
        padding-left: 0.7rem;
        padding-right: 0.7rem;
        padding-top: 0.8rem;
    }}

    .main-title {{
        padding: 18px 10px;
        border-radius: 14px;
    }}

    [data-testid="stHorizontalBlock"] {{
        flex-direction: column;
        gap: 10px;
    }}

    [data-testid="stHorizontalBlock"] > [data-testid="column"] {{
        width: 100% !important;
        min-width: 100% !important;
        flex: 1 1 100% !important;
    }}

    div[data-testid="stMetric"] {{
        padding: 12px;
    }}

    .stButton > button,
    .stDownloadButton > button {{
        min-height: 46px;
        font-size: 14px;
    }}

    h1 {{
        font-size: 25px !important;
    }}

    h2 {{
        font-size: 21px !important;
    }}

    h3 {{
        font-size: 18px !important;
    }}
}}

</style>
""", unsafe_allow_html=True)

# -------------------- TOP BAR --------------------
top1, top2, top3 = st.columns([5, 2, 2])
with top2:
    language_choice = st.selectbox(
        "🌐 Language / اللغة",
        ["English", "العربية"],
        index=0 if st.session_state.language == "en" else 1,
        key="language_select"
    )
    new_language = "en" if language_choice == "English" else "ar"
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
            "dark" if st.session_state.theme == "light" else "light"
        )
        st.rerun()
# -------------------- HEADER --------------------
st.markdown("""
<div class="main-title">
    <h1>🐟 AquaSmart AI</h1>
    <p>Smart Monitoring • Healthier Fish • Sustainable Future</p>
</div>
""", unsafe_allow_html=True)
# -------------------- SIDEBAR --------------------
PAGES = {
    "dashboard": tr("dashboard"),
    "monitoring": tr("monitoring"),
    "ai": tr("ai"),
    "feeding": tr("feeding"),
    "alerts": tr("alerts"),
    "reports": tr("reports"),
    "about": tr("about")
}
with st.sidebar:
    st.markdown("# 🐟 AquaSmart AI")
    st.caption(tr("welcome"))
    st.divider()
    page = st.radio(
        tr("page"),
        list(PAGES.keys()),
        format_func=lambda x: PAGES[x],
        label_visibility="collapsed"
    )
    st.divider()
    st.info(tr("demo_warning"))
# -------------------- ANALYSIS --------------------
def analyze_reading(row):
    messages = []
    if row["temperature"] > 30:
        messages.append(tr("temp_alert"))
    if row["ph"] < 6.5 or row["ph"] > 8.5:
        messages.append(tr("ph_alert"))
    if row["oxygen"] < 5:
        messages.append(tr("oxygen_alert"))
    if row["turbidity"] > 30:
        messages.append(tr("turbidity_alert"))
    return messages
df_all = get_readings()
pond_names = (
    sorted(df_all["pond"].dropna().unique().tolist())
    if not df_all.empty else ["Pond 1"]
)
# ==================================================
# DASHBOARD
# ==================================================
if page == "dashboard":
    st.subheader("📊 " + tr("overview"))
    chosen_pond = st.selectbox(
        tr("select_pond"),
        pond_names,
        key="dashboard_pond"
    )
    df = get_readings(chosen_pond)
    if not df.empty:
        latest = df.iloc[0]
        st.caption(tr("latest"))
        a, b, c, d = st.columns(4)
        a.metric(
            "🌡️ " + tr("temperature"),
            f'{latest["temperature"]:.1f} °C'
        )
        b.metric(
            "🧪 " + tr("ph"),
            f'{latest["ph"]:.2f}'
        )
        c.metric(
            "💧 " + tr("oxygen"),
            f'{latest["oxygen"]:.2f} mg/L'
        )
        d.metric(
            "🌊 " + tr("turbidity"),
            f'{latest["turbidity"]:.1f} NTU'
        )
        st.divider()
        left, right = st.columns(2)
        with left:
            st.subheader("📈 " + tr("history"))
            chart_df = df.head(20).iloc[::-1]
            fig = px.line(
                chart_df,
                x="created_at",
                y="temperature",
                markers=True,
                title=tr("temperature")
            )
            fig.update_layout(
                plot_bgcolor=C["chart"],
                paper_bgcolor=C["chart"],
                font_color=C["text"]
            )
            st.plotly_chart(fig, use_container_width=True)
        with right:
            st.subheader("🚨 " + tr("alerts"))
            current_alerts = analyze_reading(latest)
            if current_alerts:
                for message in current_alerts:
                    st.warning("⚠️ " + message)
                st.caption(tr("not_diagnosis"))
            else:
                st.success(tr("no_alerts"))
        st.subheader("📋 " + tr("status"))
        s1, s2, s3 = st.columns(3)
        s1.metric(tr("records"), len(df))
        s2.metric(tr("source"), tr("simulated"))
        s3.metric(tr("hardware"), tr("not_connected"))
        st.info(tr("advice"))
    else:
        st.info(tr("no_data"))
    st.divider()
    st.subheader("➕ " + tr("add_reading"))
    if st.button("🎲 " + tr("new_demo")):
        save_reading(
            chosen_pond,
            round(random.uniform(24, 32), 1),
            round(random.uniform(6.0, 9.0), 2),
            round(random.uniform(3.5, 8.5), 2),
            round(random.uniform(5, 40), 1),
            "Simulated"
        )
        st.success(tr("saved"))
        st.rerun()
# ==================================================
# WATER MONITORING
# ==================================================
elif page == "monitoring":
    st.subheader("💧 " + tr("monitoring"))
    chosen_pond = st.selectbox(
        tr("select_pond"),
        pond_names,
        key="monitoring_pond"
    )
    df = get_readings(chosen_pond)
    if not df.empty:
        measurements = {
            "Temperature": ("temperature", tr("temperature"), "°C"),
            "pH": ("ph", tr("ph"), ""),
            "Oxygen": ("oxygen", tr("oxygen"), "mg/L"),
            "Turbidity": ("turbidity", tr("turbidity"), "NTU")
        }
        selected = st.selectbox(
            tr("monitoring"),
            list(measurements.keys()),
            format_func=lambda x: measurements[x][1]
        )
        column, label, unit = measurements[selected]
        chart_df = df.sort_values("id")
        fig = px.line(
            chart_df,
            x="created_at",
            y=column,
            markers=True,
            title=label
        )
        fig.update_layout(
            plot_bgcolor=C["chart"],
            paper_bgcolor=C["chart"],
            font_color=C["text"],
            yaxis_title=f"{label} {unit}"
        )
        st.plotly_chart(fig, use_container_width=True)
        st.subheader("📋 " + tr("history"))
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info(tr("no_history"))
    st.divider()
    st.subheader("✍️ " + tr("add_manual"))
    with st.form("manual_reading_form"):
        pond = st.text_input(tr("pond_name"), value="Pond 1")
        x1, x2 = st.columns(2)
        with x1:
            temperature = st.number_input(
                tr("temperature"), min_value=-5.0,
                max_value=60.0, value=27.0, step=0.1
            )
            ph = st.number_input(
                tr("ph"), min_value=0.0,
                max_value=14.0, value=7.5, step=0.1
            )
        with x2:
            oxygen = st.number_input(
                tr("oxygen"), min_value=0.0,
                max_value=30.0, value=6.0, step=0.1
            )
            turbidity = st.number_input(
                tr("turbidity"), min_value=0.0,
                max_value=500.0, value=15.0, step=0.5
            )
        submitted = st.form_submit_button(
            "💾 " + tr("save"),
            use_container_width=True
        )
        if submitted:
            if pond.strip():
                save_reading(
                    pond.strip(), temperature, ph,
                    oxygen, turbidity, "Manual"
                )
                st.success(tr("saved"))
                st.rerun()
            else:
                st.error(tr("pond_name"))
# ==================================================
# AI ANALYSIS
# ==================================================
elif page == "ai":
    st.subheader("🤖 " + tr("analysis"))
    df = get_readings()
    if not df.empty:
        latest = df.iloc[0]
        messages = analyze_reading(latest)
        st.markdown("### " + tr("latest"))
        x1, x2, x3, x4 = st.columns(4)
        x1.metric(tr("temperature"), f'{latest["temperature"]:.1f} °C')
        x2.metric(tr("ph"), f'{latest["ph"]:.2f}')
        x3.metric(tr("oxygen"), f'{latest["oxygen"]:.2f} mg/L')
        x4.metric(tr("turbidity"), f'{latest["turbidity"]:.1f} NTU')
        st.divider()
        if messages:
            st.warning(tr("attention"))
            for message in messages:
                st.error("⚠️ " + message)
        else:
            st.success(tr("no_alerts"))
        st.info(tr("not_diagnosis"))
        st.caption(tr("clear_note"))
    else:
        st.info(tr("no_data"))
# ==================================================
# SMART FEEDING
# ==================================================
elif page == "feeding":
    st.subheader("🐟 " + tr("feeding"))
    st.info(tr("expert"))
    
fish_count = st.number_input(
    tr("fish_count"),
    min_value=1,
    max_value=10000000,
    value=1000,
    step=100
)
average_weight = st.number_input(
    tr("weight"),
    min_value=1.0,
    max_value=5000.0,
    value=100.0,
    step=5.0
)
feeding_rate = st.number_input(
    tr("rate"),
    min_value=0.1,
    max_value=10.0,
    value=2.0,
    step=0.1
)
if st.button("🧮 " + tr("calculate"), use_container_width=True):
    biomass = fish_count * average_weight / 1000
    feed_amount = biomass * feeding_rate / 100
    st.divider()
    x1, x2 = st.columns(2)
    x1.metric(
        "⚖️ " + tr("biomass"),
        f"{biomass:,.2f} kg"
    )
    x2.metric(
        "🌾 " + tr("feed"),
        f"{feed_amount:,.2f} kg"
    )
    st.success(tr("expert"))
# ==================================================
# ALERTS
# ==================================================
elif page == "alerts":
    st.subheader("🚨 " + tr("alerts"))
    df = get_readings()
    if not df.empty:
        alert_count = 0
        for _, row in df.iterrows():
            messages = analyze_reading(row)
            if messages:
                alert_count += 1
                st.warning(
                    f'⚠️ {row["pond"]} | {row["created_at"]}'
                )
                for message in messages:
                    st.write("• " + message)
        if alert_count == 0:
            st.success(tr("no_alerts"))
        st.caption(tr("not_diagnosis"))
    else:
        st.info(tr("no_data"))
# ==================================================
# REPORTS
# ==================================================
elif page == "reports":
    st.subheader("📑 " + tr("reports"))
    df = get_readings()
    if not df.empty:
        st.metric(tr("records"), len(df))
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )
        csv_data = df.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            label="📥 " + tr("download"),
            data=csv_data,
            file_name="AquaSmart_Report.csv",
            mime="text/csv",
            use_container_width=True
        )
        st.divider()
        chart = px.bar(
            df.groupby("pond", as_index=False)["temperature"].mean(),
            x="pond",
            y="temperature",
            title=tr("temperature")
        )
        chart.update_layout(
            plot_bgcolor=C["chart"],
            paper_bgcolor=C["chart"],
            font_color=C["text"]
        )
        st.plotly_chart(chart, use_container_width=True)
    else:
        st.info(tr("no_data"))
# ==================================================
# ABOUT PROJECT
# ==================================================
elif page == "about":
    st.subheader("🐟 AquaSmart AI")
    st.markdown(
        f'<div class="info-box">{tr("about_text")}</div>',
        unsafe_allow_html=True
    )
    st.subheader("⚙️ " + tr("technologies"))
    technologies = [
        ("📡 IoT Sensors", "Water data collection"),
        ("🔌 ESP32", "Microcontroller"),
        ("📶 Wi-Fi", "Wireless communication"),
        ("📨 MQTT / HiveMQ", "Message transfer"),
        ("🐍 Python", "Data processing"),
        ("🤖 AI", "Unusual pattern detection"),
        ("📊 Streamlit", "Interactive dashboard"),
        ("📩 Telegram", "Future alert integration")
    ]
    for name, description in technologies:
        st.markdown(
            f'<div class="info-box"><b>{name}</b><br>{description}</div>',
            unsafe_allow_html=True
        )
    st.subheader("🌍 " + tr("goals"))
    g1, g2, g3 = st.columns(3)
    g1.info("SDG 2\n\nZero Hunger")
    g2.info("SDG 9\n\nIndustry, Innovation and Infrastructure")
    g3.info("SDG 12\n\nResponsible Consumption and Production")
    st.divider()
    st.subheader("🔧 " + tr("prototype"))
    st.write(tr("prototype_text"))
    st.warning(tr("status_note"))
# ==================================================
# FOOTER
# ==================================================
st.divider()
st.caption(
    "🐟 AquaSmart AI | Smart Monitoring • Healthier Fish • Sustainable Future"
  )
  
0 commit comments
Comments
0
 (0)
Comment
You're not receiving notifications from this thread.

There are no files selected for viewing
