# Changelog

## [1.0.0] — 2026-11-30
### Adicionado
- Firmware `rastreador.ino` (ESP32): zona segura via Wi-Fi, tolerância a falhas (NVS), alerta ntfy, beacon BLE `GatoRastreador_SOS`, retorno automático.
- Dashboard `radar_ble.py` (Streamlit) com estimativa de distância por RSSI (modelo log-distance).
- Documentação técnica (`rastreador.md`) e relatório acadêmico (PDF/DOCX).
- Ficha de avaliação mapeada e plano de entrega.

### Limitações conhecidas
- Protótipo de bancada (sem bateria, invólucro 3D, GPS).
- Alerta HTTP pode falhar na fuga (Wi-Fi indisponível).
- RSSI manual (sem Bluetooth no PC de bancada).
