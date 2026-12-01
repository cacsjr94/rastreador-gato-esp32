# 🐾 Rastreador IoT para Animais de Estimação: Monitorização, Localização e Alertas de Fuga Baseados em ESP32

> **Projeto de Extensão Universitária (4º Período – Ciência da Computação)**
>
> **Instituição:** Centro Universitário de Ensino Superior do Amazonas (CIESA) – Manaus/AM
>
> **Autor:** Carlos Alberto Correa da Silva Junior
>
> **Orientadora:** Me. Janaina Silva de Souza
>
> **Ano:** 2026

---

## 📋 1. Visão Geral e Contexto Extensionista

Este repositório documenta o desenvolvimento, a configuração completa de ambiente e a validação experimental em bancada de um protótipo de **rastreador IoT de baixo custo para gatos domésticos**, baseado no microcontrolador **ESP32**.

* **Objeto Social:** Proteção e monitoramento de gatos domésticos mantidos por famílias e protetores independentes residentes em Manaus/AM.
* **Problemática:** A saída discreta de felinos da residência dificulta a percepção imediata pelos tutores, expondo os animais a atropelamentos, doenças e maus-tratos. Soluções comerciais costumam ter alto custo de aquisição e mensalidades.
* **Solução Proposta:** Utilizar a própria rede Wi-Fi residencial (2,4 GHz) como referência de **Zona Segura**. Ao detectar a perda contínua dessa rede, o dispositivo dispara uma **notificação push remota** para o smartphone do tutor e ativa automaticamente um **sinal Bluetooth Low Energy (BLE)** para busca por aproximação, apoiado por um painel visual de radar em Python.
* **Alinhamento ODS (ONU):**
  * **ODS 9** (Indústria, Inovação e Infraestrutura) – promoção de soluções tecnológicas abertas e acessíveis.
  * **ODS 11** (Cidades e Comunidades Sustentáveis) – incentivo à guarda responsável e segurança animal em áreas urbanas.

---

## ⚙️ 2. Arquitetura Operacional e Máquina de Estados

O firmware embarcado (`rastreador.ino`) opera por meio de uma máquina de estados autônoma:

| Módulo / Estado | Parâmetro Técnico | Comportamento Validado |
| :--- | :--- | :--- |
| **Portal de Configuração** | SSID: `GatoRastreador_Config`<br>Senha: `12345678`<br>IP: `192.168.4.1` | Provisionamento dinâmico das credenciais Wi-Fi via portal cativo (`WiFiManager`) sem necessidade de alterar ou recompilar o código. |
| **Zona Segura (Normal)** | Rede Wi-Fi 2,4 GHz conectada | Monitoramento periódico da conexão; beacon BLE desligado e contador de falhas na NVS zerado. |
| **Tolerância a Falhas** | Limiar de `3` falhas consecutivas (`Preferences.h` / NVS) | Evita falsos positivos causados por oscilações rápidas do roteador, persistindo a contagem na memória não volátil mesmo em caso de reinicialização. |
| **Alerta Remoto** | `HTTP POST` para `https://ntfy.sh/gato_rastreador_alerta_123` | Envia notificação push imediata ao smartphone do tutor assim que a saída da zona segura é confirmada. |
| **Modo Fuga (BLE)** | Beacon BLE identificado como `GatoRastreador_SOS` | Ativa automaticamente a emissão Bluetooth Low Energy para permitir a localização por aproximação via leitura de RSSI (em dBm). |
| **Retorno Automático** | Reconexão Wi-Fi em segundo plano | Ao retornar ao alcance da rede Wi-Fi doméstica, encerra o anúncio BLE e zera a contagem na NVS automaticamente, sem exigir acionamento do botão físico `EN` (Reset). |

---

## 🛠️ 3. Stack Tecnológica, Hardware e Ferramentas

### Hardware Utilizado na Bancada
* **Microcontrolador:** Placa ESP32 Dev Module (Wi-Fi 2,4 GHz + Bluetooth Low Energy integrados).
* **Alimentação e Comunicação:** Cabo USB de dados/energia (micro-USB ou USB-C, conforme a placa) conectado ao computador ou fonte portátil.
* **Dispositivos Auxiliares:** Smartphone Android/iOS (leitura BLE e recebimento de notificações) e computador de mesa (compilação e execução do radar visual).

