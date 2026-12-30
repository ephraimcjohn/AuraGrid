#include <Wire.h>
#include <VL53L0X.h>
#include <DHT.h>
#include <WiFi.h>
#include <HTTPClient.h>
#include <esp_wifi.h>
#include <math.h>

// -------------------- Wi-Fi & Server Config --------------
const char* WIFI_SSID  = "YOUR_WIFI_SSID";
const char* WIFI_PASS  = "YOUR_WIFI_PASSWORD";
const char* SERVER_URL = "http://111.11.11.1:8000/api/esp32/telemetry"; // Replace IP with device's IP (`ipconfig getifaddr en0`)

const unsigned long WIFI_TIMEOUT_MS  = 20000; // 20s connect attempt before Serial-only fallback
const unsigned long POST_INTERVAL_MS = 1000;  // Send telemetry every 1s when online

bool          wifiEnabled          = false;
int           lastHttpCode         = 0;
volatile int  lastDisconnectReason = -1;
unsigned long lastPostMs           = 0;
String        activeMode           = "AURAGRID"; // NORMAL | TRADITIONAL | AURAGRID

// -------------------- Pin Definitions --------------------
const int MODE_LED_R = 15;
const int MODE_LED_G = 2;
const int MODE_LED_B = 4;
const int PIR_PINS[3]     = {26, 13, 35}; // Z1: D26, Z2: D13, Z3: D35
const char* ZONE_NAMES[3] = {"Z1-DESK", "Z2-CENTER", "Z3-ENTRY"};

const int XSHUT_1   = 18;  // ToF 1 (Outer / Doorway Entry) -> D18
const int XSHUT_2   = 19;  // ToF 2 (Inner / Room Side)     -> D19

const int MQ135_PIN = 34;  // MQ-135 AO (via voltage divider) -> D34
const int DHT_PIN   = 27;  // DHT11 DATA -> D27
const int FAN_PIN   = 25;  // IRLZ44N Gate -> D25

const int LED_R     = 32;  // RGB LED Red   -> 220 ohm -> D32
const int LED_G     = 33;  // RGB LED Green -> 220 ohm -> D33
const int LED_B     = 14;  // RGB LED Blue  -> 220 ohm -> D14

#define DHTTYPE DHT11

// -------------------- Objects ----------------------------
VL53L0X tofOuter; // 0x30
VL53L0X tofInner; // 0x31
DHT dht(DHT_PIN, DHTTYPE);

// -------------------- Tuning Constants -------------------
int damperPct = 20; // 20% minimum fresh air
const uint16_t GATE_DIST_MM        = 250;   // Doorway beam break threshold (mm)
const unsigned long GATE_TIMEOUT   = 1500;  // Max ms to cross between ToF 1 & ToF 2
const unsigned long CLEAR_TIMEOUT  = 1000;  // Safety timeout to exit GATE_WAIT_CLEAR

const int   MQ_MODERATE_DELTA    = 200;
const int   MQ_POOR_DELTA        = 450;

// Smooth Fan Ramp Parameters
const int   FAN_OFF              = 0;
const int   FAN_MIN_SPIN         = 150;   // ~59% floor so 3010 fan spins reliably
const int   FAN_MAX              = 255;
const int   PEOPLE_FAN_WEIGHT    = 25;    // +25 PWM (~10% speed) per additional person

const int   MQ_FAN_START_DELTA   = 150;
const int   MQ_FAN_MAX_DELTA     = 450;
const float TEMP_FAN_START_C     = 29.0;
const float TEMP_FAN_MAX_C       = 35.0;

// High End Trim & Fade for RGB LED
const float HIGH_END_TRIM_PCT    = 85.0;
const int   MAX_TRIM_DUTY        = (int)(255 * (HIGH_END_TRIM_PCT / 100.0)); // 217
const float FADE_STEP_PCT        = 5.0;

// -------------------- Tracking & Telemetry State ---------
enum GateState { GATE_IDLE, GATE_ENTERING, GATE_EXITING, GATE_WAIT_CLEAR };
GateState           gateState         = GATE_IDLE;
unsigned long       gateStartMs       = 0;
uint16_t            distOuter_mm      = 0;
uint16_t            distInner_mm      = 0;
int                 headcount         = 0;

const int           DEBOUNCE_HITS     = 2;   // 2 consecutive 20ms hits (~40ms) for faster response
int                 outerHits         = 0;
int                 innerHits         = 0;
unsigned long       lastCountMs       = 0;
const unsigned long COUNT_COOLDOWN_MS = 250; // Ignore jitter right after a count

bool        pirRaw[3]       = {false, false, false};
float       zoneHeat[3]     = {0.0, 0.0, 0.0}; // 0..100, decays over ~10s
const char* trackedZone     = "NONE";
bool        occupied        = false;

float       lastTempC       = NAN;
float       lastHum         = NAN;
int         mqBaseline      = 0;
int         mqRaw           = 0;
int         mqDelta         = 0;
const char* iaqStatus       = "GOOD";
int         fanDuty         = 0;
const char* fanReason       = "IDLE";

float       lightPct        = 0.0;
float       currentLightPct = 0.0;
const char* driverMode      = "OFF";

unsigned long lastDhtRead        = 0;
unsigned long occupancyStartMs   = 0;
bool          wasOccupied        = false;
unsigned long lastTofTick        = 0;
unsigned long lastSensorTick     = 0;

const unsigned long DHT_INTERVAL_MS    = 2000;
const unsigned long FAN_START_DELAY_MS = 1000;
const unsigned long TOF_TICK_MS        = 20;   // Fast 50 Hz poll for doorway counting
const unsigned long SENSOR_TICK_MS     = 250;  // 4 Hz poll for PIR/MQ/Fan/LED/Serial

// -------------------- Helper Functions -------------------
float mqFiltered = -1.0;

int readMQ135Smoothed(int samples = 25) {
  long sum = 0;
  for (int i = 0; i < samples; i++) {
    sum += analogRead(MQ135_PIN);
    delayMicroseconds(200);
  }
  float avg = (float)sum / samples;

  if (mqFiltered < 0.0) mqFiltered = avg;
  else mqFiltered = (0.15f * avg) + (0.85f * mqFiltered); // Heavy smoothing

  return (int)mqFiltered;
}

void setModeIndicatorLed(const String& mode) {
  int r = 0, g = 0, b = 0;
  if (mode == "NORMAL") {
    r = 255; g = 0;   b = 0;   // Red
  } else if (mode == "TRADITIONAL") {
    r = 0;   g = 255; b = 0;   // Green
  } else {
    r = 0;   g = 0;   b = 255; // Blue (AuraGrid)
  }
  analogWrite(MODE_LED_R, r);
  analogWrite(MODE_LED_G, g);
  analogWrite(MODE_LED_B, b);
}

void setAuraLight(float requestedPct, int r, int g, int b) {
  float cap = (activeMode == "AURAGRID") ? HIGH_END_TRIM_PCT : 100.0;
  lightPct = constrain(requestedPct, 0.0, cap);

  if (lightPct >= 10.0)     driverMode = "CCR (10–100%)";
  else if (lightPct > 0.0)  driverMode = "PWM (<10%)";
  else                      driverMode = "OFF";

  float normalized = lightPct / 100.0;
  float perceptual = pow(normalized, 2.2);
  int scaleDuty = (int)(perceptual * 255); // Full 0–255 range when cap is 100%

  if (lightPct > 0.0 && scaleDuty < 3) scaleDuty = 3;

  analogWrite(LED_R, (r * scaleDuty) / 255);
  analogWrite(LED_G, (g * scaleDuty) / 255);
  analogWrite(LED_B, (b * scaleDuty) / 255);
}

