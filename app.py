import math

import streamlit as st


st.set_page_config(page_title="Wafer Yield Estimator", layout="centered")

st.title("半導體晶圓良率估算系統")
st.caption("基於 Poisson / Murphy Defect Model 的教學型良率估算器")

st.sidebar.header("製程輸入參數")
wafer_diameter = st.sidebar.selectbox("晶圓尺寸 (mm)", [200, 300, 450], index=1)
edge_clearance = st.sidebar.number_input(
    "邊緣排除區域 (mm)", min_value=0.0, max_value=20.0, value=3.0, step=0.1
)
die_area = st.sidebar.number_input(
    "單一晶片面積 (cm²)", min_value=0.01, max_value=100.0, value=1.0, step=0.01
)
defect_density = st.sidebar.number_input(
    "缺陷密度 D₀ (defects/cm²)", min_value=0.0, max_value=10.0, value=0.10, step=0.001
)
model = st.sidebar.selectbox("良率模型", ["Poisson", "Murphy Approximation"])

effective_diameter_cm = (wafer_diameter - 2 * edge_clearance) / 10

if effective_diameter_cm <= 0:
    st.error("邊緣排除區域過大，有效晶圓直徑小於或等於 0。")
else:
    ad = die_area * defect_density

    if model == "Poisson":
        yield_rate = math.exp(-ad)
    else:
        yield_rate = 1.0 if ad == 0 else ((1 - math.exp(-ad)) / ad) ** 2

    gross_dies = (math.pi * effective_diameter_cm**2) / (4 * die_area) - (
        math.pi * effective_diameter_cm / math.sqrt(2 * die_area)
    )
    gross_dies = max(0, gross_dies)
    good_dies = int(gross_dies * yield_rate)
    bad_dies = max(0, round(gross_dies - good_dies))

    st.subheader("分析結果")
    col1, col2, col3 = st.columns(3)
    col1.metric("預估良率", f"{yield_rate*100:.2f}%")
    col2.metric("Gross Dies", f"{int(gross_dies):,}")
    col3.metric("Good Dies", f"{good_dies:,}")

    col4, col5, col6 = st.columns(3)
    col4.metric("Bad Dies", f"{bad_dies:,}")
    col5.metric("有效晶圓直徑", f"{effective_diameter_cm:.2f} cm")
    col6.metric("A·D₀", f"{ad:.3f}")

    st.markdown("### 公式")
    st.latex(r"Y = e^{-A D_0}")
    st.latex(r"GrossDies \approx \frac{\pi D^2}{4A} - \frac{\pi D}{\sqrt{2A}}")
    st.latex(r"GoodDies = GrossDies \times Y")

    st.info(
        "此為教學型理論估算。實際製程良率仍需考慮晶片長寬比、scribe line、reticle field、defect clustering、"
        "測試 binning、封裝損耗與 fab 實際製程資料。"
    )
