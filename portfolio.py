import streamlit as st
import pandas as pd
import plotly.express as px

# ตั้งค่าหน้าแอปสไตล์วิศวกร Created by Bo
st.set_page_config(page_title="Maxnito501 - Custom Portfolio", layout="wide")

st.title("🚀 Custom Core Portfolio Architect")
st.subheader("จัดการกลุ่มและหุ้นได้อย่างอิสระ | Created by Bo")

# --- 1. ส่วนตั้งค่า Weight (สัดส่วนเป้าหมาย) ---
# พี่โบ้สามารถปรับ % เป้าหมายได้เอง รวมถึงกลุ่ม "อื่นๆ"
with st.expander("⚙️ ตั้งค่าเป้าหมายกลุ่มอุตสาหกรรม (Target Weighting)", expanded=True):
    st.write("ปรับสัดส่วน (%) ให้รวมกันได้ 100% (ระบบจะใช้ค่านี้คำนวณส่วนต่าง)")
    
    # สร้างคอลัมน์สำหรับกรอกข้อมูล
    cols = st.columns(4)
    w_banking = cols[0].number_input("Banking", 0, 100, 30)
    w_energy = cols[1].number_input("Energy", 0, 100, 15)
    w_retail = cols[2].number_input("Retail", 0, 100, 12)
    w_health = cols[3].number_input("Healthcare", 0, 100, 10)
    
    cols2 = st.columns(4)
    w_prop = cols2[0].number_input("Property/Indus", 0, 100, 18)
    w_finance = cols2[1].number_input("Finance", 0, 100, 10)
    w_util = cols2[2].number_input("Utilities", 0, 100, 5)
    w_others = cols2[3].number_input("Others (กลุ่มอื่นๆ)", 0, 100, 0) # เพิ่มกลุ่มอื่นๆ
    
    target_map = {
        'Banking': w_banking, 'Energy': w_energy, 'Retail': w_retail,
        'Healthcare': w_health, 'Property': w_prop, 'Finance': w_finance, 
        'Utilities': w_util, 'Others': w_others
    }

# --- 2. ระบบกรอกข้อมูลหุ้นแบบไดนามิก ---
st.divider()
st.subheader("📝 รายการหุ้นและต้นทุน")
st.info("💡 พี่โบ้สามารถพิมพ์ชื่อกลุ่มใหม่ลงในช่อง Sector ได้เลย ระบบจะจัดกลุ่มให้อัตโนมัติ")

# ข้อมูลตั้งต้นอ้างอิงจากพอร์ตพี่โบ้
initial_data = [
    {'Sector': 'Banking', 'Stock': 'TISCO', 'Shares': 100, 'Avg_Cost': 112.50, 'Price': 110.00, 'Div': 5.75},
    {'Sector': 'Banking', 'Stock': 'SCB', 'Shares': 25, 'Avg_Cost': 136.25, 'Price': 131.00, 'Div': 9.28},
    {'Sector': 'Energy', 'Stock': 'PTT', 'Shares': 100, 'Avg_Cost': 33.00, 'Price': 35.50, 'Div': 1.40},
    {'Sector': 'Retail', 'Stock': 'CPALL', 'Shares': 200, 'Avg_Cost': 45.38, 'Price': 43.75, 'Div': 1.00},
    {'Sector': 'Property', 'Stock': 'AP', 'Shares': 500, 'Avg_Cost': 8.20, 'Price': 8.55, 'Div': 0.70},
    {'Sector': 'Industrial', 'Stock': 'WHA', 'Shares': 1000, 'Avg_Cost': 4.11, 'Price': 4.48, 'Div': 0.117},
    {'Sector': 'Others', 'Stock': 'AOT', 'Shares': 200, 'Avg_Cost': 54.50, 'Price': 51.25, 'Div': 0.00}
]

# ใช้ Data Editor เพื่อให้พี่โบ้ เพิ่ม/ลบ/แก้ไข ได้เหมือน Excel
edited_df = st.data_editor(pd.DataFrame(initial_data), num_rows="dynamic", use_container_width=True)

# --- 3. การคำนวณ Logic พอร์ต ---
edited_df['Market_Value'] = edited_df['Shares'] * edited_df['Price']
total_value = edited_df['Market_Value'].sum()

# คำนวณ % จริงเทียบกับมูลค่ารวม
if total_value > 0:
    edited_df['Actual_Pct'] = (edited_df['Market_Value'] / total_value * 100).round(2)
else:
    edited_df['Actual_Pct'] = 0

# คำนวณปันผลหลังหักภาษี 10%
edited_df['Net_Div'] = (edited_df['Shares'] * edited_df['Div'] * 0.90).round(2)

# --- 4. สรุปภาพรวม Dashboard ---
st.divider()
st.subheader("📊 Portfolio Visualizer")

c1, c2 = st.columns([2, 1])

with c1:
    # กราฟวงกลมแสดงสัดส่วนรายกลุ่ม
    fig = px.pie(edited_df, values='Market_Value', names='Sector', hole=0.5,
                 title="สัดส่วนพอร์ตแยกตามกลุ่มอุตสาหกรรม",
                 color_discrete_sequence=px.colors.qualitative.Safe)
    st.plotly_chart(fig, use_container_width=True)

with c2:
    st.metric("มูลค่าพรรตรวม", f"฿{total_value:,.2f}")
    st.metric("ปันผลสุทธิที่จะได้รับ", f"฿{edited_df['Net_Div'].sum():,.2f}")
    
    # แสดงสถานะกลุ่มที่ยังขาด (Gap Analysis)
    st.write("**⚠️ ส่วนต่างจากเป้าหมาย (Sector Gap)**")
    sector_actual = edited_df.groupby('Sector')['Actual_Pct'].sum().reset_index()
    for _, row in sector_actual.iterrows():
        target = target_map.get(row['Sector'], 0)
        gap = row['Actual_Pct'] - target
        color = "red" if gap < -2 else "green"
        st.write(f"{row['Sector']}: :{color}[{gap:+.1f}%]")

# --- 5. ตารางวิเคราะห์กำไร/ขาดทุนรายตัว ---
st.divider()
st.subheader("🔎 รายละเอียดและจังหวะสะสม (Created by Bo)")

def highlight_buy(row):
    # ฟังก์ชันแจ้งเตือนซื้อต่ำกว่าค่าเฉลี่ย
    if row['Shares'] > 0 and row['Price'] < row['Avg_Cost']:
        return ['background-color: #ffcccc'] * len(row)
    return [''] * len(row)

st.dataframe(edited_df.style.apply(highlight_buy, axis=1), use_container_width=True)
