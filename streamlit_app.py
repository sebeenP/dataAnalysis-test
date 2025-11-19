#######################
# Import libraries
import streamlit as st
import pandas as pd
import altair as alt
import plotly.express as px

#######################
# Page configuration
st.set_page_config(
    page_title="US Population Dashboard",
    page_icon="🏂",
    layout="wide",
    initial_sidebar_state="expanded")

alt.themes.enable("default")

#######################
# CSS styling
st.markdown("""
<style>

[data-testid="block-container"] {
    padding-left: 2rem;
    padding-right: 2rem;
    padding-top: 1rem;
    padding-bottom: 0rem;
    margin-bottom: -7rem;
}

[data-testid="stVerticalBlock"] {
    padding-left: 0rem;
    padding-right: 0rem;
}

[data-testid="stMetric"] {
    background-color: #393939;
    text-align: center;
    padding: 15px 0;
}

[data-testid="stMetricLabel"] {
  display: flex;
  justify-content: center;
  align-items: center;
}

[data-testid="stMetricDeltaIcon-Up"] {
    position: relative;
    left: 38%;
    -webkit-transform: translateX(-50%);
    -ms-transform: translateX(-50%);
    transform: translateX(-50%);
}

[data-testid="stMetricDeltaIcon-Down"] {
    position: relative;
    left: 38%;
    -webkit-transform: translateX(-50%);
    -ms-transform: translateX(-50%);
    transform: translateX(-50%);
}

</style>
""", unsafe_allow_html=True)


#######################
# Load data
df_reshaped1 = pd.read_csv("height_20241231_clean.csv", encoding="cp949")
df_reshaped2 = pd.read_csv("weight_20241231_clean.csv", encoding="cp949")

column_map = {
    "ï»¿êµ¬ë¶": "구분",
    "ê²ì¬ì¸ì": "검사인원",
    "ìì¸": "서울",
    "ë¶ì°ì¸ì°": "부산울산",
    "ëêµ¬ê²½ë¶": "대구경북",
    "ê²½ì¸": "경인",
    "ê´ì£¼ì ë¨": "광주전남",
    "ëì ì¶©ë¨": "대전충남",
    "ê°ì": "강원",
    "ì¶©ë¶": "충북",
    "ì ë¶": "전북",
    "ê²½ë¨": "경남",
    "ì ì£¼": "제주",
    "ì¸ì²": "인천",
    "ê²½ê¸°ë¶ë¶": "경기북부",
    "ê°ììë": "강원영동",
}

df_reshaped1 = df_reshaped1.rename(columns=column_map)
df_reshaped2 = df_reshaped2.rename(columns=column_map)

# 최종 컬럼 정리
df_reshaped1.columns = df_reshaped1.columns.str.strip()
df_reshaped2.columns = df_reshaped2.columns.str.strip()

#######################
# Sidebar
#######################
# Sidebar
with st.sidebar:
    # 앱 제목
    st.title("병무청 신장·체중 분석 대시보드")

    st.markdown(
        """
        병역판정검사 대상자의 **신장·체중 분포**를  
        청별 지표와 간단한 **머신러닝 분석**으로 탐색합니다.
        """
    )

    st.markdown("---")

    # 1) 지역(청) 컬럼 찾기: 0=구분, 1=검사인원, 2이후 = 지역컬럼으로 가정
    region_cols1 = list(df_reshaped1.columns[2:])
    region_cols2 = list(df_reshaped2.columns[2:])
    common_regions = sorted(set(region_cols1).intersection(region_cols2))

    if common_regions:
        selected_regions = st.multiselect(
            "분석할 지역(청) 선택",
            options=common_regions,
            default=common_regions,  # 기본 전체 선택
        )
    else:
        selected_regions = []
        st.caption("⚠ 공통으로 사용할 수 있는 지역(청) 컬럼을 찾지 못했습니다.")

    st.markdown("---")

    # 3) 분석 대상 데이터 선택 (신장 / 체중 / 둘 다)
    data_mode = st.radio(
        "분석 데이터 선택",
        [
            "신장 데이터 중심 분석 (height_20241231)",
            "체중 데이터 중심 분석 (weight_20241231)",
            "신장+체중 결합 분석 (BMI, 군집 등)",
        ],
    )

    # 4) 주요 분석 기준(지표) 선택
    metric = st.radio(
        "주요 분석 지표",
        [
            "신장 기준 분석",
            "체중 기준 분석",
            "BMI(신장+체중 계산값) 기준 분석",
        ],
    )

    st.markdown("---")

    # 5) 머신러닝 분석 방법 선택
    ml_method = st.selectbox(
        "머신러닝 분석 방법",
        [
            "군집 분석 (K-Means: 체형 유형 군집화)",
            "회귀 분석 (신장 → 체중 예측)",
            "분류 분석 (BMI 등급 예측)",
        ],
    )

    # 6) 정규화 옵션
    normalize = st.checkbox("모델 입력값 정규화하기 (StandardScaler 등 사용)")

    st.markdown("---")

    # 7) 시각화 테마 선택 (Altair/Plotly 스타일 지정에 활용)
    viz_theme = st.selectbox(
        "시각화 테마",
        ["기본", "블루톤", "레드톤", "모노톤"],
    )

    st.markdown("---")

    # 8) 원본 데이터 다운로드 버튼 (신장 / 체중 각각)
    csv_height = df_reshaped1.to_csv(index=False).encode("utf-8-sig")
    csv_weight = df_reshaped2.to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        label="📥 신장 데이터 다운로드 (height_20241231)",
        data=csv_height,
        file_name="height_20241231.csv",
        mime="text/csv",
    )

    st.download_button(
        label="📥 체중 데이터 다운로드 (weight_20241231)",
        data=csv_weight,
        file_name="weight_20241231.csv",
        mime="text/csv",
    )

