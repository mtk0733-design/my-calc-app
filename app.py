import streamlit as st
import math

# ページ設定
st.set_page_config(page_title="舗装・ガラ計算", layout="wide")

# スタイル調整（スマホで見やすく）
st.markdown("""
    <style>
    .stButton>button {
        width: 100%;
        height: 3em;
        font-weight: bold;
    }
    </style>
    """, unsafe_allow_html=True)

st.title("📱 舗装構造 & ガラ計算")

# --- データ定義 ---
materials_data = {
    "排水性":        {"density": 2.1},
    "開粒1号":       {"density": 2.1},
    "開粒2号":       {"density": 2.1},
    "密粒改質Ⅱ":     {"density": 2.4},
    "粗粒改質Ⅱ":     {"density": 2.4},
    "細粒":          {"density": 2.4},
    "密粒":          {"density": 2.4},
    "粗粒":          {"density": 2.4},
    "再生密粒":      {"density": 2.4},
    "再生粗粒":      {"density": 2.4},
    "再生アス処理":  {"density": 2.4},
    "山砂":          {"density": 1.6},
    "川砂":          {"density": 1.6},
    "M":            {"density": 1.6},
    "RM":           {"density": 1.6},
    "RC":           {"density": 1.6},
    "ILB":          {"density": 2.4},
    "コンクリート":   {"density": 2.4}
}
mat_names = list(materials_data.keys())
thick_values = [i for i in range(1, 31)]

# --- サイドバー：簡易電卓 ---
with st.sidebar:
    st.header("🔢 簡易電卓")
    calc_expr = st.text_input("計算式を入力 (例: 12.5+5.5)", key="calc_input")
    if calc_expr:
        try:
            # 安全な文字のみ許可
            safe_expr = calc_expr.replace('×', '*').replace('÷', '/')
            result = eval(safe_expr, {"__builtins__": None}, vars(math))
            if isinstance(result, float):
                result = round(result, 3)
            st.metric("計算結果", result)
            st.info(f"面積に入力するには値をコピーしてください: {result}")
        except:
            st.error("エラー")

# --- メインエリア ---
st.subheader("1. 面積入力")
area = st.number_input("施工面積 (m²)", min_value=0.0, step=0.1, format="%.2f")

st.subheader("2. 舗装構成 (最大5層)")

# データの保持用リスト
layers = []

# 5層分の入力フォーム作成
for i in range(5):
    cols = st.columns([3, 2, 1]) # 横並びの比率
    with cols[0]:
        # 何も選ばれていない状態を作るためにindex=Noneなどを工夫できるが、今回は一番上を空文字扱いに
        mat = st.selectbox(f"{i+1}層目 材料", ["(選択なし)"] + mat_names, key=f"mat_{i}")
    with cols[1]:
        thick = st.selectbox(f"厚さ(cm)", [0] + thick_values, key=f"thick_{i}")
    
    if mat != "(選択なし)" and thick > 0:
        layers.append({"name": mat, "thick": thick, "density": materials_data[mat]["density"]})

st.markdown("---")

# 計算ボタン
if st.button("計算実行", type="primary"):
    if area <= 0:
        st.error("面積を入力してください")
    elif not layers:
        st.warning("材料と厚さを選択してください")
    else:
        # --- 計算処理 ---
        total_weight = 0.0
        
        st.success("計算完了！")
        
        # [1] 内訳表示
        st.markdown("### 📋 各層の内訳")
        for idx, layer in enumerate(layers):
            weight = area * (layer['thick'] / 100.0) * layer['density']
            weight = round(weight, 3)
            total_weight += weight
            st.write(f"**{idx+1}層: {layer['name']}** (t={layer['thick']}cm) → **{weight} t**")
        
        # [2] 合計とダンプ
        st.markdown("---")
        st.markdown(f"### 🚛 総重量: <span style='color:blue; font-size:1.5em'>{round(total_weight, 3)} t</span>", unsafe_allow_html=True)
        
        d_10t = round(total_weight / 10.0, 1)
        d_7t  = round(total_weight / 7.0, 1)
        d_4t  = round(total_weight / 4.0, 1)
        d_3t  = round(total_weight / 3.0, 1)
        
        col_d1, col_d2 = st.columns(2)
        with col_d1:
            st.info(f"**10t車**: 約 {d_10t} 台")
            st.info(f"**7t車**: 約 {d_7t} 台")
        with col_d2:
            st.info(f"**4t車**: 約 {d_4t} 台")
            st.info(f"**3t車**: 約 {d_3t} 台")