const char* wifiStatusText(wl_status_t status) {
  switch (status) {
    case WL_IDLE_STATUS:     return "IDLE";
    case WL_NO_SSID_AVAIL:   return "NO_SSID_AVAIL (network not found)";
    case WL_CONNECT_FAILED:  return "CONNECT_FAILED (wrong password or WPA3)";
    case WL_CONNECTION_LOST: return "CONNECTION_LOST";
    case WL_DISCONNECTED:    return "DISCONNECTED";
    case WL_CONNECTED:       return "CONNECTED";
    default:                 return "UNKNOWN";
  }
}

const char* authModeText(wifi_auth_mode_t mode) {
  switch (mode) {
    case WIFI_AUTH_OPEN:            return "OPEN";
    case WIFI_AUTH_WEP:             return "WEP";
    case WIFI_AUTH_WPA_PSK:         return "WPA";
    case WIFI_AUTH_WPA2_PSK:        return "WPA2";
    case WIFI_AUTH_WPA_WPA2_PSK:    return "WPA/WPA2";
    case WIFI_AUTH_WPA2_ENTERPRISE: return "WPA2-ENT";
    case WIFI_AUTH_WPA3_PSK:        return "WPA3";
    case WIFI_AUTH_WPA2_WPA3_PSK:   return "WPA2/WPA3";
    default:                        return "OTHER";
  }
}

void connectWiFiWithFallback() {
  WiFi.onEvent([](WiFiEvent_t event, WiFiEventInfo_t info) {
    lastDisconnectReason = info.wifi_sta_disconnected.reason;
  }, ARDUINO_EVENT_WIFI_STA_DISCONNECTED);

  WiFi.mode(WIFI_STA);
  WiFi.disconnect(false, true);
  delay(200);

  Serial.println("Scanning 2.4 GHz networks...");
  int n = WiFi.scanNetworks();
  if (n <= 0) {
    Serial.println("  No 2.4 GHz networks found.");
  } else {
    for (int i = 0; i < n; i++) {
      Serial.print("  ["); Serial.print(i); Serial.print("] ");
      Serial.print(WiFi.SSID(i));
      Serial.print(" ("); Serial.print(WiFi.RSSI(i));
      Serial.print(" dBm, ch "); Serial.print(WiFi.channel(i));
      Serial.print(", "); Serial.print(authModeText(WiFi.encryptionType(i)));
      Serial.println(")");
    }
  }
  WiFi.scanDelete();

  lastDisconnectReason = -1;
  int prevReason = -1;
  Serial.print("Connecting to ["); Serial.print(WIFI_SSID);
  Serial.print("] ("); Serial.print(WIFI_TIMEOUT_MS / 1000);
  Serial.print("s timeout)");

  wifi_config_t conf = {};
  strncpy((char*)conf.sta.ssid, WIFI_SSID, sizeof(conf.sta.ssid) - 1);
  strncpy((char*)conf.sta.password, WIFI_PASS, sizeof(conf.sta.password) - 1);
  conf.sta.threshold.authmode = WIFI_AUTH_WPA2_PSK;
  conf.sta.pmf_cfg.capable = false;
  conf.sta.pmf_cfg.required = false;
  WiFi.setAutoReconnect(true);
  esp_wifi_set_config(WIFI_IF_STA, &conf);
  esp_wifi_connect();

  unsigned long startMs = millis();
  while (WiFi.status() != WL_CONNECTED && (millis() - startMs) < WIFI_TIMEOUT_MS) {
    if (lastDisconnectReason != prevReason) {
      prevReason = lastDisconnectReason;
      Serial.print(" [r:"); Serial.print(prevReason); Serial.print("]");
    }
    delay(250);
    Serial.print(".");
  }
  Serial.println();

  if (WiFi.status() == WL_CONNECTED) {
    wifiEnabled = true;
    WiFi.setSleep(false);
    Serial.print("Wi-Fi connected! IP: ");
    Serial.println(WiFi.localIP());
    Serial.print("Target server: ");
    Serial.println(SERVER_URL);
  } else {
    wifiEnabled = false;
    wl_status_t st = WiFi.status();
    Serial.print("Wi-Fi failed! Status: ");
    Serial.print((int)st);
    Serial.print(" - ");
    Serial.print(wifiStatusText(st));
    Serial.print(" | Reason code: ");
    Serial.println(lastDisconnectReason);
    WiFi.disconnect(true);
    WiFi.mode(WIFI_OFF);
    Serial.println("Reverting to Serial Monitor only.");
  }
}

void sendTelemetry() {
  if (!wifiEnabled) return;
  if (WiFi.status() != WL_CONNECTED) {
    lastHttpCode = -999;
    return;
  }

  HTTPClient http;
  http.setConnectTimeout(500);
  http.setTimeout(500);
  http.begin(SERVER_URL);
  http.addHeader("Content-Type", "application/json");

  String payload = "{";
  payload += "\"headcount\":" + String(headcount) + ",";
  payload += "\"zone_heat\":[" + String((int)zoneHeat[0]) + "," + String((int)zoneHeat[1]) + "," + String((int)zoneHeat[2]) + "],";
  payload += "\"tracked_zone\":\"" + String(trackedZone) + "\",";
  payload += "\"occupied\":" + String(occupied ? "true" : "false") + ",";
  payload += "\"temp_c\":" + String(isnan(lastTempC) ? 0.0 : lastTempC, 1) + ",";
  payload += "\"humidity\":" + String(isnan(lastHum) ? 0.0 : lastHum, 0) + ",";
  payload += "\"mq_raw\":" + String(mqRaw) + ",";
  payload += "\"iaq_status\":\"" + String(iaqStatus) + "\",";
  payload += "\"fan_pct\":" + String((fanDuty * 100) / 255) + ",";
  payload += "\"fan_reason\":\"" + String(fanReason) + "\",";
  payload += "\"light_pct\":" + String((int)lightPct) + ",";
  payload += "\"damper_pct\":" + String(damperPct);
  payload += "}";

  lastHttpCode = http.POST(payload);
  if (lastHttpCode == 200) {
    String resp = http.getString();
    resp.toUpperCase();
    if (resp.indexOf("NORMAL") >= 0)           activeMode = "NORMAL";
    else if (resp.indexOf("TRADITIONAL") >= 0) activeMode = "TRADITIONAL";
    else if (resp.indexOf("AURAGRID") >= 0)    activeMode = "AURAGRID";
  }
  http.end();
}

// Fast 20ms Dual-ToF Bidirectional People Counter with 2-sample debounce, cooldown & safe clear reset
void updateHeadcountGate(unsigned long now) {
  distOuter_mm = tofOuter.readRangeContinuousMillimeters();
  distInner_mm = tofInner.readRangeContinuousMillimeters();

  bool rawOuter = !tofOuter.timeoutOccurred() && distOuter_mm > 0 && distOuter_mm < GATE_DIST_MM;
  bool rawInner = !tofInner.timeoutOccurred() && distInner_mm > 0 && distInner_mm < GATE_DIST_MM;

  outerHits = rawOuter ? min(outerHits + 1, DEBOUNCE_HITS) : 0;
  innerHits = rawInner ? min(innerHits + 1, DEBOUNCE_HITS) : 0;

  bool outerHit = (outerHits >= DEBOUNCE_HITS);
  bool innerHit = (innerHits >= DEBOUNCE_HITS);

  switch (gateState) {
    case GATE_IDLE:
      if (now - lastCountMs < COUNT_COOLDOWN_MS) break;
      if (outerHit && !innerHit) {
        gateState = GATE_ENTERING;
        gateStartMs = now;
      } else if (innerHit && !outerHit) {
        gateState = GATE_EXITING;
        gateStartMs = now;
      }
      break;

    case GATE_ENTERING:
      if (innerHit) {
        headcount++;
        lastCountMs = now;
        Serial.printf(">> COUNT++ (%d) | Outer:%u Inner:%u\n", headcount, distOuter_mm, distInner_mm);
        gateState = GATE_WAIT_CLEAR;
        gateStartMs = now;
      } else if (now - gateStartMs > GATE_TIMEOUT) {
        outerHits = 0;
        innerHits = 0;
        gateState = GATE_IDLE;
      }
      break;

    case GATE_EXITING:
      if (outerHit) {
        if (headcount > 0) headcount--;
        lastCountMs = now;
        Serial.printf(">> COUNT-- (%d) | Outer:%u Inner:%u\n", headcount, distOuter_mm, distInner_mm);
        gateState = GATE_WAIT_CLEAR;
        gateStartMs = now;
      } else if (now - gateStartMs > GATE_TIMEOUT) {
        outerHits = 0;
        innerHits = 0;
        gateState = GATE_IDLE;
      }
      break;

    case GATE_WAIT_CLEAR:
      if ((!rawOuter && !rawInner) || (now - gateStartMs > CLEAR_TIMEOUT)) {
        outerHits = 0;
        innerHits = 0;
        gateState = GATE_IDLE;
      }
      break;
  }
}

