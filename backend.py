from typing import Optional, List
from fastapi import FastAPI
from pydantic import BaseModel
from datetime import datetime
import random

app = FastAPI(title="AuraGrid Backend & Thermal/Grid Simulator")

# -------------------- Tariff, Climate & Connection Constants --------------------
TARIFF_NORMAL_INR = 10.50   # Standard Indian commercial tariff (₹/kWh)
TARIFF_PEAK_INR   = 14.50   # Time-of-Day peak tariff during OpenADR event (₹/kWh)
HOURS_PER_DAY     = 12.0    # Commercial operating hours/day
DAYS_PER_MONTH    = 26.0    # Commercial working days/month
DEMO_SPEED        = 1.0     # 1.0 = real time; increase (e.g., 10.0 or 30.0) for faster demo counters
ESP32_TIMEOUT_S   = 15.0    # Marks Zone 1 "stale" if no new packet arrives within 15 s

CLIMATE_PROFILES = {
    "Warm-Humid": {"ambient_c": 34.0, "rh": 75, "imac_min": 24.5, "imac_max": 28.5, "ashrae_max": 27.0},
    "Composite":  {"ambient_c": 38.0, "rh": 45, "imac_min": 24.0, "imac_max": 28.0, "ashrae_max": 26.5},
    "Hot-Dry":    {"ambient_c": 42.0, "rh": 25, "imac_min": 23.5, "imac_max": 27.5, "ashrae_max": 26.0},
}

# -------------------- Global Simulation State --------------------
state = {
    "mode": "AuraGrid",  # "Normal" | "Traditional" | "AuraGrid"
    "climate": "Warm-Humid",
    "dr_event_active": False,
    "fault_refrigerant_leak": False,
    "cumulative_kwh_used": 0.0,
    "cumulative_kwh_saved": 0.0,
    "cumulative_inr_used": 0.0,
    "cumulative_inr_saved": 0.0,
    "last_tick": datetime.now(),
    "physical_zone": {
        "name": "Zone 1 — Lab (Waiting for ESP32)",
        "connected": False,
        "headcount": None,
        "occupied": None,
        "zone_heat": [0, 0, 0],
        "tracked_zone": "NONE",
        "temp_c": None,
        "humidity": None,
        "co2_ppm": None,
        "mq_raw": None,
        "fan_pct": None,
        "led_dim_pct": None,
        "damper_pct": None,
        "last_seen": None,
    },
}

class ESP32Telemetry(BaseModel):
    headcount: Optional[int] = None
    temp_c: Optional[float] = None
    humidity: Optional[float] = None
    co2_ppm: Optional[int] = None
    fan_pct: Optional[int] = None
    led_dim_pct: Optional[int] = None
    damper_pct: Optional[int] = None
    mq_raw: Optional[int] = None
    light_pct: Optional[int] = None
    occupied: Optional[bool] = None
    zone_heat: Optional[List[int]] = None
    tracked_zone: Optional[str] = None

def get_esp32_status():
    """Return ('waiting' | 'live' | 'stale', seconds_since_last_seen | None)."""
    last_seen_iso = state["physical_zone"].get("last_seen")
    if not last_seen_iso:
        return "waiting", None
    age_s = max(0.0, (datetime.now() - datetime.fromisoformat(last_seen_iso)).total_seconds())
    return ("live" if age_s <= ESP32_TIMEOUT_S else "stale"), round(age_s, 1)