#######################
# Plots



#######################
# Dashboard Main Panel
col = st.columns((1.5, 4.5, 2), gap='medium')

with col[0]:
    st.subheader("📊 요약 지표")

    # -----------------------------------------------
    # 1) 지역 컬럼: 2번째 이후 컬럼을 지역으로 사용
    # -----------------------------------------------
    all_region_cols = list(df_reshaped1.columns[2:])

    try:
        regions = selected_regions if selected_regions else all_region_cols
    except NameError:
        regions = all_region_cols

    # -----------------------------------------------
    # 2) 지역 데이터 숫자 변환 (문자/공백 대비)
    # -----------------------------------------------
    height_numeric = df_reshaped1[regions].apply(pd.to_numeric, errors="coerce").fillna(0)
    weight_numeric = df_reshaped2[regions].apply(pd.to_numeric, errors="coerce").fillna(0)

    # -----------------------------------------------
    # 3) 인원 총합 계산
    # -----------------------------------------------
    height_total = float(height_numeric.to_numpy().sum())
    weight_total = float(weight_numeric.to_numpy().sum())

    # -----------------------------------------------
    # 4) 가중 평균 계산 (첫 번째 컬럼 = 구간, 2이후 = 지역)
    # -----------------------------------------------
    def calc_weighted_avg(df_raw, numeric_df):
        # 0번째 컬럼을 "구간"으로 사용
        group_col = df_raw.columns[0]

        total_people = float(numeric_df.to_numpy().sum())
        if total_people == 0:
            return 0.0

        weighted_sum = 0.0

        for idx, row in df_raw.iterrows():
            range_str = str(row[group_col]).strip().replace("미만", "")

            # 구간 중간값 파싱
            try:
                if "-" in range_str:
                    lo, hi = range_str.split("-")
                    lo = float(lo)
                    hi = float(hi)
                    mid = (lo + hi) / 2
                else:
                    mid = float(range_str)
            except:
                continue

            people = float(numeric_df.loc[idx].sum())
            weighted_sum += mid * people

        return weighted_sum / total_people

    # 평균 신장/체중 계산
    avg_height = calc_weighted_avg(df_reshaped1, height_numeric)
    avg_weight = calc_weighted_avg(df_reshaped2, weight_numeric)

    # BMI 계산
    if avg_height > 0:
        bmi_value = avg_weight / ((avg_height / 100) ** 2)
    else:
        bmi_value = 0.0

    # -----------------------------------------------
    # 5) Metric Cards (UI)
    # -----------------------------------------------
    st.metric("총 신장 측정 인원", f"{height_total:,.0f} 명")
    st.metric("총 체중 측정 인원", f"{weight_total:,.0f} 명")
    st.metric("평균 신장", f"{avg_height:.2f} cm")
    st.metric("평균 체중", f"{avg_weight:.2f} kg")
    st.metric("평균 BMI", f"{bmi_value:.2f}")

# with col[1]:



# with col[2]: