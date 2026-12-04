# Changelog

## [1.1.0] - 2026-12-03

### Adicionado
- Relatório acadêmico ABNT4 revisado (`docs/Relatorio_Revisado_ABNT4.docx` e `.pdf`).
- Dados da consulta à comunidade externa (`docs/respostas_formulario.csv`, n=22).
- Plano de testes de bancada (`tests/TEST_PLAN.md`).

### Alterado
- README reescrito com arquitetura, estrutura real do repositório, setup, limitações e evidências.
- `docs/rastreador.md` atualizado para refletir o estado atual do protótipo, firmware, dashboard e validação.
- `.gitignore` ampliado para artefatos temporários e backups locais.

### Observações
- Mantidas as limitações conhecidas: bancada sem bateria/invólucro/GPS, alerta HTTP dependente de conectividade, RSSI radial/manual.

## [1.0.0] - 2026-11-30

### Adicionado
- Firmware `rastreador.ino` (ESP32): zona segura via Wi-Fi, tolerância a falhas (NVS), alerta ntfy, beacon BLE `GatoRastreador_SOS`, retorno automático.
- Dashboard `radar_ble.py` (Streamlit) com estimativa de distância por RSSI (modelo log-distance).
- Documentação técnica (`docs/rastreador.md`) e evidências visuais.
- BOM e diagrama de hardware.

### Limitações conhecidas
- Protótipo de bancada (sem bateria, invólucro 3D, GPS).
- Alerta HTTP pode falhar na fuga (Wi-Fi indisponível).
- RSSI manual (sem Bluetooth no PC de bancada).
