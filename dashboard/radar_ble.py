import streamlit as st
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from datetime import datetime

# =====================================================================
# CONFIGURAÇÃO DA PÁGINA
# =====================================================================
st.set_page_config(
    page_title="Radar BLE — GatoRastreador_SOS",
    page_icon="📡",
    layout="wide"
)

st.title("Visualizador de Proximidade BLE — GatoRastreador_SOS")
st.caption("Estimativa radial de proximidade com base no RSSI (dBm) lido no nRF Connect. Indica aproximação/afastamento, não direção geográfica.")

# =====================================================================
# BARRA LATERAL (CALIBRAÇÃO DO MODELO LOG-DISTANCE)
# =====================================================================
st.sidebar.header("⚙️ Calibração do Modelo")
tx_power = st.sidebar.slider(
    "TxPower de referência a 1m (dBm)",
    min_value=-80,
    max_value=-40,
    value=-59,
    step=1,
    help="Intensidade média medida a 1 metro de distância do ESP32."
)
fator_n = st.sidebar.slider(
    "Expoente de atenuação ambiental (n)",
    min_value=1.5,
    max_value=4.5,
    value=2.5,
    step=0.1,
    help="2.0 para espaço aberto; 2.5 a 3.5 para ambientes internos com paredes."
)

# =====================================================================
# ESTADO DA SESSÃO (HISTÓRICO DE LEITURAS)
# =====================================================================
if "historico" not in st.session_state:
    st.session_state.historico = []

def estimar_distancia(rssi: float, tx: float, n: float) -> float:
    rssi = max(-100, min(-30, rssi))
    return round(10 ** ((tx - rssi) / (10 * n)), 1)

def classificar_proximidade(dist: float):
    if dist <= 1.5:
        return "MUITO PERTO", "MUITO PERTO (Alcance imediato)", "#00C853"
    elif dist <= 4.0:
        return "PERTO", "PERTO (Alcance curto)", "#00E676"
    elif dist <= 10.0:
        return "MÉDIO", "MÉDIO (Alcance intermediário)", "#FFAB00"
    else:
        return "LONGE", "LONGE (Sinal atenuado / barreiras)", "#FF5252"

# =====================================================================
# CONTROLES DE ENTRADA
# =====================================================================
col_in1, col_in2 = st.columns([2, 1])

with col_in1:
    rssi_atual = st.slider(
        "RSSI atual lido no nRF Connect (dBm)",
        min_value=-100,
        max_value=-30,
        value=-58,
        step=1
    )

with col_in2:
    angulo_visual = st.number_input(
        "Posição Visual no gráfico (°)",
        min_value=0,
        max_value=359,
        value=45,
        step=15,
        help="Ângulo ilustrativo (RSSI indica distância radial, não direção absoluta)."
    )

col_btn1, col_btn2, col_btn3 = st.columns([2, 1, 1])
with col_btn1:
    if st.button("Registrar leitura atual no histórico", use_container_width=True):
        dist_calc = estimar_distancia(rssi_atual, tx_power, fator_n)
        status_curto, _, _ = classificar_proximidade(dist_calc)
        st.session_state.historico.insert(0, {
            "Horário": datetime.now().strftime("%H:%M:%S"),
            "RSSI (dBm)": rssi_atual,
            "Distância Est. (m)": dist_calc,
            "Faixa": status_curto
        })

with col_btn2:
    if st.button("Limpar histórico", use_container_width=True):
        st.session_state.historico = []

with col_btn3:
    if st.session_state.historico:
        df_export = pd.DataFrame(st.session_state.historico)
        csv = df_export.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Exportar CSV",
            data=csv,
            file_name="historico_rssi.csv",
            mime="text/csv",
            use_container_width=True
        )

# =====================================================================
# INDICADORES PRINCIPAIS
# =====================================================================
distancia = estimar_distancia(rssi_atual, tx_power, fator_n)
status_label, faixa_desc, cor_status = classificar_proximidade(distancia)

m1, m2, m3 = st.columns(3)
m1.metric("RSSI atual", f"{rssi_atual} dBm")
m2.metric("Distância estimada", f"~{distancia} m")
m3.markdown(
    f"<div style='font-size:14px; color:#FAFAFA;'>Status</div>"
    f"<div style='font-size:32px; font-weight:700; color:{cor_status};'>{status_label}</div>",
    unsafe_allow_html=True
)

st.info(f"Faixa de proximidade: **{faixa_desc}**")

# =====================================================================
# VISUALIZAÇÃO: GRÁFICO POLAR E HISTÓRICO
# =====================================================================
col_radar, col_hist = st.columns([1.4, 1])

with col_radar:
    fig, ax = plt.subplots(figsize=(6, 6), subplot_kw={"projection": "polar"})
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)

    raio_max = max(10.0, distancia + 2.0)
    ax.set_ylim(0, raio_max)
    ax.set_xticks(np.deg2rad([0, 45, 90, 135, 180, 225, 270, 315]))
    ax.set_xticklabels(["N", "NE", "L", "SE", "S", "SO", "O", "NO"], fontweight="bold")
    ax.set_yticklabels([])

    # Anéis de referência alinhados com a classificação (1,5 / 4,0 / 10,0 m)
    theta_circ = np.linspace(0, 2 * np.pi, 200)
    ax.plot(theta_circ, np.full_like(theta_circ, 1.5), linestyle="--", color="#2979FF", linewidth=1.2, label="1,5 m")
    ax.plot(theta_circ, np.full_like(theta_circ, 4.0), color="#FF9100", linewidth=1.2, label="4,0 m")
    ax.plot(theta_circ, np.full_like(theta_circ, 10.0), color="#00C853", linewidth=1.2, label="10,0 m")

    # Ponto central (Tutor) e ponto estimado (GatoRastreador_SOS)
    ax.plot(0, 0, marker="^", markersize=12, color="#FF6D00", label="Tutor")
    theta_alvo = np.deg2rad(angulo_visual)
    ax.plot(theta_alvo, distancia, marker="o", markersize=11, color="#1565C0")
    ax.annotate(
        f"GatoRastreador_SOS\n({rssi_atual} dBm)",
        xy=(theta_alvo, distancia),
        xytext=(theta_alvo, min(distancia + 1.3, raio_max - 0.5)),
        ha="center",
        fontweight="bold",
        fontsize=9
    )

    ax.set_title("Visualizador de Proximidade por Intensidade de Sinal (RSSI)", pad=18, fontweight="bold")
    ax.legend(loc="lower right", fontsize=8)
    st.pyplot(fig)

with col_hist:
    st.subheader("Histórico de Leituras")
    if st.session_state.historico:
        df_hist = pd.DataFrame(st.session_state.historico)
        st.dataframe(df_hist, use_container_width=True, hide_index=True)
    else:
        st.write("Nenhuma leitura registrada na sessão ainda. Clique em **Registrar leitura atual no histórico** para acompanhar a aproximação ou afastamento.")
