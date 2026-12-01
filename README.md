# Rastreador IoT para Animais de Estimação (ESP32)

> Projeto de Extensão Universitária — 4º Período, Ciência da Computação (CIESA/Manaus, 2026).

Protótipo de baixo custo que usa a rede Wi-Fi 2,4 GHz residencial como **Zona Segura** para gatos domésticos. Ao confirmar a saída (3 falhas consecutivas), dispara notificação push via [ntfy.sh](https://ntfy.sh) e ativa um beacon BLE (`GatoRastreador_SOS`) para busca por aproximação, apoiado por um painel visual em Python (Streamlit).

## Funcionalidades

- Provisionamento Wi-Fi sem recompilar o código (WiFiManager, portal cativo em `192.168.4.1`).
- Tolerância a falhas (3 falhas consecutivas persistidas em NVS via `Preferences.h`).
- Alerta remoto por HTTP POST (ntfy.sh).
- Beacon BLE `GatoRastreador_SOS` ativado automaticamente na fuga.
- Retorno automático à zona segura (zera NVS e desliga BLE).
- Painel visual `radar_ble.py` (Streamlit) com estimativa de distância por RSSI (modelo log-distance).

## Estrutura do repositório

```
rastreador/
├── firmware/        # rastreador.ino (ESP32)
├── dashboard/       # radar_ble.py (Streamlit)
├── docs/            # rastreador.md, relatório (PDF/DOCX)
├── hardware/        # BOM / orçamento
├── tests/           # cenários de bancada
├── README.md
├── .gitignore
├── LICENSE
└── CHANGELOG.md
```

## Requisitos

- Arduino IDE 2.x + pacote `esp32 by Espressif Systems` (2.0.x ou 3.0.x).
- Biblioteca `WiFiManager by tzapu`.
- Python 3.10+ com `streamlit`, `matplotlib`, `numpy`, `pandas`.
- Smartphone com nRF Connect (leitura RSSI) e app ntfy (notificações).

## Setup do firmware

1. Abra `firmware/rastreador.ino` na Arduino IDE.
2. Selecione a placa **ESP32 Dev Module** e a porta serial.
3. Compile e grave (baud 115200).
4. Na primeira inicialização, conecte-se à rede `GatoRastreador_Config` (senha `12345678`) e acesse `http://192.168.4.1` para configurar o Wi-Fi residencial (2,4 GHz).

## Executar o painel visual

```bash
pip install streamlit matplotlib numpy pandas
streamlit run dashboard/radar_ble.py
```
Acesse `http://localhost:8501`.

## Limitações conhecidas

- Protótipo de bancada (sem bateria LiPo, invólucro 3D ou GPS).
- O alerta HTTP depende de conectividade; na fuga o Wi-Fi pode estar indisponível (limitação documentada).
- RSSI indica distância radial, não direção geográfica.
- Leitura de RSSI é manual (sem Bluetooth no PC de bancada).

## Licença

MIT — veja [LICENSE](LICENSE).

## Autor

Carlos Alberto Correa da Silva Junior — CIESA/Manaus, 2026. Orientadora: Me. Janaina Silva de Souza.