# -------------------- 1. Thermal Forecasting Engine --------------------
def forecast_temperature(t_start: float, headcount: int, climate_key: str, dr_active: bool, steps: int = 12):
    prof = CLIMATE_PROFILES[climate_key]
    t_amb = prof["ambient_c"]
    r_th, c_th, dt = 0.008, 450000.0, 300.0

    q_occ = headcount * 110.0
    q_hvac_base = 2200.0 if t_start > prof["imac_min"] else 600.0

    # AuraGrid modulates cooling toward comfort midpoint (or relaxes inside IMAC during DR)
    t_target = (prof["imac_max"] - 0.5) if dr_active else ((prof["imac_min"] + prof["imac_max"]) / 2.0)
    hvac_cap_aura = 2200.0 * (0.85 if dr_active else 1.0)

    t_base, t_aura = t_start, t_start
    timeline, base_curve, aura_curve = [], [], []

    for step in range(steps):
        timeline.append(f"+{step * 5}m")
        base_curve.append(round(t_base, 2))
        aura_curve.append(round(t_aura, 2))

        q_eq = (t_amb - t_target) / r_th + q_occ
        q_hvac_aura = min(hvac_cap_aura, max(0.0, q_eq + (t_aura - t_target) * 350.0))

        t_base += ((t_amb - t_base) / r_th + q_occ - q_hvac_base) * (dt / c_th)
        t_aura += ((t_amb - t_aura) / r_th + q_occ - q_hvac_aura) * (dt / c_th)

    return {
        "timeline": timeline,
        "baseline_temp_c": base_curve,
        "auragrid_temp_c": aura_curve,
        "imac_upper": prof["imac_max"],
        "imac_lower": prof["imac_min"],
        "ashrae_upper": prof["ashrae_max"],
    }

