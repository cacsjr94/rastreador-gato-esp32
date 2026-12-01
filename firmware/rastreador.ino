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
const char* ntfyServer       = "https://ntfy.sh/gato_rastreador_alerta_123";
const char* apSSID           = "GatoRastreador_Config";
const char* apPassword       = "12345678";
const char* bleDeviceName    = "GatoRastreador_SOS";

const int LIMIAR_FALHAS      = 3;          // Falhas consecutivas antes de confirmar fuga
const unsigned long INTERVALO_VERIFICACAO = 5000; // Intervalo de checagem (5s)
const unsigned long WIFI_PORTAL_TIMEOUT   = 180;   // Timeout do portal cativo (s)

// =====================================================================
// VARIÁVEIS GLOBAIS E OBJETOS
// =====================================================================
Preferences preferences;
BLEServer* pServer = nullptr;
BLEAdvertising* pAdvertising = nullptr;
bool bleInicializado = false;

int contadorFalhas = 0;
bool modoFugaAtivo = false;
bool alertaEnviado = false;
unsigned long ultimaVerificacao = 0;
int tentativasReconexao = 0;

// =====================================================================
// FUNÇÕES AUXILIARES
// =====================================================================

void inicializarBLE() {
  if (!bleInicializado) {
    BLEDevice::init(bleDeviceName);
    pServer = BLEDevice::createServer();
    pAdvertising = BLEDevice::getAdvertising();
    pAdvertising->setScanResponse(true);
    pAdvertising->setMinPreferred(0x06);
    pAdvertising->setMinPreferred(0x12);
    bleInicializado = true;
  }
}

void iniciarBeaconBLE() {
  if (!modoFugaAtivo) {
    Serial.println("[BLE] Iniciando beacon de busca aproximada...");
    if (!bleInicializado) inicializarBLE();
    BLEDevice::startAdvertising();
    modoFugaAtivo = true;
    Serial.println("[BLE] Beacon ativado ativamente no ar.");
  }
}

void pararBeaconBLE() {
  if (modoFugaAtivo) {
    Serial.println("[BLE] Retorno a zona segura. Encerrando beacon BLE...");
    if (pAdvertising) pAdvertising->stop();
    modoFugaAtivo = false;
    alertaEnviado = false;
  }
}

void enviarAlertaRemoto() {
  if (alertaEnviado) return;

  // Limitação conhecida: o alerta só é enviado se houver conectividade no momento
  // da fuga. Em cenários sem Wi-Fi, o envio falha (documentado nas limitações).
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

  // Inicializa BLE uma única vez (evita instabilidade no reinit)
  inicializarBLE();

  // Recupera contagem persistida na NVS
  contadorFalhas = lerFalhasNVS();
  Serial.printf("[NVS] Falhas anteriores recuperadas: %d\n", contadorFalhas);

  // Provisionamento Wi-Fi via Portal Cativo
  Serial.println("[WIFI] Conectando a rede Wi-Fi via WiFiManager...");
  WiFiManager wm;
  wm.setConfigPortalTimeout(WIFI_PORTAL_TIMEOUT);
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
      tentativasReconexao = 0;
      Serial.println("[ZONA SEGURA] Dispositivo dentro do alcance da rede Wi-Fi domestica.");
    } else {
      // Estado: PERDA DE SINAL / TOLERÂNCIA A FALHAS
      contadorFalhas++;
      salvarFalhasNVS(contadorFalhas);
      Serial.printf("[Alerta] Falha de conexao detectada! Contador consecutivo: %d/%d\n", contadorFalhas, LIMIAR_FALHAS);

      // Backoff simples de reconexão
      tentativasReconexao++;
      unsigned long espera = min(30000UL, (unsigned long)tentativasReconexao * 2000UL);
      WiFi.reconnect();
      delay(espera > 5000 ? 0 : 0); // não bloqueia o loop principal

      // Confirmação de Fuga ao atingir o limiar
      if (contadorFalhas >= LIMIAR_FALHAS) {
        enviarAlertaRemoto();
        iniciarBeaconBLE();
      }
    }
  }
}