### Firmware Embarcado (`rastreador.ino` – C++ / Arduino IDE)
* **`WiFiManager` (tzapu):** Criação de Access Point temporário e portal web de configuração.
* **`Preferences.h` (Nativa ESP32):** Leitura e escrita persistente na memória não volátil (NVS) do ESP32.
* **`HTTPClient.h` / `WiFi.h` (Nativas ESP32):** Monitoramento de rede e envio de alertas via protocolo HTTP.
* **`BLEDevice.h` / `BLEUtils.h` / `BLEServer.h` (Nativas ESP32):** Emissão de pacotes de *advertising* BLE (`GatoRastreador_SOS`).

### Software de Apoio, Simulação e Gestão
* **Aplicativo Mobile:** `nRF Connect for Mobile` (Nordic Semiconductor) — utilizado na aba *Scanner* para leitura estável do sinal RSSI (em dBm) em tempo real (substituiu o app *BLE Radar*, que apresentou instabilidade nos testes comparativos).
* **Serviço de Notificações:** `Ntfy.sh` (tópico: `gato_rastreador_alerta_123`).
* **Dashboard Visual (`radar_ble.py`):** Desenvolvido em **Python** com `Streamlit`, `Matplotlib`, `NumPy` e `Pandas`.
* **Simulação e Gestão:** Simulador **Wokwi** (validação lógica inicial) e **GitHub Projects** (quadro Kanban para acompanhamento das User Stories `US01` a `US04`).

---

## 💻 4. Configuração do Ambiente de Desenvolvimento (Arduino IDE + ESP32)

Siga os passos abaixo para preparar o computador do zero para compilar e gravar o firmware no ESP32:

### 4.1. Instalação da Arduino IDE e Drivers USB
1. Baixe e instale a **Arduino IDE 2.x** através do site oficial: `https://www.arduino.cc/en/software`.
2. Instale o driver conversor USB-Serial correspondente ao chip da sua placa ESP32 (para que a porta `COM` seja reconhecida no Windows):
   * **Chip CP2102 (Silicon Labs):** Baixe o driver *CP210x Universal Windows Driver*.
   * **Chip CH340 / CH341:** Baixe o driver *CH341SER*.
3. Conecte a placa ESP32 ao computador usando um **cabo USB de dados** (evite cabos que apenas carregam energia).

### 4.2. Adição do Suporte às Placas ESP32 na Arduino IDE
1. Abra a Arduino IDE e acesse **Arquivo > Preferências** (`Ctrl + ,`).
2. No campo **URLs Adicionais para Gerenciadores de Placas**, cole o endereço oficial da Espressif:
   ```text
   https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
   ```
3. Clique em **OK**.
4. Abra o **Gerenciador de Placas** no menu lateral esquerdo (ícone de placa) ou em **Ferramentas > Placa > Gerenciador de Placas**.
5. Pesquise por **`esp32`**, localize o pacote **`esp32 by Espressif Systems`** e clique em **Instalar** *(versão 2.0.x ou 3.0.x)*.

### 4.3. Instalação da Biblioteca `WiFiManager`
As bibliotecas `WiFi`, `HTTPClient`, `Preferences` e `BLEDevice` já vêm instaladas nativamente com o pacote do ESP32. Você precisará instalar apenas a biblioteca de portal cativo:
1. Abra o **Gerenciador de Bibliotecas** no menu lateral esquerdo (ícone de livros) ou em **Sketch > Incluir Biblioteca > Gerenciar Bibliotecas** (`Ctrl + Shift + I`).
2. Pesquise por **`WiFiManager`**.
3. Localize **`WiFiManager by tzapu`** e clique em **Instalar**.

### 4.4. Seleção da Placa e Porta Serial
1. Vá em **Ferramentas > Placa > esp32** e selecione **`ESP32 Dev Module`**.
2. Vá em **Ferramentas > Porta** e selecione a porta serial correspondente à placa conectada (ex.: `COM3` no Windows ou `/dev/ttyUSB0` no Linux).
3. Abra o **Monitor Serial** (`Ctrl + Shift + M`) e configure a taxa de transmissão (baud rate) no canto direito para **`115200 baud`**.
4. *(Dica de gravação)* Caso a Arduino IDE fique parada em `Connecting........_____.....` durante o upload, segure o botão **`BOOT`** na placa ESP32 por 2 segundos até iniciar a transferência.

---

## 📜 5. Código-Fonte Completo

### 5.1. Firmware Embarcado (`rastreador.ino`)

Crie um novo sketch na Arduino IDE chamado `rastreador.ino` e insira o código completo abaixo:

