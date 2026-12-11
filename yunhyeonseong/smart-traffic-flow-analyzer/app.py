from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.traffic_analyzer import analyze_traffic_data, summarize_traffic

BASE_DIR = Path(__file__).resolve().parent
SAMPLE_FILE = BASE_DIR / "data" / "sample_traffic.csv"

st.set_page_config(
    page_title="Smart Traffic Flow Analyzer",
    page_icon="🚦",
    layout="wide",
)

st.title("🚦 Smart Traffic Flow Analyzer")
st.caption("스마트시티 도시 교통량·도로 혼잡도 분석 대시보드")
st.markdown(
    "교통량과 시간당 도로 용량을 비교해 혼잡도를 계산하고, "
    "시간대별 교통 흐름과 도로별 평균 속도를 시각화합니다."
)

with st.sidebar:
    st.header("데이터 설정")
    uploaded_file = st.file_uploader("교통량 CSV 업로드", type=["csv"])
    st.caption("CSV를 업로드하지 않으면 프로젝트에 포함된 예시 데이터를 사용합니다.")
    st.divider()
    st.markdown("**혼잡도 산정 기준 (V/C 비율)**")
    st.markdown("- 원활: 0.60 미만\n- 보통: 0.60 이상 ~ 0.80 미만\n- 혼잡: 0.80 이상 ~ 1.00 미만\n- 매우 혼잡: 1.00 이상")
    st.caption("수업 프로젝트의 시연을 위한 단순 분류 기준이며, 공식 교통 통제 기준은 아닙니다.")

try:
    if uploaded_file is not None:
        raw_data = pd.read_csv(uploaded_file)
        data_source = f"업로드 파일: {uploaded_file.name}"
    else:
        raw_data = pd.read_csv(SAMPLE_FILE)
        data_source = "내장 예시 데이터"
    analyzed = analyze_traffic_data(raw_data)
except (ValueError, pd.errors.ParserError, UnicodeDecodeError) as error:
    st.error(f"데이터를 읽지 못했습니다. {error}")
    st.info("필수 열: timestamp, road_name, vehicle_count, avg_speed_kmh, capacity_per_hour")
    st.stop()

st.caption(f"현재 데이터: {data_source} · 유효 관측치 {len(analyzed):,}건")

min_date = analyzed["timestamp"].min().date()
max_date = analyzed["timestamp"].max().date()

with st.expander("분석 조건", expanded=True):
    filter_col1, filter_col2 = st.columns([1, 1])
    with filter_col1:
        selected_dates = st.date_input(
            "조회 기간",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
        )
    with filter_col2:
        roads = sorted(analyzed["road_name"].unique().tolist())
        selected_roads = st.multiselect("도로 구간", roads, default=roads)

if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:
    start_date, end_date = selected_dates
else:
    start_date = end_date = selected_dates

filtered = analyzed[
    analyzed["timestamp"].dt.date.between(start_date, end_date)
    & analyzed["road_name"].isin(selected_roads)
].copy()

if filtered.empty:
    st.warning("선택한 조건에 해당하는 데이터가 없습니다. 조회 기간이나 도로 구간을 변경해 주세요.")
    st.stop()

summary = summarize_traffic(filtered)
metric1, metric2, metric3, metric4 = st.columns(4)
metric1.metric("총 교통량", f"{summary['total_vehicles']:,} 대")
metric2.metric("평균 주행속도", f"{summary['average_speed']:.1f} km/h")
metric3.metric("평균 V/C 비율", f"{summary['average_vc_ratio']:.2f}")
metric4.metric("혼잡 관측 건수", f"{summary['congested_observations']:,} 건")
st.info(f"평균 V/C 비율이 가장 높은 도로 구간: **{summary['most_congested_road']}**")

st.subheader("시간대별 교통 흐름")
hourly = filtered.groupby("hour", as_index=False)["vehicle_count"].mean()
fig_hourly = px.line(
    hourly,
    x="hour",
    y="vehicle_count",
    markers=True,
    labels={"hour": "시간", "vehicle_count": "시간당 평균 차량 수 (대)"},
)
fig_hourly.update_layout(xaxis=dict(dtick=1), margin=dict(l=10, r=10, t=25, b=10))
st.plotly_chart(fig_hourly, use_container_width=True)

chart_col1, chart_col2 = st.columns(2)
with chart_col1:
    st.subheader("도로별 평균 주행속도")
    road_speed = (
        filtered.groupby("road_name", as_index=False)["avg_speed_kmh"]
        .mean()
        .sort_values("avg_speed_kmh")
    )
    fig_speed = px.bar(
        road_speed,
        x="avg_speed_kmh",
        y="road_name",
        orientation="h",
        labels={"avg_speed_kmh": "평균 속도 (km/h)", "road_name": "도로 구간"},
    )
    fig_speed.update_layout(margin=dict(l=10, r=10, t=25, b=10))
    st.plotly_chart(fig_speed, use_container_width=True)

with chart_col2:
    st.subheader("혼잡도 관측 분포")
    level_order = ["원활", "보통", "혼잡", "매우 혼잡"]
    level_counts = (
        filtered["congestion_level"].value_counts()
        .reindex(level_order, fill_value=0)
        .rename_axis("congestion_level")
        .reset_index(name="observations")
    )
    fig_level = px.pie(
        level_counts,
        names="congestion_level",
        values="observations",
        hole=0.45,
        labels={"congestion_level": "혼잡도", "observations": "관측 건수"},
    )
    fig_level.update_layout(margin=dict(l=10, r=10, t=25, b=10), legend_title_text="혼잡도")
    st.plotly_chart(fig_level, use_container_width=True)

st.subheader("교통 데이터 상세")
display_columns = [
    "timestamp", "road_name", "vehicle_count", "avg_speed_kmh",
    "capacity_per_hour", "vc_ratio", "congestion_level",
]
st.dataframe(
    filtered[display_columns].rename(
        columns={
            "timestamp": "일시",
            "road_name": "도로 구간",
            "vehicle_count": "교통량(대)",
            "avg_speed_kmh": "평균 속도(km/h)",
            "capacity_per_hour": "시간당 용량(대)",
            "vc_ratio": "V/C 비율",
            "congestion_level": "혼잡도",
        }
    ),
    use_container_width=True,
    hide_index=True,
)

csv_bytes = filtered[display_columns].to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
st.download_button(
    "분석 결과 CSV 다운로드",
    data=csv_bytes,
    file_name="traffic_analysis_result.csv",
    mime="text/csv",
)

with st.expander("데이터 및 분석 참고"):
    st.markdown(
        "- 기본 예시 데이터는 프로그램 시연을 위해 생성한 **가상 데이터**입니다. 실제 도시 교통 측정값이 아닙니다.\n"
        "- V/C(Volume-to-Capacity)는 교통량을 시간당 도로 용량으로 나눈 값입니다.\n"
        "- 혼잡도 구간은 프로젝트의 분석 편의를 위한 예시 기준입니다. 실제 정책·교통 운영에 사용하려면 해당 지역의 도로 용량과 전문 기준으로 보정해야 합니다."
    )

st.caption("Smart Traffic Flow Analyzer · Open Source SW Term Project")
