# Rastreador IoT para Animais de Estimação: Monitorização, Localização e Alertas de Fuga Baseados em ESP32

> **Projeto de Extensão Universitária (4º Período – Ciência da Computação)**  
> **Instituição:** Centro Universitário de Ensino Superior do Amazonas (CIESA) – Manaus/AM  
> **Autor:** Carlos Alberto Correa da Silva Junior  
> **Orientadora:** Me. Janaina Silva de Souza  
> **Ano:** 2026

---

## 1. Visão geral e contexto extensionista

Este repositório documenta o desenvolvimento e a validação em bancada de um protótipo de **rastreador IoT de baixo custo para gatos domésticos**, baseado no microcontrolador **ESP32**.

- **Objeto social:** proteção e monitoramento de gatos domésticos mantidos por famílias e tutores em Manaus/AM.
- **Problemática:** a saída discreta de felinos da residência dificulta a percepção imediata pelos tutores. Soluções comerciais podem ter custo elevado e dependências de serviço.
- **Solução proposta:** usar a rede Wi-Fi residencial (2,4 GHz) como **zona segura**. Ao confirmar a perda contínua da rede (3 falhas consecutivas), o dispositivo tenta enviar **notificação push** via ntfy.sh e ativa um **beacon BLE** (`GatoRastreador_SOS`) para busca por aproximação, apoiado por um painel visual em Python/Streamlit.
- **ODS:** ODS 9 (Indústria, Inovação e Infraestrutura) e ODS 11 (Cidades e Comunidades Sustentáveis).

## 2. Arquitetura operacional e máquina de estados

O firmware (`firmware/rastreador.ino`) opera por máquina de estados:

| Estado/Módulo | Parâmetro técnico | Comportamento |
|---|---|---|
| Portal de configuração | SSID `GatoRastreador_Config`, senha `12345678`, IP `192.168.4.1` | Provisionamento Wi-Fi via WiFiManager, sem recompilar o código. |
| Zona segura | Wi-Fi 2,4 GHz conectado | Monitoramento periódico; BLE desligado; contador NVS zerado. |
| Tolerância a falhas | 3 falhas consecutivas (`Preferences.h`/NVS) | Evita falsos alertas por oscilação rápida do roteador; persiste contagem. |
| Alerta remoto | HTTP POST para `https://ntfy.sh/gato_rastreador_alerta_123` | Tenta enviar notificação push quando a fuga é confirmada. |
| Modo fuga (BLE) | Beacon `GatoRastreador_SOS` | Ativa BLE para busca por aproximação via RSSI no nRF Connect. |
| Retorno automático | Reconexão Wi-Fi | Zera NVS e desliga BLE automaticamente, sem pressionar EN. |

## 3. Stack tecnológica

### Hardware de bancada
- ESP32 Dev Module (Wi-Fi 2,4 GHz + BLE).
- Cabo USB de dados/energia.
- Smartphone com nRF Connect e ntfy.
- Computador para Arduino IDE e dashboard Streamlit.

### Firmware (C++/Arduino)
- `WiFiManager` (tzapu): portal cativo.
- `Preferences.h`: NVS.
- `WiFi.h` / `HTTPClient.h`: conexão e alerta HTTP.
- `BLEDevice.h` / `BLEUtils.h` / `BLEServer.h`: advertising BLE.

### Software de apoio
- **nRF Connect for Mobile:** leitura de RSSI (aba Scanner).
- **ntfy.sh:** tópico `gato_rastreador_alerta_123`.
- **radar_ble.py:** Python + Streamlit + Matplotlib + NumPy + Pandas.
- **Wokwi:** validação lógica inicial.
- **GitHub Projects:** acompanhamento das entregas US01–US04.

## 4. Configuração do ambiente

### 4.1 Arduino IDE e drivers
1. Instale a Arduino IDE 2.x.
2. Instale o driver USB-Serial da placa (CP2102 ou CH340).
3. Use cabo USB de dados.

### 4.2 Suporte ESP32
Adicione a URL no Gerenciador de Placas:

```text
https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
```

Instale **esp32 by Espressif Systems**.

### 4.3 Biblioteca
Instale **WiFiManager by tzapu**. As bibliotecas WiFi, HTTPClient, Preferences e BLE já vêm no pacote ESP32.

### 4.4 Gravação
- Placa: **ESP32 Dev Module**.
- Baud do Monitor Serial: **115200**.
- Se travar em `Connecting...`, segure `BOOT`.

## 5. Código-fonte

O código-fonte completo e atualizado está nos arquivos do repositório:

- Firmware: [`../firmware/rastreador.ino`](../firmware/rastreador.ino)
- Dashboard: [`../dashboard/radar_ble.py`](../dashboard/radar_ble.py)

### Parâmetros principais do firmware

```cpp
const char* ntfyServer    = "https://ntfy.sh/gato_rastreador_alerta_123";
const char* apSSID        = "GatoRastreador_Config";
const char* apPassword    = "12345678";
const char* bleDeviceName = "GatoRastreador_SOS";
const int LIMIAR_FALHAS   = 3;
const unsigned long INTERVALO_VERIFICACAO = 5000;
```