```cpp
#include <WiFi.h>
#include <WiFiManager.h>
#include <HTTPClient.h>
#include <Preferences.h>
#include <BLEDevice.h>
#include <BLEUtils.h>
#include <BLEServer.h>

// =====================================================================
// CONFIGURAÇÕES DO PROJETO
// =====================================================================
const char* ntfyServer   = "https://ntfy.sh/gato_rastreador_alerta_123";
const char* apSSID       = "GatoRastreador_Config";
const char* apPassword   = "12345678";
const char* bleDeviceName = "GatoRastreador_SOS";

const int LIMIAR_FALHAS  = 3;      // Falhas consecutivas antes de confirmar fuga
const unsigned long INTERVALO_VERIFICACAO = 5000; // Intervalo de checagem (5s)

// =====================================================================
// VARIÁVEIS GLOBAIS E OBJETOS
// =====================================================================
Preferences preferences;
BLEServer* pServer = nullptr;
BLEAdvertising* pAdvertising = nullptr;

int contadorFalhas = 0;
bool modoFugaAtivo = false;
bool alertaEnviado = false;
unsigned long ultimaVerificacao = 0;

// =====================================================================
// FUNÇÕES AUXILIARES
// =====================================================================

void iniciarBeaconBLE() {
  if (!modoFugaAtivo) {
    Serial.println("[BLE] Iniciando beacon de busca aproximada...");
    BLEDevice::init(bleDeviceName);
    pServer = BLEDevice::createServer();
    pAdvertising = BLEDevice::getAdvertising();
    pAdvertising->setScanResponse(true);
    pAdvertising->setMinPreferred(0x06);
    pAdvertising->setMinPreferred(0x12);
    BLEDevice::startAdvertising();
    modoFugaAtivo = true;
    Serial.println("[BLE] Beacon ativado ativamente no ar.");
  }
}

void pararBeaconBLE() {
  if (modoFugaAtivo) {
    Serial.println("[BLE] Retorno a zona segura. Encerrando beacon BLE...");
    BLEDevice::stopAdvertising();
    BLEDevice::deinit(false);
    modoFugaAtivo = false;
    alertaEnviado = false;
  }
}

void enviarAlertaRemoto() {
  if (alertaEnviado) return;

  if (WiFi.status() == WL_CONNECTED) {
    HTTPClient http;
    http.begin(ntfyServer);
    http.addHeader("Title", "ALERTA DE FUGA - GatoRastreador");
    http.addHeader("Priority", "urgent");
    http.addHeader("Tags", "warning,cat");

    String payload = "O rastreador saiu da zona segura Wi-Fi! Ativando busca aproximada via Bluetooth (GatoRastreador_SOS).";
    int httpResponseCode = http.POST(payload);

    if (httpResponseCode > 0) {
      Serial.printf("[HTTP] Notificacao enviada com sucesso! Codigo: %d\n", httpResponseCode);
      alertaEnviado = true;
    } else {
      Serial.printf("[HTTP] Falha ao enviar notificacao. Erro: %s\n", http.errorToString(httpResponseCode).c_str());
    }
    http.end();
  } else {
    Serial.println("[HTTP] Impossivel enviar alerta: Sem conexao Wi-Fi ativa.");
  }
}

void salvarFalhasNVS(int valor) {
  preferences.begin("rastreador", false);
  preferences.putInt("falhas", valor);
  preferences.end();
}

int lerFalhasNVS() {
  preferences.begin("rastreador", true);
  int valor = preferences.getInt("falhas", 0);
  preferences.end();
  return valor;
}

// =====================================================================
// SETUP
// =====================================================================
void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("\n[INIT] Iniciando Rastreador IoT - Prova de Conceito (Bancada)");

  // Recupera contagem persistida na NVS
  contadorFalhas = lerFalhasNVS();
  Serial.printf("[NVS] Falhas anteriores recuperadas: %d\n", contadorFalhas);

  // Provisionamento Wi-Fi via Portal Cativo
  Serial.println("[WIFI] Conectando a rede Wi-Fi via WiFiManager...");
  WiFiManager wm;
  // Descomente a linha abaixo apenas se precisar resetar as credenciais salvas para testes:
  // wm.resetSettings();

  bool conectado = wm.autoConnect(apSSID, apPassword);

  if (!conectado) {
    Serial.println("[WIFI] Falha na conexao inicial. Entrando em modo de contingencia...");
  } else {
    Serial.println("[WIFI] Conectado com sucesso a rede Wi-Fi!");
    contadorFalhas = 0;
    salvarFalhasNVS(0);
  }
}

// =====================================================================
// LOOP PRINCIPAL (MÁQUINA DE ESTADOS)
// =====================================================================
void loop() {
  unsigned long agora = millis();

  if (agora - ultimaVerificacao >= INTERVALO_VERIFICACAO) {
    ultimaVerificacao = agora;

    if (WiFi.status() == WL_CONNECTED) {
      // Estado: ZONA SEGURA (Normal)
      if (contadorFalhas > 0 || modoFugaAtivo) {
        contadorFalhas = 0;
        salvarFalhasNVS(0);
        pararBeaconBLE();
      }
      Serial.println("[ZONA SEGURA] Dispositivo dentro do alcance da rede Wi-Fi domestica.");
    } else {
      // Estado: PERDA DE SINAL / TOLERÂNCIA A FALHAS
      contadorFalhas++;
      salvarFalhasNVS(contadorFalhas);
      Serial.printf("[Alerta] Falha de conexao detectada! Contador consecutivo: %d/%d\n", contadorFalhas, LIMIAR_FALHAS);

      // Tenta reconexão em segundo plano
      WiFi.reconnect();

      // Confirmação de Fuga ao atingir o limiar
      if (contadorFalhas >= LIMIAR_FALHAS) {
        enviarAlertaRemoto();
        iniciarBeaconBLE();
      }
    }
  }
}
```

