# Rastreador IoT para Animais de Estimação (ESP32)

> Projeto de Extensão Universitária — 4º período, Ciência da Computação, Centro Universitário de Ensino Superior do Amazonas (CIESA), Manaus/AM, 2026.  
> **Autor:** Carlos Alberto Correa da Silva Junior · **Orientadora:** Me. Janaina Silva de Souza

Protótipo de baixo custo que usa a rede Wi-Fi 2,4 GHz residencial como **zona segura** para gatos domésticos. Ao confirmar a saída após 3 falhas consecutivas, o ESP32 tenta enviar notificação push via [ntfy.sh](https://ntfy.sh) e ativa um beacon BLE (`GatoRastreador_SOS`) para busca por aproximação, apoiado por um painel visual em Python/Streamlit.

## Visão geral

- **Problema:** fuga discreta de gatos domésticos, com reação tardia do tutor.
- **Solução:** monitoramento da conexão Wi-Fi como indicador de permanência; alerta remoto; busca local por BLE/RSSI.
- **ODS:** ODS 9 (Indústria, Inovação e Infraestrutura) e ODS 11 (Cidades e Comunidades Sustentáveis).

## Funcionalidades

| Funcionalidade | Implementação |
|---|---|
| Provisionamento Wi-Fi | WiFiManager, portal cativo `GatoRastreador_Config` (`12345678`), `http://192.168.4.1` |
| Zona segura | Verificação periódica da rede Wi-Fi 2,4 GHz a cada 5 s |
| Tolerância a falhas | 3 falhas consecutivas persistidas em NVS (`Preferences.h`) |
| Alerta remoto | HTTP POST para `https://ntfy.sh/gato_rastreador_alerta_123` |
| Busca aproximada | Beacon BLE `GatoRastreador_SOS`, leitura RSSI no nRF Connect |
| Retorno automático | Ao reconectar ao Wi-Fi, zera NVS e desliga BLE sem pressionar EN |
| Painel visual | `dashboard/radar_ble.py` com modelo log-distance para estimativa radial |

## Arquitetura

```mermaid
flowchart TD
    A[Boot ESP32] --> B[Carrega falhas da NVS]
    B --> C[WiFiManager / Portal cativo]
    C --> D{Wi-Fi conectado?}
    D -->|Sim| E[Zona segura]
    E --> F{Perdeu Wi-Fi?}
    F -->|Não| E
    F -->|Sim| G[Incrementa falhas na NVS]
    G --> H{Falhas >= 3?}
    H -->|Não| D
    H -->|Sim| I[Tenta alerta ntfy]
    I --> J[Ativa BLE GatoRastreador_SOS]
    J --> K{Wi-Fi retornou?}
    K -->|Não| J
    K -->|Sim| L[Zera NVS / desliga BLE]
    L --> E
    J --> M[nRF Connect lê RSSI]
    M --> N[radar_ble.py estima distância]
```

## Estrutura do repositório

```text
.
├── dashboard/
│   └── radar_ble.py                  # Painel Streamlit de proximidade
├── docs/
│   ├── figura1_provisionamento_wifi.png
│   ├── figura2_falhas_consecutivas.png
│   ├── figura3_nrf_connect_rssi.jpg
│   ├── figura4_radar_ble_streamlit.png
│   ├── rastreador.md                 # Documentação técnica detalhada
│   ├── Relatorio_Revisado_ABNT4.docx # Relatório acadêmico
│   ├── Relatorio_Revisado_ABNT4.pdf
│   └── respostas_formulario.csv      # Dados da consulta à comunidade (n=22)
├── firmware/
│   └── rastreador.ino                # Firmware ESP32
├── hardware/
│   ├── bom.csv                       # Lista de materiais
│   ├── circuito.png
│   └── diagram.json                  # Diagrama Wokwi
├── tests/
│   └── TEST_PLAN.md                  # Plano de testes de bancada
├── CHANGELOG.md
├── LICENSE
└── README.md
```

## Requisitos

### Firmware
- Arduino IDE 2.x
- Pacote `esp32 by Espressif Systems` (2.0.x ou 3.0.x)
- Biblioteca `WiFiManager` by tzapu
- Placa ESP32 Dev Module

### Dashboard
- Python 3.10+
- Pacotes: `streamlit matplotlib numpy pandas`

### Aplicativos
- nRF Connect (leitura RSSI)
- ntfy (recebimento de notificações push)

## Como executar

### 1. Firmware

1. Abra `firmware/rastreador.ino` na Arduino IDE.
2. Selecione **ESP32 Dev Module** e a porta serial correta.
3. Configure o Monitor Serial para **115200 baud**.
4. Faça upload. Se ficar em `Connecting...`, segure o botão `BOOT`.
5. Na primeira inicialização, conecte no Wi-Fi `GatoRastreador_Config` (senha `12345678`) e acesse `http://192.168.4.1`.
6. Informe a rede Wi-Fi doméstica 2,4 GHz.

### 2. Dashboard

```bash
pip install streamlit matplotlib numpy pandas
streamlit run dashboard/radar_ble.py
```

Acesse `http://localhost:8501` e informe o RSSI lido no nRF Connect.

## Testes e evidências

- Plano de testes: [`tests/TEST_PLAN.md`](tests/TEST_PLAN.md)
- Evidências visuais: [`docs/`](docs/)
- Consulta à comunidade: [`docs/respostas_formulario.csv`](docs/respostas_formulario.csv) (22 respostas, 02/12/2026)

## Limitações conhecidas

- Protótipo de bancada: sem bateria LiPo, invólucro 3D ou GPS.
- O alerta HTTP depende de conectividade; na fuga o Wi-Fi pode estar indisponível no momento do envio.
- RSSI indica proximidade radial, não direção geográfica.
- Leitura de RSSI no dashboard é manual quando o PC não possui Bluetooth.
- Consulta à comunidade foi online, por amostra de conveniência (n=22), sem demonstração presencial.

## Documentação

- Documentação técnica: [`docs/rastreador.md`](docs/rastreador.md)
- Relatório ABNT: [`docs/Relatorio_Revisado_ABNT4.pdf`](docs/Relatorio_Revisado_ABNT4.pdf)
- BOM: [`hardware/bom.csv`](hardware/bom.csv)

## Licença

MIT. Veja [LICENSE](LICENSE).

## Autor

Carlos Alberto Correa da Silva Junior — CIESA/Manaus, 2026.  
Orientadora: Me. Janaina Silva de Souza.
