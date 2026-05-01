import streamlit as st
import pandas as pd

# ตั้งค่าหน้าแอปสไตล์ Created by Bo
st.set_page_config(page_title="Maxnito501 - Core Portfolio Industry", layout="wide")

st.title("📊 Core Portfolio Dashboard by Industry")
st.subheader("เป้าหมายเกษียณปี 2035 | Created by Bo")

# --- 1. ข้อมูลพอร์ตหลักแยกตามกลุ่มอุตสาหกรรม ---
# อ้างอิงหุ้นหลักตามแผน: PTT, CPALL, BDMS, GULF, TISCO, SCB, KTB, KTC, AP, WHA
core_data = {
    'Sector': [
        'Banking', 'Banking', 'Banking', 'Energy', 'Retail', 
        'Finance', 'Property', 'Industrial', 'Healthcare', 'Utilities'
    ],
    'Stock': [
        'TISCO', 'SCB', 'KTB', 'PTT', 'CPALL', 
        'KTC', 'AP', 'WHA', 'BDMS', 'GULF'
    ],
    'Shares': [100, 50, 100, 100, 200, 200, 500, 1000, 0, 0], # หุ้นที่ถือจริง
    'Avg_Cost': [112.50, 136.25, 17.00, 33.00, 45.38, 29.00, 8.20, 4.11, 0.00, 0.00],
    'Current_Price': [110.00, 131.00, 16.50, 35.50, 43.75, 29.25, 8.55, 4.48, 28.00, 45.00],
    'Target_Pct': [35.0, 35.0, 35.0, 15.0, 12.0, 10.0, 10.0, 8.0, 10.0, 5.0], # เป้าหมายรายกลุ่มและรายตัว
    'Est_Div': [5.75, 9.28, 0.00, 1.40, 1.00, 1.77, 0.70, 0.117, 0.35, 0.90] # ปันผลที่พี่โบ้แจ้ง
}

df = pd.DataFrame(core_data)

# --- 2. การคำนวณ Logic พอร์ต ---
df['Market_Value'] = df['Current_Price'] * df['Shares']
total_market_value = df['Market_Value'].sum()
df['Actual_Pct'] = (df['Market_Value'] / total_market_value * 100).round(2)
df['Net_Div'] = (df['Shares'] * df['Est_Div'] * 0.90).round(2) # หักภาษี 10%
df['PL_Amount'] = (df['Current_Price'] - df['Avg_Cost']) * df['Shares']

# --- 3. ส่วนแสดงผล Dashboard สรุปภาพรวม ---
st.write("---")
m1, m2, m3 = st.columns(3)
m1.metric("มูลค่าพอร์ตหลักรวม", f"฿{total_market_value:,.2f}")
m2.metric("ปันผลสุทธิ (หลังหักภาษี)", f"฿{df['Net_Div'].sum():,.2f}")
m3.metric("กระสุนเติมพอร์ต", "฿20,000.00", "งวดรถ/เงินคืนประกัน")

# --- 4. สรุปตามกลุ่มอุตสาหกรรม (Sector Summary) ---
st.subheader("📂 สรุปตามกลุ่มอุตสาหกรรม")
sector_summary = df.groupby('Sector').agg({
    'Market_Value': 'sum',
    'Net_Div': 'sum'
}).reset_index()
sector_summary['% ของพอร์ต'] = (sector_summary['Market_Value'] / total_market_value * 100).round(2)

st.table(sector_summary.sort_values(by='% ของพอร์ต', ascending=False))

# --- 5. รายละเอียดรายตัวและการเปรียบเทียบเป้าหมาย ---
st.subheader("🔎 รายละเอียดหุ้นรายตัวเทียบกับเป้าหมาย")

# คำนวณส่วนต่างจากเป้าหมาย (Gap)
# สำหรับ Banking เรามองภาพรวมกลุ่มที่ 35%
def check_status(row):
    if row['Shares'] == 0: return "🆕 รอเปิดไม้แรก"
    if row['Actual_Pct'] < row['Target_Pct'] - 2: return "⚠️ ควรสะสมเพิ่ม"
    return "✅ สัดส่วนเหมาะสม"

df['Status'] = df.apply(check_status, axis=1)

# จัดรูปแบบตารางแสดงผล
display_df = df[['Sector', 'Stock', 'Market_Value', 'Actual_Pct', 'Target_Pct', 'Status', 'Net_Div']]
st.dataframe(display_df.style.highlight_between(left=-100, right=-2, subset=['Actual_Pct'], color='#ffcccc'), use_container_width=True)

# --- 6. ฟังก์ชันแจ้งเตือน "ซื้อต่ำกว่าค่าเฉลี่ย" ---
st.write("---")
st.subheader("🔔 ระบบแจ้งเตือน Created by Bo")
for _, row in df.iterrows():
    if row['Shares'] > 0 and row['Current_Price'] < row['Avg_Cost']:
        st.error(f"📉 **{row['Stock']}** ราคาต่ำกว่าค่าเฉลี่ย! ต้นทุนพี่โบ้ {row['Avg_Cost']} ราคาตอนนี้ {row['Current_Price']} (ปันผลรออยู่ ฿{row['Net_Div']})")
    if row['Sector'] in ['Energy', 'Utilities'] and row['Actual_Pct'] < 5:
        st.info(f"💡 กลุ่ม **{row['Sector']}** ยังเบาไปครับ พี่โบ้ควรพิจารณาเติม **{row['Stock']}** เพื่อความสมดุลของพอร์ต")