---

### 5.2. Painel Visual de Radar de Proximidade (`radar_ble.py`)

Crie um arquivo chamado `radar_ble.py` na pasta do projeto e insira o código abaixo:

```python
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

st.title("Radar de Aproximação BLE — GatoRastreador_SOS")
st.caption("Medição de proximidade baseado no RSSI (dBm) lido no nRF Connect e histórico de variação do sinal.")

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
        "Posição Visual no radar (°)",
        min_value=0,
        max_value=359,
        value=45,
        step=15,
        help="Ângulo ilustrativo no gráfico (RSSI indica distância radial, não direção absoluta)."
    )

col_btn1, col_btn2 = st.columns([2, 1])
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

    # Anéis de referência de proximidade
    theta_circ = np.linspace(0, 2 * np.pi, 200)
    ax.plot(theta_circ, np.full_like(theta_circ, 1.5), linestyle="--", color="#2979FF", linewidth=1.2)
    ax.plot(theta_circ, np.full_like(theta_circ, 3.5), color="#FF9100", linewidth=1.2)
    ax.plot(theta_circ, np.full_like(theta_circ, 6.0), color="#00C853", linewidth=1.2)
    ax.plot(theta_circ, np.full_like(theta_circ, 8.5), color="#FF1744", linewidth=1.2)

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

    ax.set_title("Radar de Proximidade por Intensidade de Sinal (RSSI)", pad=18, fontweight="bold")
    st.pyplot(fig)

with col_hist:
    st.subheader("Histórico de Leituras")
    if st.session_state.historico:
        df_hist = pd.DataFrame(st.session_state.historico)
        st.dataframe(df_hist, use_container_width=True, hide_index=True)
    else:
        st.write("Nenhuma leitura registrada na sessão ainda. Clique em **Registrar leitura atual no histórico** para acompanhar a aproximação ou afastamento.")
```

---

## 📐 6. Modelo Matemático do Radar de Proximidade

O painel visual estima a distância radial aproximada em metros utilizando o **Modelo de Perda de Percurso Log-Distance**:

$$
d = 10^{\left(\frac{\text{TxPower} - \text{RSSI}}{10 \cdot n}\right)}
$$

Onde:
* $d$: Distância radial estimada em metros.
* $\text{TxPower}$: Potência de referência medida a 1 metro de distância (padrão configurável: `-59 dBm`).
* $\text{RSSI}$: Intensidade do sinal recebido informada pelo usuário (em dBm).
* $n$: Expoente de atenuação ambiental (padrão configurável: `2.5` para ambientes internos com obstáculos).

### Referência Prática de Leitura RSSI (Validada em Campo)
* **Proximidade imediata / curta distância:** valores menos negativos, entre `-43 dBm` e `-58 dBm` (ex.: `-58 dBm` $\approx 2,3\text{ m}$, status `PERTO`).
* **Maior afastamento ou presença de barreiras físicas (paredes/móveis):** valores mais negativos, em torno de `-78 dBm` ou inferiores.

---

## 🚀 7. Passo a Passo de Operação em Bancada

