import streamlit as st
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="미니 풍동 제어 시스템",
    page_icon="🌬️",
    layout="wide"
)

st.title("미니 풍동 제어 시스템")
st.write("PID 제어를 이용하여 풍속을 조절하고 공기역학 데이터를 분석합니다.")

st.divider()

# 1. 실험 조건 설정
st.subheader("1. 실험 조건 설정")

col1, col2 = st.columns(2)

with col1:
    target_speed = st.slider(
        "목표 풍속 (m/s)",
        min_value=1.0,
        max_value=30.0,
        value=10.0,
        step=0.5
    )

    air_density = st.number_input(
        "공기 밀도 (kg/m³)",
        min_value=0.5,
        max_value=2.0,
        value=1.225
    )

with col2:
    wing_area = st.number_input(
        "날개 면적 (m²)",
        min_value=0.01,
        max_value=1.0,
        value=0.1
    )

    angle = st.slider(
        "받음각 (도)",
        min_value=0,
        max_value=30,
        value=5
    )

st.divider()

# 2. PID 제어 설정
st.subheader("2. PID 제어 설정")

col1, col2, col3 = st.columns(3)

with col1:
    kp = st.slider("비례 게인 Kp", 0.0, 5.0, 1.5)

with col2:
    ki = st.slider("적분 게인 Ki", 0.0, 2.0, 0.3)

with col3:
    kd = st.slider("미분 게인 Kd", 0.0, 2.0, 0.1)

# 3. 풍속 제어 시뮬레이션
st.subheader("3. 풍속 제어 시뮬레이션")

time = np.arange(0, 20, 0.1)

current_speed = 0.0
integral = 0.0
previous_error = 0.0

speed_values = []
pwm_values = []

dt = 0.1

for t in time:
    error = target_speed - current_speed

    integral += error * dt
    derivative = (error - previous_error) / dt

    control = (
        kp * error
        + ki * integral
        + kd * derivative
    )

    pwm = np.clip(control * 5, 0, 100)

    # 팬의 속도가 PWM 값에 따라 변화하는 모델
    fan_target = pwm * 0.3

    current_speed += (fan_target - current_speed) * 0.15

    speed_values.append(current_speed)
    pwm_values.append(pwm)

    previous_error = error

simulation_df = pd.DataFrame({
    "시간": time,
    "풍속": speed_values,
    "PWM": pwm_values
})

fig = go.Figure()

fig.add_trace(go.Scatter(
    x=simulation_df["시간"],
    y=simulation_df["풍속"],
    mode="lines",
    name="실제 풍속"
))

fig.add_hline(
    y=target_speed,
    line_dash="dash",
    annotation_text="목표 풍속"
)

fig.update_layout(
    title="시간에 따른 풍속 변화",
    xaxis_title="시간 (초)",
    yaxis_title="풍속 (m/s)"
)

st.plotly_chart(fig, use_container_width=True)

# 4. 압력 차이를 이용한 풍속 계산
st.divider()
st.subheader("4. 압력 차이를 이용한 풍속 계산")

pressure_difference = (
    0.5 * air_density * current_speed ** 2
)

calculated_speed = np.sqrt(
    2 * pressure_difference / air_density
)

col1, col2 = st.columns(2)

col1.metric(
    "압력 차이",
    f"{pressure_difference:.2f} Pa"
)

col2.metric(
    "계산된 풍속",
    f"{calculated_speed:.2f} m/s"
)

st.latex(r"v=\sqrt{\frac{2\Delta P}{\rho}}")

# 5. 양력과 항력 계산
st.divider()
st.subheader("5. 양력과 항력 분석")

# 받음각에 따른 양력 계수의 간단한 모델
cl = 0.1 * angle

# 항력 계수의 간단한 모델
cd = 0.02 + 0.005 * angle

dynamic_pressure = (
    0.5 * air_density * current_speed ** 2
)

lift = dynamic_pressure * wing_area * cl
drag = dynamic_pressure * wing_area * cd

col1, col2 = st.columns(2)

col1.metric("양력", f"{lift:.3f} N")
col2.metric("항력", f"{drag:.3f} N")

# 6. 받음각 변화에 따른 양력과 항력
angles = np.arange(0, 31, 1)

cl_values = 0.1 * angles
cd_values = 0.02 + 0.005 * angles

lift_values = (
    dynamic_pressure * wing_area * cl_values
)

drag_values = (
    dynamic_pressure * wing_area * cd_values
)

result_df = pd.DataFrame({
    "받음각": angles,
    "양력": lift_values,
    "항력": drag_values
})

fig = go.Figure()

fig.add_trace(go.Scatter(
    x=result_df["받음각"],
    y=result_df["양력"],
    mode="lines",
    name="양력"
))

fig.add_trace(go.Scatter(
    x=result_df["받음각"],
    y=result_df["항력"],
    mode="lines",
    name="항력"
))

fig.update_layout(
    title="받음각에 따른 양력과 항력 변화",
    xaxis_title="받음각 (도)",
    yaxis_title="힘 (N)"
)

st.plotly_chart(fig, use_container_width=True)

st.subheader("6. 분석 데이터")

st.dataframe(
    result_df,
    use_container_width=True
)

st.download_button(
    label="분석 데이터 CSV 다운로드",
    data=result_df.to_csv(index=False).encode("utf-8-sig"),
    file_name="wind_tunnel_data.csv",
    mime="text/csv"
)
