# AuraGrid

**Retrofit-first, privacy-by-design smart HVAC & lighting optimization for mid-size commercial buildings and high-usage residential rooms.**

AuraGrid replaces expensive wired BMS retrofits (typically ₹5–₹15 lakh+ per 1,000 m² floor) with low-cost ESP32-S3 micro-zone edge nodes that run autonomously offline, learn building thermal dynamics in real time, and integrate with grid demand-response programs via OpenADR 2.0b.

---

## Key Features

- **Privacy-Preserving Micro-Zone Sensing:** Non-imaging 8×8 multizone Time-of-Flight (ToF) IR array (~30–50 m² coverage) and PIR sensing deliver headcount-led control without cameras.
- **HVAC, IAQ & Lighting Optimization:** Combines 0–10 V / relay VFD control, enthalpy-aware demand-controlled ventilation (ASHRAE 62.1 + economizer override), shared SCD41 NDIR CO₂ monitoring, and hybrid CCR–PWM LED dimming (85% high-end trim).
- **Adaptive Comfort & Equipment Protection:** Keeps spaces within IMAC adaptive comfort bounds (24.5–28.5°C) while enforcing 10-second compressor protection delays.
- **Self-Learning Digital Twin & Fault Diagnostics:** Uses online 2×2 Recursive Least Squares (RLS, `λ_f = 0.995`) thermal RC estimation and CUSUM COP-drift detection to flag stuck dampers, open windows, and degrading AC efficiency early.
- **Grid-Ready Demand Response:** Built-in OpenADR 2.0b VEN gateway (mutual TLS 1.2) supports automated 5% / 10% / 15% peak micro-shedding tiers with urgency-based zone protection and staggered rebound.
- **Offline-First Resilience:** Local edge actuation continues uninterrupted during internet outages with zero mandatory cloud lock-in.

---

## Repository Structure

```text
AuraGrid/
├── backend.py            # FastAPI backend receiving telemetry & serving control state
├── dashboard.py          # Streamlit monitoring & analytics dashboard
├── openadr_gateway.py    # OpenADR 2.0b VEN client for automated peak micro-shedding
├── requirements.txt      # Python dependencies
├── .streamlit/           # Streamlit configuration
├── esp32/                # ESP32-S3 Zone 1 firmware (.ino)
└── hardware/
    └── mcad/             # 3D enclosure & mounting CAD exports (.stl)