### Passo 1: Configuração Inicial do ESP32 (Provisionamento Wi-Fi)
1. Grave o firmware `rastreador.ino` na placa **ESP32 Dev Module** (Monitor Serial em `115200 baud`).
2. Ao ligar pela primeira vez (ou sem rede salva), o ESP32 iniciará o ponto de acesso **`GatoRastreador_Config`** (senha: **`12345678`**).
3. Conecte-se a essa rede pelo smartphone e acesse **`http://192.168.4.1`** no navegador.
4. Selecione a rede Wi-Fi residencial (**2,4 GHz**), insira a senha e salve. O ESP32 reiniciará a conexão e entrará no estado **`[ZONA SEGURA]`**.

### Passo 2: Configuração dos Alertas Push (`Ntfy.sh`)
1. Instale o aplicativo **ntfy** no smartphone (Android ou iOS).
2. Inscreva-se no tópico configurado no firmware: **`gato_rastreador_alerta_123`**.
3. Caso o ESP32 perca a conexão Wi-Fi por **3 verificações consecutivas**, o alerta de fuga será disparado e o beacon BLE **`GatoRastreador_SOS`** será ativado automaticamente.

### Passo 3: Busca por Proximidade com `nRF Connect`
1. Abra o aplicativo **nRF Connect** no smartphone e acesse a aba **SCANNER**.
2. Localize o dispositivo **`GatoRastreador_SOS`**.
3. Observe o valor de **RSSI (em dBm)** em tempo real enquanto se desloca: quanto menos negativo o número (ex.: saindo de `-78 dBm` para `-52 dBm`), mais próximo você está do rastreador.

### Passo 4: Execução do Painel Visual (`radar_ble.py`)
1. Instale as bibliotecas Python necessárias:
   ```bash
   pip install streamlit matplotlib numpy pandas
   ```
2. No terminal integrado do VS Code (`Ctrl + '`), execute:
   ```bash
   streamlit run radar_ble.py
   ```
   *(Alternativa caso o PATH não reconheça o executável: `python -m streamlit run radar_ble.py`)*
3. Acesse **`http://localhost:8501`** no navegador, informe o **RSSI (dBm)** lido no *nRF Connect* e acompanhe o gráfico polar e o histórico temporal.

---

## ✅ 8. O Que Foi Feito vs. ⏳ O Que Não Foi Feito (Escopo e Limitações)

### ✔️ O Que Foi Implementado e Validado (Escopo Concluído)
* **[US01] Monitoramento da Zona Segura:** Verificação contínua da rede Wi-Fi 2,4 GHz e provisionamento sem código via `WiFiManager`.
* **[US02] Persistência de Falhas em NVS:** Contagem de 3 falhas consecutivas armazenada na memória não volátil (`Preferences.h`), resistindo a reinicializações.
* **[US03] Notificações Remotas:** Integração HTTP com `Ntfy.sh` para alertas imediatos no smartphone.
* **[US04] Busca Aproximada via BLE e Radar Visual:** Ativação automática do beacon `GatoRastreador_SOS`, validação de estabilidade no `nRF Connect` e criação do painel interativo `radar_ble.py` em Streamlit.
* **Retorno Automático à Zona Segura:** Desligamento automático do BLE e limpeza do contador NVS ao reconectar no Wi-Fi, sem intervenção manual.
* **Validação com a Comunidade Externa:** Demonstrações práticas com tutores de gatos em Manaus para avaliação de usabilidade, clareza dos alertas e levantamento de requisitos ergonômicos.

### ⚠️ Limitações Técnicas e Itens Não Implementados Nesta Etapa (Trabalhos Futuros)
* **Miniaturização e Invólucro 3D:** O protótipo atual opera em configuração de bancada (placa bruta), sem impressão 3D de caixa protetora e sem fixação física direta em coleiras nos animais (devido a prazos e logística de aquisição no cronograma acadêmico).
* **Alimentação Autônoma por Bateria:** A alimentação na bancada é feita via cabo USB (computador ou power bank); a integração com bateria **LiPo 3,7 V (400 mAh)** e módulo carregador **TP4056** permanece planejada para a etapa seguinte.
* **Ausência de Módulo GPS:** O sistema depende da cobertura Wi-Fi de 2,4 GHz para detectar a saída da zona segura e do alcance curto do Bluetooth Low Energy para busca local.
* **Direcionalidade do Radar:** Por utilizar apenas intensidade de sinal (`RSSI`) de uma única antena, o `radar_ble.py` indica distância radial (aproximação ou afastamento), **não fornecendo direção geográfica absoluta** (Norte/Sul/Leste/Oeste reais). Além disso, paredes, móveis e orientação da antena causam atenuação e variação no sinal.
* **Entrada Manual de RSSI no PC:** Como o computador de mesa utilizado na bancada não possui adaptador Bluetooth integrado, os valores lidos no *nRF Connect* pelo smartphone são digitados manualmente na interface do `radar_ble.py`.