# -------------------- 2. Multi-Zone 3-Mode Simulator --------------------
def compute_zones(esp32_status: str):
    pz = state["physical_zone"]
    dr_mult = 0.88 if state["dr_event_active"] else 1.0
    cop_penalty = 1.45 if state["fault_refrigerant_leak"] else 1.0
    mode = state["mode"]

    virtual_specs = [
        ("Zone 2 — Conference Room", 6,  25.9, 54, 780, 72, 75, 55),
        ("Zone 3 — Open Office",     14, 26.4, 52, 820, 80, 80, 65),
        ("Zone 4 — Corridor/Lobby",  0,  27.8, 60, 460, 0,  5,  20),
    ]

    zones = []

    def build_zone(
        name, hc, tc, rh, co2, fan, led, damp, h_base, l_base,
        apply_fault=False, occupied_override=None, mq_raw=None,
        zone_heat=None, tracked_zone="NONE", connected=True, source_status="simulated",
    ):
        fault_mult = cop_penalty if apply_fault else 1.0
        hc_math = hc if hc is not None else 0
        led_math = led if led is not None else 0
        occupied = (hc_math > 0) if occupied_override is None else bool(occupied_override or hc_math > 0)

        # Mode 1: Normal (Blind — always 100%)
        h_norm = h_base * fault_mult
        l_norm = l_base

        # Mode 2: Traditional Automation (Binary on/off by occupancy, no dimming, no DR)
        h_trad = (h_base * 0.96 if occupied else h_base * 0.20) * fault_mult
        l_trad = l_base * (1.0 if occupied else 0.0)

        # Mode 3: AuraGrid (Adaptive PWM + High-End Trim + 5% standby + OpenADR micro-shed)
        h_aura = (h_base * 0.78 * dr_mult if occupied else h_base * 0.05) * fault_mult
        l_aura = l_base * ((led_math / 100.0) * (0.85 if state["dr_event_active"] else 1.0) if occupied else 0.05)

        # Active power based on selected mode
        if mode == "Normal":
            h_act, l_act = h_norm, l_norm
            disp_fan, disp_led = 100, 100
        elif mode == "Traditional":
            h_act, l_act = h_trad, l_trad
            disp_fan = 100 if occupied else 0
            disp_led = 100 if occupied else 0
        else:
            h_act, l_act = h_aura, l_aura
            disp_fan = ((int(fan * dr_mult) if occupied else 0) if fan is not None else None)
            disp_led = ((int(led * (0.85 if state["dr_event_active"] else 1.0)) if occupied else 5) if led is not None else None)

        return {
            "name": name,
            "connected": connected,
            "source_status": source_status,
            "headcount": hc, "temp_c": tc, "humidity": rh,
            "co2_ppm": None if mq_raw is not None else co2,
            "mq_raw": mq_raw,
            "zone_heat": zone_heat if zone_heat is not None else [0, 0, 0],
            "tracked_zone": tracked_zone,
            "fan_pct": disp_fan, "led_dim_pct": disp_led, "damper_pct": damp,
            "hvac_norm_kw": round(h_norm, 2), "light_norm_kw": round(l_norm, 2),
            "hvac_trad_kw": round(h_trad, 2), "light_trad_kw": round(l_trad, 2),
            "hvac_aura_kw": round(h_aura, 2), "light_aura_kw": round(l_aura, 2),
            "hvac_active_kw": round(h_act, 2), "light_active_kw": round(l_act, 2),
        }

    # Physical Zone: keep blank & 0.0 kW until real ESP32 telemetry arrives
    if not pz["connected"]:
        zones.append({
            "name": "Zone 1 — Lab (Waiting for ESP32)",
            "connected": False,
            "source_status": "waiting",
            "headcount": None, "temp_c": None, "humidity": None,
            "co2_ppm": None, "mq_raw": None,
            "zone_heat": [0, 0, 0],
            "tracked_zone": "NONE",
            "fan_pct": None, "led_dim_pct": None, "damper_pct": None,
            "hvac_norm_kw": 0.0, "light_norm_kw": 0.0,
            "hvac_trad_kw": 0.0, "light_trad_kw": 0.0,
            "hvac_aura_kw": 0.0, "light_aura_kw": 0.0,
            "hvac_active_kw": 0.0, "light_active_kw": 0.0,
        })
    else:
        z1_label = "Zone 1 — Lab (ESP32 Live)" if esp32_status == "live" else "Zone 1 — Lab (ESP32 Idle)"
        zones.append(build_zone(
            z1_label, pz["headcount"], pz["temp_c"], pz["humidity"],
            pz["co2_ppm"], pz["fan_pct"], pz["led_dim_pct"], pz["damper_pct"],
            h_base=2.4, l_base=0.6, apply_fault=True,
            occupied_override=pz.get("occupied"),
            mq_raw=pz.get("mq_raw"),
            zone_heat=pz.get("zone_heat", [0, 0, 0]),
            tracked_zone=pz.get("tracked_zone", "NONE"),
            connected=True,
            source_status=esp32_status,
        ))

    # Virtual Zones (always simulated rated-load profiles)
    for name, hc, tc, rh, co2, fan, led, damp in virtual_specs:
        jitter = random.uniform(-0.15, 0.15)
        zones.append(build_zone(
            name, hc, round(tc + jitter, 1), rh, co2 + random.randint(-15, 15),
            fan, led, damp, h_base=2.8 + hc * 0.12, l_base=0.8,
            connected=True, source_status="simulated",
        ))

    return zones

# -------------------- 3. Fault Diagnostics --------------------
def run_fault_diagnostics(zones, tariff):
    alerts = []
    if state["fault_refrigerant_leak"]:
        wasted_kwh_day = 1.08 * 10.0
        alerts.append({
            "zone": "Zone 1 — Lab (Simulated Fault)",
            "fault": "Refrigerant Leak / COP Drop (3.2 → 2.1)",
            "severity": "CRITICAL",
            "wasted_kwh_day": round(wasted_kwh_day, 2),
            "loss_inr_day": round(wasted_kwh_day * tariff, 2),
            "action": "Inspect evaporator superheat & recharge refrigerant",
        })

    for z in zones:
        damper_pct = z.get("damper_pct")
        if damper_pct is None or damper_pct >= 60:
            continue
        mq_raw = z.get("mq_raw")
        co2_ppm = z.get("co2_ppm")
        if mq_raw is None and co2_ppm is not None and co2_ppm > 750:
            wasted_kwh_day = 2.4
            alerts.append({
                "zone": z["name"],
                "fault": f"Sub-optimal Damper ({damper_pct}%) vs CO₂ ({co2_ppm} ppm)",
                "severity": "WARNING",
                "wasted_kwh_day": wasted_kwh_day,
                "loss_inr_day": round(wasted_kwh_day * tariff, 2),
                "action": "Increase fresh-air damper modulation to 70%",
            })
        elif mq_raw is not None and mq_raw >= 450:
            wasted_kwh_day = 2.4
            alerts.append({
                "zone": z["name"],
                "fault": f"Elevated MQ-135 ({mq_raw} raw) with Damper ({damper_pct}%)",
                "severity": "WARNING",
                "wasted_kwh_day": wasted_kwh_day,
                "loss_inr_day": round(wasted_kwh_day * tariff, 2),
                "action": "Increase ventilation fan & fresh-air damper",
            })

    alerts.sort(key=lambda x: x["loss_inr_day"], reverse=True)
    return alerts

# -------------------- API Endpoints --------------------
@app.post("/api/esp32/telemetry")
def ingest_esp32(data: ESP32Telemetry):
    payload = data.model_dump(exclude_unset=True, exclude_none=True)
    if data.mq_raw is not None:
        payload["mq_raw"] = data.mq_raw
    elif "co2_ppm" in data.model_fields_set and data.co2_ppm is not None:
        payload["mq_raw"] = None
    if data.light_pct is not None:
        payload["led_dim_pct"] = data.light_pct
    if data.zone_heat is not None:
        cleaned = [max(0, min(100, int(v))) for v in data.zone_heat[:3]]
        while len(cleaned) < 3:
            cleaned.append(0)
        payload["zone_heat"] = cleaned

    payload["connected"] = True
    payload["name"] = "Zone 1 — Lab (ESP32 Live)"
    payload["last_seen"] = datetime.now().isoformat()
    state["physical_zone"].update(payload)

    return {
        "status": "ok",
        "override": {
            "mode": state["mode"],  # "Normal", "Traditional", or "AuraGrid"
            "dr_event_active": state["dr_event_active"],
            "max_led_pct": 70 if (state["mode"] == "AuraGrid" and state["dr_event_active"]) else (85 if state["mode"] == "AuraGrid" else 100),
            "fan_cap_pct": 75 if (state["mode"] == "AuraGrid" and state["dr_event_active"]) else 100,
        },
    }

@app.post("/api/control/mode/{mode}")
def set_mode(mode: str):
    if mode in ("Normal", "Traditional", "AuraGrid"):
        state["mode"] = mode
    return {"mode": state["mode"]}

@app.post("/api/control/climate/{profile}")
def set_climate(profile: str):
    if profile in CLIMATE_PROFILES:
        state["climate"] = profile
    return {"climate": state["climate"]}

@app.post("/api/control/dr_event/{active}")
def trigger_dr_event(active: bool):
    state["dr_event_active"] = active
    return {"dr_event_active": state["dr_event_active"]}

@app.post("/api/control/fault/{active}")
def trigger_fault(active: bool):
    state["fault_refrigerant_leak"] = active
    return {"fault_refrigerant_leak": state["fault_refrigerant_leak"]}

@app.post("/api/control/reset_session")
def reset_session():
    state["cumulative_kwh_used"] = 0.0
    state["cumulative_kwh_saved"] = 0.0
    state["cumulative_inr_used"] = 0.0
    state["cumulative_inr_saved"] = 0.0
    state["last_tick"] = datetime.now()
    return {"status": "reset"}

@app.get("/api/dashboard")
def get_dashboard_data():
    tariff = TARIFF_PEAK_INR if state["dr_event_active"] else TARIFF_NORMAL_INR
    esp32_status, last_seen_s = get_esp32_status()
    zones = compute_zones(esp32_status)

    # Totals across active modeled zones (Z2–Z4 while waiting; Z1–Z4 once ESP32 reports)
    norm_hvac = sum(z["hvac_norm_kw"] for z in zones)
    norm_light = sum(z["light_norm_kw"] for z in zones)
    norm_kw = norm_hvac + norm_light

    trad_kw = sum(z["hvac_trad_kw"] + z["light_trad_kw"] for z in zones)
    aura_kw = sum(z["hvac_aura_kw"] + z["light_aura_kw"] for z in zones)

    act_hvac = sum(z["hvac_active_kw"] for z in zones)
    act_light = sum(z["light_active_kw"] for z in zones)
    act_kw = act_hvac + act_light

    # Increment cumulative counters using real elapsed time (clamped to 60s across idle/sleep gaps)
    now = datetime.now()
    elapsed_s = max(0.0, (now - state["last_tick"]).total_seconds())
    state["last_tick"] = now
    dt_hr = (min(elapsed_s, 60.0) / 3600.0) * DEMO_SPEED

    saved_kw = max(0.0, norm_kw - act_kw)
    state["cumulative_kwh_used"] += act_kw * dt_hr
    state["cumulative_kwh_saved"] += saved_kw * dt_hr
    state["cumulative_inr_used"] += act_kw * dt_hr * tariff
    state["cumulative_inr_saved"] += saved_kw * dt_hr * tariff

    def calc_finance(mode_name, kw):
        inr_hr = kw * tariff
        inr_day = inr_hr * HOURS_PER_DAY
        inr_month = inr_day * DAYS_PER_MONTH
        norm_day = norm_kw * tariff * HOURS_PER_DAY
        norm_month = norm_day * DAYS_PER_MONTH
        return {
            "mode": mode_name,
            "power_kw": round(kw, 2),
            "cost_inr_hr": round(inr_hr, 2),
            "cost_inr_day": round(inr_day, 2),
            "cost_inr_month": round(inr_month, 2),
            "saved_inr_day": round(max(0.0, norm_day - inr_day), 2),
            "saved_inr_month": round(max(0.0, norm_month - inr_month), 2),
            "savings_pct": round((1 - kw / norm_kw) * 100, 1) if norm_kw > 0 else 0.0,
        }

    finance_comparison = [
        calc_finance("Normal", norm_kw),
        calc_finance("Traditional", trad_kw),
        calc_finance("AuraGrid", aura_kw),
    ]
    active_fin = next(f for f in finance_comparison if f["mode"] == state["mode"])

    pz = state["physical_zone"]
    forecast = (
        forecast_temperature(
            pz["temp_c"],
            pz["headcount"] or 0,
            state["climate"],
            state["dr_event_active"],
        )
        if (pz["connected"] and pz.get("temp_c") is not None)
        else None
    )

    return {
        "mode": state["mode"],
        "tariff_inr": tariff,
        "climate": state["climate"],
        "climate_info": CLIMATE_PROFILES[state["climate"]],
        "dr_event_active": state["dr_event_active"],
        "fault_refrigerant_leak": state["fault_refrigerant_leak"],
        "esp32_status": esp32_status,
        "esp32_last_seen_s": last_seen_s,
        "zones": zones,
        "finance_comparison": finance_comparison,
        "summary": {
            "hvac_reduction_pct": round((1 - act_hvac / norm_hvac) * 100, 1) if norm_hvac > 0 else 0.0,
            "light_reduction_pct": round((1 - act_light / norm_light) * 100, 1) if norm_light > 0 else 0.0,
            "peak_shed_pct": 12.0 if (state["mode"] == "AuraGrid" and state["dr_event_active"]) else 0.0,
            "active_cost_inr_hr": active_fin["cost_inr_hr"],
            "active_saved_inr_day": active_fin["saved_inr_day"],
            "active_saved_inr_month": active_fin["saved_inr_month"],
            "cumulative_inr_used": round(state["cumulative_inr_used"], 2),
            "cumulative_inr_saved": round(state["cumulative_inr_saved"], 2),
            "cumulative_kwh_saved": round(state["cumulative_kwh_saved"], 2),
        },
        "forecast": forecast,
        "alerts": run_fault_diagnostics(zones, tariff),
    }