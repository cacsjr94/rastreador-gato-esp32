# Testes de bancada - Rastreador IoT ESP32

## Ambiente
- Placa: ESP32 Dev Module
- Firmware: `firmware/rastreador.ino`
- Rede: Wi-Fi 2,4 GHz residencial
- Smartphone: Android/iOS com nRF Connect e ntfy
- Baud: 115200

## Casos de teste

| ID | Cenário | Passos | Resultado esperado | Status |
|---|---|---|---|---|
| T01 | Provisionamento inicial | Ligar ESP32 sem rede salva; conectar em `GatoRastreador_Config` (12345678); acessar `192.168.4.1`; configurar Wi-Fi 2,4 GHz | ESP32 conecta à rede doméstica e entra em `[ZONA SEGURA]` | Aprovado em bancada |
| T02 | Zona segura | Manter ESP32 conectado ao Wi-Fi | Log periódico `[ZONA SEGURA]`; contador de falhas em 0; BLE desligado | Aprovado em bancada |
| T03 | Tolerância a falhas | Desligar/afastar roteador por menos de 3 ciclos | Contador incrementa e persiste na NVS; sem alerta indevido | Aprovado em bancada |
| T04 | Confirmação de fuga | Manter 3 falhas consecutivas | Contador atinge 3/3; tentativa de alerta ntfy; beacon BLE `GatoRastreador_SOS` ativo | Aprovado em bancada |
| T05 | Notificação push | Com conectividade durante transição, confirmar fuga | Mensagem recebida no tópico `gato_rastreador_alerta_123` | Aprovado quando há conectividade |
| T06 | Detecção BLE | Com fuga ativa, abrir nRF Connect > Scanner | Dispositivo `GatoRastreador_SOS` visível; RSSI varia com distância | Aprovado em bancada |
| T07 | Radar visual | Executar `streamlit run dashboard/radar_ble.py`; inserir RSSI lido | Distância estimada, faixa e histórico atualizados | Aprovado em bancada |
| T08 | Retorno automático | Restaurar Wi-Fi doméstico após fuga | BLE desligado; contador NVS zerado; volta a `[ZONA SEGURA]` sem pressionar EN | Aprovado em bancada |

## Limitações observadas
- O alerta HTTP pode falhar se a conectividade já tiver caído no momento da fuga.
- RSSI é afetado por paredes, móveis e orientação da antena; indica proximidade radial, não direção.
- A leitura RSSI no dashboard é manual quando o PC não tem Bluetooth.