void updateSensorsAndActuators(unsigned long now) {
  // 1. 3-PIR Zone Heat-Score & Person Tracking
  bool anyZoneActive = false;
  float maxHeat = 0.0;
  int hottestIdx = -1;

  for (int i = 0; i < 3; i++) {
    pirRaw[i] = (digitalRead(PIR_PINS[i]) == HIGH);
    if (pirRaw[i]) {
      zoneHeat[i] = 100.0;
    } else {
      zoneHeat[i] = max(0.0f, zoneHeat[i] - 2.5f); // 100 -> 0 in 10s
    }
    if (zoneHeat[i] > 0.0) anyZoneActive = true;
    if (zoneHeat[i] > maxHeat) {
      maxHeat = zoneHeat[i];
      hottestIdx = i;
    }
  }
  trackedZone = (hottestIdx >= 0) ? ZONE_NAMES[hottestIdx] : "NONE";

  occupied = (headcount > 0) || anyZoneActive;

  if (occupied && !wasOccupied) {
    occupancyStartMs = now;
  }
  wasOccupied = occupied;
  bool fanDelayElapsed = occupied && (now - occupancyStartMs >= FAN_START_DELAY_MS);

  // 2. MQ-135 smoothed reading & air quality status (non-blocking)
  mqRaw = readMQ135Smoothed(5);
  mqDelta = mqRaw - mqBaseline;

  if (mqDelta >= MQ_POOR_DELTA)          iaqStatus = "POOR";
  else if (mqDelta >= MQ_MODERATE_DELTA) iaqStatus = "MODERATE";
  else                                   iaqStatus = "GOOD";

  // 3. DHT11 non-blocking read (every 2 seconds)
  if (now - lastDhtRead >= DHT_INTERVAL_MS || lastDhtRead == 0) {
    lastDhtRead = now;
    float t = dht.readTemperature();
    float h = dht.readHumidity();
    if (!isnan(t) && !isnan(h)) {
      lastTempC = t;
      lastHum = h;
    }
  }

  // 4. Fan PWM Control (Mode-Aware: NORMAL | TRADITIONAL | AURAGRID)
  if (activeMode == "NORMAL") {
    fanDuty = FAN_MAX;
    fanReason = "NORM";
  } else if (activeMode == "TRADITIONAL") {
    fanDuty = occupied ? FAN_MAX : FAN_OFF;
    fanReason = occupied ? "TRAD-ON" : "IDLE";
  } else {
    int mqFanDuty = FAN_OFF;
    if (mqDelta >= MQ_FAN_START_DELTA) {
      mqFanDuty = map(mqDelta, MQ_FAN_START_DELTA, MQ_FAN_MAX_DELTA, FAN_MIN_SPIN, FAN_MAX);
      mqFanDuty = constrain(mqFanDuty, FAN_MIN_SPIN, FAN_MAX);
    }

    int peopleFanDuty = FAN_OFF;
    if (fanDelayElapsed && headcount > 0) {
      peopleFanDuty = FAN_MIN_SPIN + (headcount - 1) * PEOPLE_FAN_WEIGHT;
      peopleFanDuty = constrain(peopleFanDuty, FAN_MIN_SPIN, FAN_MAX);
    }

    int tempFanDuty = FAN_OFF;
    if (fanDelayElapsed && !isnan(lastTempC) && lastTempC >= TEMP_FAN_START_C) {
      float tFrac = (lastTempC - TEMP_FAN_START_C) / (TEMP_FAN_MAX_C - TEMP_FAN_START_C);
      tFrac = constrain(tFrac, 0.0, 1.0);
      tempFanDuty = FAN_MIN_SPIN + (int)(tFrac * (FAN_MAX - FAN_MIN_SPIN));
    }

    if (mqFanDuty == FAN_OFF && tempFanDuty == FAN_OFF && peopleFanDuty == FAN_OFF) {
      fanDuty = FAN_OFF;
      fanReason = (occupied && (headcount > 0 || (!isnan(lastTempC) && lastTempC >= TEMP_FAN_START_C))) ? "WAIT" : "IDLE";
    } else if (mqFanDuty >= tempFanDuty && mqFanDuty >= peopleFanDuty) {
      fanDuty = mqFanDuty;
      fanReason = "GAS";
    } else if (tempFanDuty >= peopleFanDuty) {
      fanDuty = tempFanDuty;
      fanReason = "TEMP";
    } else {
      fanDuty = peopleFanDuty;
      fanReason = "OCC";
    }
  }
  analogWrite(FAN_PIN, fanDuty);

  // Virtual Damper Position (Mode-Aware)
  if (activeMode == "NORMAL") {
    damperPct = 100;
  } else if (activeMode == "TRADITIONAL") {
    damperPct = occupied ? 100 : 20;
  } else {
    int occDamper = occupied ? constrain(40 + headcount * 12, 40, 100) : 20;
    int iaqDamper = (mqDelta >= MQ_MODERATE_DELTA) ? map(constrain(mqDelta, MQ_MODERATE_DELTA, MQ_POOR_DELTA), MQ_MODERATE_DELTA, MQ_POOR_DELTA, 65, 100) : 20;
    damperPct = max(occDamper, iaqDamper);
  }

  // 5. RGB LED & Mode Indicator LED Control
  setModeIndicatorLed(activeMode);

  float targetPct = 5.0;
  int targetR = 255, targetG = 180, targetB = 100;

  if (activeMode == "NORMAL") {
    targetPct = 100;
    targetR = 255; targetG = 255; targetB = 255;
  } else if (activeMode == "TRADITIONAL") {
    targetPct = occupied ? 100.0 : 0.0;
    targetR = 255; targetG = 255; targetB = 255;
  } else {
    if (!occupied) {
      targetPct = 5.0;    targetR = 255; targetG = 180; targetB = 100;
    } else if (mqDelta >= MQ_POOR_DELTA) {
      targetPct = 85.0;   targetR = 255; targetG = 0;   targetB = 0;
    } else if (mqDelta >= MQ_MODERATE_DELTA) {
      targetPct = 50.0;   targetR = 255; targetG = 140; targetB = 0;
    } else {
      targetPct = 85.0;   targetR = 255; targetG = 255; targetB = 255;
    }
  }

  if (currentLightPct < targetPct) {
    currentLightPct = min(currentLightPct + FADE_STEP_PCT, targetPct);
  } else if (currentLightPct > targetPct) {
    currentLightPct = max(currentLightPct - FADE_STEP_PCT, targetPct);
  }
  setAuraLight(currentLightPct, targetR, targetG, targetB);

  // 6. Serial Monitor Telemetry Output (115200 baud)
  Serial.print("ToF[");
  Serial.print(distOuter_mm);
  Serial.print(",");
  Serial.print(distInner_mm);
  Serial.print("] | Count: ");
  Serial.print(headcount);

  Serial.print(" | Zones[");
  Serial.print((int)zoneHeat[0]); Serial.print(",");
  Serial.print((int)zoneHeat[1]); Serial.print(",");
  Serial.print((int)zoneHeat[2]);
  Serial.print("] Pos: ");
  Serial.print(trackedZone);

  Serial.print(" | Occ: ");
  Serial.print(occupied ? "YES" : "NO");

  Serial.print(" | T:");
  if (isnan(lastTempC)) Serial.print("--");
  else Serial.print(lastTempC, 1);
  Serial.print("C H:");
  if (isnan(lastHum)) Serial.print("--");
  else Serial.print(lastHum, 0);

  Serial.print("% | MQ:");
  Serial.print(mqRaw);
  Serial.print("(");
  Serial.print(iaqStatus);

  Serial.print(") | Fan:");
  Serial.print((fanDuty * 100) / 255);
  Serial.print("%[");
  Serial.print(fanReason);

  Serial.print("] | Light:");
  Serial.print(lightPct, 0);
  Serial.print("% | Damper:");
  Serial.print(damperPct);
  Serial.print("% | Strat:");
  Serial.print(activeMode);
  Serial.print(" | Mode:");
  if (!wifiEnabled) {
    Serial.println("SERIAL");
  } else if (lastHttpCode == -999) {
    Serial.println("WIFI(LOST)");
  } else if (lastHttpCode == 0) {
    Serial.println("WIFI(WAIT)");
  } else {
    Serial.print("WIFI(");
    Serial.print(lastHttpCode);
    Serial.println(")");
  }
}

