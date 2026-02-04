import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import numpy as np

# -----------------------------------------------------------------------------
# 1. การตั้งค่าหน้าเว็บ (Page Configuration)
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="ระบบบริหารจัดการเครื่องมือวิทยาศาสตร์",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS Customization: ปรับแต่งสีและฟอนต์ให้สวยงาม ทันสมัย
st.markdown("""
<style>
    /* นำเข้าฟอนต์ Sarabun สำหรับภาษาไทย */
    @import url('https://fonts.googleapis.com/css2?family=Sarabun:wght@300;400;600&display=swap');
    
    html, body, [class*="css"]  {
        font-family: 'Sarabun', sans-serif;
    }
    
    /* ปรับแต่ง Header */
    h1 { color: #2c3e50; font-weight: 600; }
    h2, h3 { color: #34495e; }
    
    /* ปรับแต่ง Sidebar */
    [data-testid="stSidebar"] {
        background-color: #f8f9fa;
        border-right: 1px solid #e9ecef;
    }
    
    /* Metric Cards (การ์ดตัวเลข KPI) */
    div[data-testid="metric-container"] {
        background-color: white;
        padding: 15px;
        border-radius: 12px;
        box-shadow: 0 2px 5px rgba(0,0,0,0.05);
        border-left: 5px solid #3498db;
        transition: transform 0.2s;
    }
    div[data-testid="metric-container"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
    }
    
    /* สไตล์สำหรับลิงก์เอกสาร */
    a.doc-link {
        text-decoration: none;
        background-color: #27ae60;
        color: white !important;
        padding: 10px 20px;
        border-radius: 30px;
        display: block;
        text-align: center;
        margin-top: 15px;
        font-weight: bold;
        box-shadow: 0 2px 4px rgba(0,0,0,0.2);
        transition: all 0.3s;
    }
    a.doc-link:hover { 
        background-color: #2ecc71; 
        transform: translateY(-2px);
    }
    
    /* กล่องข้อมูลใน Sidebar */
    .info-box {
        background-color: white;
        padding: 15px;
        border-radius: 8px;
        border: 1px solid #e0e0e0;
        margin-bottom: 10px;
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 2. ฟังก์ชันสร้างข้อมูลจำลอง (Demo Mode)
# -----------------------------------------------------------------------------
def create_mock_data():
    """สร้างข้อมูลจำลองกรณีไม่พบไฟล์ CSV เพื่อให้ App ไม่ Error"""
    dates = pd.date_range(start=datetime.now(), periods=10, freq='D')
    data = {
        'Email Address': [f'user{i}@example.com' for i in range(10)],
        'คำนำหน้าชื่อ': ['นาย', 'นางสาว', 'ดร.', 'ผศ.', 'นาย'] * 2,
        'ชื่อ-สกุล': [f'สมชาย ใจดี {i+1}', f'สมหญิง รักเรียน {i+1}', f'ดร.วิจัย เก่งกาจ {i+1}', f'ผศ.สอนดี มีความรู้ {i+1}', f'นายทดสอบ ระบบ {i+1}'] * 2,
        'ประเภทผู้ขอใช้บริการเครื่องมือวิทยาศาสตร์': ['อาจารย์', 'นิสิต', 'นักวิจัย', 'บุคคลภายนอก', 'นิสิต'] * 2,
        'E-mail': [f'contact{i}@test.com' for i in range(10)],
        'เบอร์โทรศัพท์เพื่อติดต่อ': [f'081-234-567{i}' for i in range(10)],
        'คณะ/หน่วยงาน': ['คณะวิทยาศาสตร์', 'คณะวิศวกรรมศาสตร์', 'วิทยาลัยโพธิวิชชาลัย', 'คณะเกษตร', 'คณะวิทยาศาสตร์'] * 2,
        'จุดประสงค์ในการขอใช้บริการ สำหรับงาน': ['งานวิจัย', 'การเรียนการสอน', 'บริการวิชาการ'] * 3 + ['งานวิจัย'],
        'เรื่อง': [f'โครงการวิจัยพัฒนาศักยภาพที่ {i+1}' for i in range(10)],
        'มีความประสงค์ขอใช้บริการสถานที่ อุปกรณ์เเละเครื่องมือวิทยาศาสตร์  สำหรับงาน': ['ห้องปฏิบัติการเคมี', 'เครื่องวัดคุณภาพน้ำ', 'กล้องจุลทรรศน์', 'ห้องเตรียมตัวอย่าง', 'เครื่องวิเคราะห์ดิน'] * 2,
        'จากหัวข้อ มีความประสงค์ขอใช้บริการ  เครื่องมือวิทยาศาสตร์  เครื่องเเก้วเเละอุปกรณ์ทางวิทยาศาสตร์พื้นฐาน อะไรบ้าง ? (โปรดระบุ)': ['บีกเกอร์, ปิเปต', 'pH Meter', 'Microscope', 'Beaker 100ml', 'Soil Analyzer'] * 2,
        'เริ่มขอใช้บริการ': dates,
        'ช่วงเวลาเริ่มขอใช้บริการ': ['09:00:00'] * 10,
        'สิ้นสุดการขอใช้บริการ': dates + timedelta(days=np.random.randint(1, 5)),
        'ช่วงเวลาสิ้นสุดการขอใช้บริการ': ['16:00:00'] * 10,
        'เอกสารแบบฟอร์ม': ['#'] * 10
    }
    df_mock = pd.DataFrame(data)
    df_mock['Fullname'] = df_mock['คำนำหน้าชื่อ'] + " " + df_mock['ชื่อ-สกุล']
    return df_mock

# -----------------------------------------------------------------------------
# 3. โหลดและจัดการข้อมูล (Data Processing)
# -----------------------------------------------------------------------------
@st.cache_data
def load_data():
    # รายชื่อไฟล์ CSV ที่เป็นไปได้
    file_names = [
        'เเบบฟอร์มการขอใช้บริการเครื่องมือวิทยาศาสตร์ (Responses) - Form Responses 1.csv',
        'เเบบฟอร์มการขอใช้บริการเครื่องมือวิทยาศาสตร์ (Responses).xlsx - Form Responses 1.csv'
    ]
    
    df = pd.DataFrame()
    is_mock = False
    
    # พยายามโหลดไฟล์ทีละชื่อ
    for f in file_names:
        try:
            df = pd.read_csv(f)
            break
        except FileNotFoundError:
            continue
            
    # ถ้าหาไฟล์ไม่เจอเลย ให้ใช้ข้อมูลจำลอง
    if df.empty:
        df = create_mock_data()
        is_mock = True

    # ล้างข้อมูลเบื้องต้น
    if 'ชื่อ-สกุล' in df.columns:
        df = df.dropna(subset=['ชื่อ-สกุล'])
    
    # สร้างคอลัมน์ชื่อเต็ม (Fullname)
    if 'Fullname' not in df.columns:
        if 'คำนำหน้าชื่อ' in df.columns and 'ชื่อ-สกุล' in df.columns:
            df['Fullname'] = df['คำนำหน้าชื่อ'].fillna('') + " " + df['ชื่อ-สกุล'].fillna('')
        elif 'ชื่อ-สกุล' in df.columns:
            df['Fullname'] = df['ชื่อ-สกุล']
        else:
            df['Fullname'] = "ไม่ระบุชื่อ"
    
    # แปลงวันที่
    for col in ['เริ่มขอใช้บริการ', 'สิ้นสุดการขอใช้บริการ']:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors='coerce')
            
    return df, is_mock

df, is_demo_mode = load_data()

# แสดงแถบแจ้งเตือนถ้าเป็นโหมดจำลอง
if is_demo_mode:
    st.warning("⚠️ **ไม่พบไฟล์ข้อมูลจริง (CSV)**: ระบบกำลังแสดงผลใน **'โหมดสาธิต (Demo Mode)'** โดยใช้ข้อมูลจำลองแทน (กรุณาวางไฟล์ CSV ในโฟลเดอร์เดียวกับโปรแกรม)")

# -----------------------------------------------------------------------------
# 4. เมนูฝั่งซ้าย (Sidebar Detail View) - ฟีเจอร์เด่น
# -----------------------------------------------------------------------------
st.sidebar.image("https://cdn-icons-png.flaticon.com/512/3081/3081559.png", width=80)
st.sidebar.title("🗂️ รายละเอียดคำขอ")
st.sidebar.markdown("---")

# --- ส่วนที่ 1: ค้นหาและเลือก (Search & Select) ---
st.sidebar.subheader("🔍 ค้นหาผู้ใช้บริการ")
search_query = st.sidebar.text_input("พิมพ์ชื่อเพื่อค้นหา:", "", placeholder="เช่น สมชาย...")

# กรองรายการตามคำค้นหา
if search_query:
    filtered_users = df[df['Fullname'].astype(str).str.contains(search_query, na=False)]
else:
    filtered_users = df

# Dropdown เลือกรายการ
if not filtered_users.empty:
    selected_index = st.sidebar.selectbox(
        "เลือกรายการที่ต้องการดู:",
        options=filtered_users.index,
        format_func=lambda x: f"{filtered_users.loc[x, 'Fullname']} ({str(filtered_users.loc[x, 'เรื่อง'])[:15]}...)"
    )
    
    # ดึงข้อมูลของคนที่ถูกเลือก
    person = df.loc[selected_index]
    
    # --- ส่วนที่ 2: แสดงรายละเอียด (Detail Cards) ---
    
    # กลุ่มข้อมูลส่วนตัว
    with st.sidebar.expander("👤 ข้อมูลผู้ขอใช้บริการ", expanded=True):
        st.markdown(f"**ชื่อ-สกุล:** {person.get('Fullname', '-')}")
        st.markdown(f"**ประเภท:** {person.get('ประเภทผู้ขอใช้บริการเครื่องมือวิทยาศาสตร์', '-')}")
        st.markdown(f"**หน่วยงาน:** {person.get('คณะ/หน่วยงาน', '-')}")
        
    # กลุ่มข้อมูลติดต่อ
    with st.sidebar.expander("📞 ช่องทางติดต่อ", expanded=True):
        st.markdown(f"**Email หลัก:** `{person.get('Email Address', '-')}`")
        st.markdown(f"**Email สำรอง:** `{person.get('E-mail', '-')}`")
        st.markdown(f"**เบอร์โทร:** `{person.get('เบอร์โทรศัพท์เพื่อติดต่อ', '-')}`")

    # กลุ่มรายละเอียดงาน
    st.sidebar.markdown("### 📝 รายละเอียดงาน")
    st.sidebar.info(f"""
    **จุดประสงค์:** {person.get('จุดประสงค์ในการขอใช้บริการ สำหรับงาน', '-')}  
    **เรื่อง:** {person.get('เรื่อง', '-')}
    """)
    
    # กลุ่มเครื่องมือและเวลา
    st.sidebar.markdown("### 📍 เครื่องมือและเวลา")
    st.sidebar.markdown("**สถานที่/เครื่องมือหลัก:**")
    st.sidebar.success(person.get('มีความประสงค์ขอใช้บริการสถานที่ อุปกรณ์เเละเครื่องมือวิทยาศาสตร์  สำหรับงาน', '-'))
    
    st.sidebar.markdown("**รายการอุปกรณ์/เครื่องแก้ว:**")
    st.sidebar.caption(person.get('จากหัวข้อ มีความประสงค์ขอใช้บริการ  เครื่องมือวิทยาศาสตร์  เครื่องเเก้วเเละอุปกรณ์ทางวิทยาศาสตร์พื้นฐาน อะไรบ้าง ? (โปรดระบุ)', '-'))
    
    st.sidebar.markdown("---")
    
    # แสดงวันเวลาแบบ 2 คอลัมน์เล็ก
    c1, c2 = st.sidebar.columns(2)
    with c1:
        st.markdown("**🟢 เริ่ม:**")
        d_start = person.get('เริ่มขอใช้บริการ')
        st.write(d_start.strftime('%d/%m/%Y') if pd.notnull(d_start) else '-')
        st.caption(f"เวลา: {person.get('ช่วงเวลาเริ่มขอใช้บริการ', '-')}")
    with c2:
        st.markdown("**🔴 สิ้นสุด:**")
        d_end = person.get('สิ้นสุดการขอใช้บริการ')
        st.write(d_end.strftime('%d/%m/%Y') if pd.notnull(d_end) else '-')
        st.caption(f"เวลา: {person.get('ช่วงเวลาสิ้นสุดการขอใช้บริการ', '-')}")

    # ปุ่มลิงก์เอกสาร (หาคอลัมน์ที่มีคำว่า 'เอกสารแบบฟอร์ม' หรือ 'https')
    doc_url = None
    # พยายามหาลิงก์จากคอลัมน์ที่มีชื่อใกล้เคียง
    link_cols = [c for c in df.columns if 'เอกสารแบบฟอร์ม' in c and 'https' in str(c)]
    if link_cols:
        doc_url = person.get(link_cols[0])
    
    # ถ้าไม่เจอ ลองหา value ที่เป็นลิงก์ drive ในคอลัมน์อื่น
    if not doc_url:
        for col in df.columns:
            val = str(person.get(col, ''))
            if 'drive.google.com' in val:
                doc_url = val
                break
                
    if doc_url and str(doc_url).startswith('http'):
        st.sidebar.markdown(f'<a href="{doc_url}" target="_blank" class="doc-link">📄 เปิดเอกสารแนบ (Signed)</a>', unsafe_allow_html=True)
    else:
        st.sidebar.markdown('<div style="text-align:center; color:grey;">ไม่มีเอกสารแนบ</div>', unsafe_allow_html=True)

else:
    st.sidebar.warning("ไม่พบรายชื่อที่ค้นหา")

# -----------------------------------------------------------------------------
# 5. Main Dashboard (พื้นที่แสดงผลหลัก) - ฟีเจอร์เด่น
# -----------------------------------------------------------------------------

st.title("🔬 ระบบบริหารจัดการเครื่องมือวิทยาศาสตร์")
st.markdown(f"**สถานะข้อมูล:** {'🟢 ออนไลน์ (Real-time)' if not is_demo_mode else '🟠 ข้อมูลจำลอง (Demo)'} | **อัปเดตล่าสุด:** {datetime.now().strftime('%d/%m/%Y %H:%M')}")
st.markdown("---")

# --- Row 1: KPI Cards (ตัวเลขสำคัญ) ---
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("📝 คำขอทั้งหมด", f"{len(df)} รายการ")
with col2:
    top_dept = df['คณะ/หน่วยงาน'].mode()[0] if not df.empty and 'คณะ/หน่วยงาน' in df.columns else "-"
    st.metric("🏢 หน่วยงานยอดฮิต", top_dept)
with col3:
    unique_users = df['Fullname'].nunique() if 'Fullname' in df.columns else 0
    st.metric("👥 ผู้ใช้งาน (คน)", f"{unique_users}")
with col4:
    # นับจำนวนที่วันสิ้นสุดยังมาไม่ถึง
    if 'สิ้นสุดการขอใช้บริการ' in df.columns:
        active_req = df[df['สิ้นสุดการขอใช้บริการ'] >= datetime.now()].shape[0]
        st.metric("⏳ กำลังดำเนินการ/ล่วงหน้า", f"{active_req} รายการ")

st.markdown("---")

# --- Row 2: Charts (กราฟ Interactive) ---
c1, c2 = st.columns([4, 6]) # แบ่งสัดส่วนซ้ายขวา 40:60

with c1:
    st.subheader("📊 สัดส่วนประเภทผู้ใช้งาน")
    if 'ประเภทผู้ขอใช้บริการเครื่องมือวิทยาศาสตร์' in df.columns:
        pie_data = df['ประเภทผู้ขอใช้บริการเครื่องมือวิทยาศาสตร์'].value_counts().reset_index()
        pie_data.columns = ['Type', 'Count']
        
        fig_pie = px.doughnut(pie_data, values='Count', names='Type', hole=0.4,
                              color_discrete_sequence=px.colors.qualitative.Set3)
        fig_pie.update_layout(showlegend=True, legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
        fig_pie.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_pie, use_container_width=True)

with c2:
    st.subheader("🏢 สถิติการใช้งานแยกตามคณะ")
    if 'คณะ/หน่วยงาน' in df.columns:
        bar_data = df['คณะ/หน่วยงาน'].value_counts().reset_index().head(10) # เอาแค่ Top 10
        bar_data.columns = ['Department', 'Count']
        
        fig_bar = px.bar(bar_data, x='Department', y='Count', 
                         color='Count', color_continuous_scale='Viridis',
                         text='Count')
        fig_bar.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig_bar, use_container_width=True)

# --- Row 3: Timeline (Gantt Chart) - ฟีเจอร์เด่น ---
st.subheader("🗓️ ปฏิทินช่วงเวลาการใช้เครื่องมือ (Timeline)")
st.caption("แถบสีแสดงช่วงเวลาที่ถูกจองใช้งาน แยกสีตามหน่วยงาน")

if 'เริ่มขอใช้บริการ' in df.columns and 'สิ้นสุดการขอใช้บริการ' in df.columns:
    timeline_df = df.dropna(subset=['เริ่มขอใช้บริการ', 'สิ้นสุดการขอใช้บริการ']).copy()
    
    if not timeline_df.empty:
        # Sort by Start date
        timeline_df = timeline_df.sort_values(by='เริ่มขอใช้บริการ')
        
        fig_timeline = px.timeline(
            timeline_df, 
            x_start="เริ่มขอใช้บริการ", 
            x_end="สิ้นสุดการขอใช้บริการ", 
            y="Fullname",
            color="คณะ/หน่วยงาน",
            hover_data=["เรื่อง", "มีความประสงค์ขอใช้บริการสถานที่ อุปกรณ์เเละเครื่องมือวิทยาศาสตร์  สำหรับงาน"],
            height=400 + (len(timeline_df) * 10) # ปรับความสูงตามจำนวนคน
        )
        fig_timeline.update_yaxes(autorange="reversed", title="ผู้จอง")
        fig_timeline.update_xaxes(title="ช่วงเวลา")
        st.plotly_chart(fig_timeline, use_container_width=True)
    else:
        st.info("ยังไม่มีข้อมูลวันที่ที่สมบูรณ์สำหรับการสร้าง Timeline")

# --- Row 4: Data Table ---
st.markdown("---")
st.subheader("📋 ฐานข้อมูลการขอใช้บริการ (ค้นหาได้)")

cols_to_show = ['เริ่มขอใช้บริการ', 'สิ้นสุดการขอใช้บริการ', 'Fullname', 'คณะ/หน่วยงาน', 'เรื่อง', 'เบอร์โทรศัพท์เพื่อติดต่อ', 'ประเภทผู้ขอใช้บริการเครื่องมือวิทยาศาสตร์']
valid_cols = [c for c in cols_to_show if c in df.columns]

# แสดงตาราง
st.dataframe(
    df[valid_cols].sort_values(by='เริ่มขอใช้บริการ', ascending=False),
    use_container_width=True,
    height=400,
    column_config={
        "เริ่มขอใช้บริการ": st.column_config.DateColumn("วันที่เริ่ม", format="DD/MM/YYYY"),
        "สิ้นสุดการขอใช้บริการ": st.column_config.DateColumn("วันที่สิ้นสุด", format="DD/MM/YYYY"),
    }
)
  