---

## 💰 9. Orçamento e Recursos Materiais

O projeto foi custeado integralmente com recursos próprios do estudante extensionista:

| Nº | Descrição do Componente | Valor Unitário (R$) | Quantidade | Valor Total (R$) | Status |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 1 | Placa microcontroladora ESP32 Dev Module | 45,00 | 1 | 45,00 | **Em uso (Bancada)** |
| 2 | Bateria LiPo 3,7 V, 400 mAh + carregador TP4056 | 35,00 | 1 | 35,00 | Etapa futura |
| 3 | Filamento PLA para invólucro 3D da coleira | 15,00 | 1 | 15,00 | Etapa futura |
| — | **Subtotal já disponível (Bancada Atual)** | — | — | **45,00** | — |
| — | **Total Geral Estimado (Com Etapa Futura)** | — | — | **95,00** | — |

---

## 📅 10. Cronograma de Execução (2026)

| Etapas do Projeto | Ago. | Set. | Out. | Nov. | Dez. |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **1** – Levantamento de requisitos e zona segura (`US01`) | X | X | | | |
| **2** – Persistência de falhas em NVS (`US02`) | | X | X | | |
| **3** – Integração das notificações push (`US03`) | | | X | | |
| **4** – Configuração e teste do BLE / radar visual (`US04`) | | | | X | |
| **5** – Testes com tutores e ajustes de bancada | | | | X | X |
| **6** – Documentação técnica e relatório final | | | | X | X |

---

## 📄 11. Histórico de Evolução do Relatório Acadêmico (ABNT)

O relatório final (`Carlos_Correa_Extensao_Final_v17.docx`) passou por ciclos estruturados de refinamento técnico e normativo (ABNT NBR 6024 e NBR 6027):

1. **Padronização Tipográfica e Estrutural:** Fonte Arial 12 pt, texto justificado, espaçamento entre linhas 1,5, espaçamento de `6 pt` entre parágrafos e prevenção de quebras de página em títulos, sumário e quadros (`Quadros 1 a 4`).
2. **Clareza Textual nas Seções de Validação (`4.3` e `4.4`):** Reescrita orientada à clareza de uso prático, explicando de forma direta a interpretação dos valores negativos de RSSI (dBm) e o fluxo operacional do `radar_ble.py`.
3. **Integração Visual Completa (`Figuras 1 a 4`):**
   * **Figura 1:** Provisionamento via `WiFiManager` (`192.168.4.1`) e monitoramento da `ZONA SEGURA` no Monitor Serial.
   * **Figura 2:** Contagem consecutiva de falhas (`1/3` a `3/3`) e ativação automática do beacon BLE no Monitor Serial.
   * **Figura 3:** Detecção contínua do dispositivo `GatoRastreador_SOS` e leitura de RSSI na aba *Scanner* do `nRF Connect`.
   * **Figura 4:** Interface web do `radar_ble.py` rodando localmente via Streamlit (`localhost:8501`) com leitura de `-58 dBm` (`~2.3 m`, status `PERTO`) e gráfico polar.

---

## 📚 12. Referências Técnicas

* **ABNT NBR 6024:** Informação e documentação – Numeração progressiva das seções de um documento – Apresentação. Rio de Janeiro, 2012.
* **ABNT NBR 6027:** Informação e documentação – Sumário – Apresentação. Rio de Janeiro, 2012.
* **ESPRESSIF SYSTEMS.** *ESP32 Technical Reference Manual*. Version 4.5. 2023. Disponível em: <https://www.espressif.com/>.
* **NORDIC SEMICONDUCTOR.** *nRF Connect for Mobile: Bluetooth Low Energy testing and scanning tool*. Trondheim, 2026. Disponível em: <https://www.nordicsemi.com/>.
* **STREAMLIT INC.** *Streamlit Documentation: Interactive web applications for data and engineering prototypes*. San Francisco, 2026. Disponível em: <https://docs.streamlit.io/>.
* **WOKWI.** *ESP32 Simulator Documentation*. 2026. Disponível em: <https://docs.wokwi.com/>.