## 6. Modelo matemático do radar de proximidade

O painel estima distância radial aproximada pelo modelo log-distance:

$$
d = 10^{\left(\frac{TxPower - RSSI}{10 \cdot n}\right)}
$$

- `d`: distância estimada (m).
- `TxPower`: RSSI de referência a 1 m (padrão -59 dBm).
- `RSSI`: sinal medido (dBm).
- `n`: expoente ambiental (padrão 2,5).

**Interpretação prática:** valores menos negativos (ex.: -52 a -58 dBm) indicam maior proximidade; valores mais negativos (ex.: -78 dBm) indicam maior distância ou atenuação por obstáculos. O resultado é radial, não indica direção geográfica.

## 7. Passo a passo de operação em bancada

1. **Provisionamento:** grave o firmware; conecte em `GatoRastreador_Config`; acesse `192.168.4.1`; configure a rede 2,4 GHz.
2. **Alertas:** instale o app ntfy e assine `gato_rastreador_alerta_123`.
3. **Busca BLE:** no nRF Connect (Scanner), localize `GatoRastreador_SOS` e observe o RSSI.
4. **Dashboard:**

```bash
pip install streamlit matplotlib numpy pandas
streamlit run dashboard/radar_ble.py
```

Acesse `http://localhost:8501`.

## 8. O que foi feito e limitações

### Implementado e validado
- US01: monitoramento da zona segura Wi-Fi e provisionamento via WiFiManager.
- US02: tolerância a 3 falhas consecutivas com persistência em NVS.
- US03: tentativa de notificação push via ntfy.sh.
- US04: beacon BLE `GatoRastreador_SOS`, leitura no nRF Connect e protótipo `radar_ble.py`.
- Retorno automático à zona segura sem pressionar EN.
- Consulta à comunidade externa por formulário online (22 respondentes, 02/12/2026), com resultados consolidados no relatório.

### Limitações
- Protótipo de bancada: sem invólucro 3D, sem bateria LiPo/TP4056, sem GPS.
- Alerta HTTP depende de conectividade no momento da transição; pode falhar se o Wi-Fi já estiver indisponível.
- RSSI indica proximidade radial, não direção geográfica; sofre atenuação por obstáculos.
- Leitura RSSI no dashboard é manual quando o PC não tem Bluetooth.
- A consulta à comunidade foi online, amostra de conveniência (n=22), sem demonstração presencial do dispositivo.

## 9. Orçamento (BOM)

| Nº | Descrição | Valor unit. (R$) | Qtde | Total (R$) | Status |
|---:|---|---:|---:|---:|---|
| 1 | ESP32 Dev Module | 45,00 | 1 | 45,00 | Em uso (bancada) |
| 2 | Bateria LiPo 3,7 V 400 mAh + TP4056 | 35,00 | 1 | 35,00 | Etapa futura |
| 3 | Filamento PLA para invólucro 3D | 15,00 | 1 | 15,00 | Etapa futura |
| — | Subtotal bancada | — | — | 45,00 | — |
| — | Total estimado com etapa futura | — | — | 95,00 | — |

## 10. Cronograma (2026)

| Etapa | Ago | Set | Out | Nov | Dez |
|---|:---:|:---:|:---:|:---:|:---:|
| Requisitos e zona segura (US01) | X | X | | | |
| Persistência NVS (US02) | | X | X | | |
| Notificações push (US03) | | | X | | |
| BLE e radar visual (US04) | | | | X | |
| Testes e ajustes | | | | X | X |
| Documentação e relatório final | | | | X | X |

## 11. Evidências

- Figura 1: `docs/figura1_provisionamento_wifi.png`
- Figura 2: `docs/figura2_falhas_consecutivas.png`
- Figura 3: `docs/figura3_nrf_connect_rssi.jpg`
- Figura 4: `docs/figura4_radar_ble_streamlit.png`
- Relatório ABNT4: `docs/Relatorio_Revisado_ABNT4.pdf`
- Consulta à comunidade: `docs/respostas_formulario.csv`

## 12. Referências

- ASSOCIAÇÃO BRASILEIRA DE NORMAS TÉCNICAS. **ABNT NBR 6024**. Rio de Janeiro: ABNT, 2012a.
- ASSOCIAÇÃO BRASILEIRA DE NORMAS TÉCNICAS. **ABNT NBR 6027**. Rio de Janeiro: ABNT, 2012b.
- BECK, K. et al. **Manifesto para Desenvolvimento Ágil de Software**. 2001.
- ESPRESSIF SYSTEMS. **ESP32 Technical Reference Manual**. Version 5.9. 2026.
- KUROSE, J. F.; ROSS, K. W. **Redes de computadores e a Internet**. 8. ed. Porto Alegre: Bookman, 2021.
- NORDIC SEMICONDUCTOR. **nRF Connect for Mobile**. 2026.
- RAPPAPORT, T. S. **Wireless communications: principles and practice**. 2. ed. Upper Saddle River: Prentice Hall, 2002.
- STREAMLIT INC. **Streamlit documentation**. 2026.
- TZAPU. **WiFiManager**. GitHub, 2024.
- WOKWI. **ESP32 simulator documentation**. 2026.