// -------------------- Setup & Loop -----------------------
void setup() {
  Serial.begin(115200);
  delay(500);

  for (int i = 0; i < 3; i++) {
    pinMode(PIR_PINS[i], INPUT);
  }
  pinMode(MQ135_PIN, INPUT);
  pinMode(FAN_PIN, OUTPUT);
  analogWrite(FAN_PIN, FAN_OFF);

  pinMode(LED_R, OUTPUT);
  pinMode(LED_G, OUTPUT);
  pinMode(LED_B, OUTPUT);
  setAuraLight(0.0, 0, 0, 0);

  pinMode(MODE_LED_R, OUTPUT);
  pinMode(MODE_LED_G, OUTPUT);
  pinMode(MODE_LED_B, OUTPUT);
  setModeIndicatorLed(activeMode);

  dht.begin();

  // Initialize Dual VL53L0X via XSHUT (D18 & D19)
  Wire.begin(21, 22);
  pinMode(XSHUT_1, OUTPUT);
  pinMode(XSHUT_2, OUTPUT);

  digitalWrite(XSHUT_1, LOW);
  digitalWrite(XSHUT_2, LOW);
  delay(20);

  // Wake ToF 1 (Outer) -> 0x30
  digitalWrite(XSHUT_1, HIGH);
  delay(20);
  tofOuter.setTimeout(500);
  if (!tofOuter.init()) {
    Serial.println("Failed to detect ToF 1 (Outer, D18)!");
    while (1) delay(100);
  }
  tofOuter.setAddress(0x30);
  tofOuter.startContinuous();

  // Wake ToF 2 (Inner) -> 0x31
  digitalWrite(XSHUT_2, HIGH);
  delay(20);
  tofInner.setTimeout(500);
  if (!tofInner.init()) {
    Serial.println("Failed to detect ToF 2 (Inner, D19)!");
    while (1) delay(100);
  }
  tofInner.setAddress(0x31);
  tofInner.startContinuous();

  connectWiFiWithFallback();

  Serial.println("Calibrating MQ-135 baseline...");
  long calSum = 0;
  for (int i = 0; i < 20; i++) {
    calSum += readMQ135Smoothed(5);
    delay(50);
  }
  mqBaseline = (int)(calSum / 20);
  Serial.print("AuraGrid ready! MQ-135 Baseline: ");
  Serial.println(mqBaseline);
}

void loop() {
  unsigned long now = millis();

  if (now - lastTofTick >= TOF_TICK_MS) {
    lastTofTick = now;
    updateHeadcountGate(now);
  }

  if (now - lastSensorTick >= SENSOR_TICK_MS) {
    lastSensorTick = now;
    updateSensorsAndActuators(now);
  }

  if (wifiEnabled && (now - lastPostMs >= POST_INTERVAL_MS)) {
    lastPostMs = now;
    sendTelemetry();
  }
}
