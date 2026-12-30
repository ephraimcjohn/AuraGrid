import html
import math
import os
import time
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="AuraGrid Control Center",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

# -------------------- Dual Theme Definitions (Dark = Present, Light = Old Look) --------------------
THEMES = {
    "dark": {
        "color_scheme": "dark",
        "base_bg": "#2B3040",
        "app_bg": "linear-gradient(180deg, #2B3040 0%, #272C3D 52%, #232736 100%)",
        "ink": "#F5F7FC",
        "ink_alt": "#F2F5FC",
        "body": "#C3CBD9",
        "muted": "#9BA6BD",
        "label": "#A8B3C9",
        "sensor_lbl": "#B4BFD4",
        "header_bg": "#2B3040",
        "header_border": "rgba(214, 224, 245, 0.10)",
        "header_ink": "#EEF2FA",
        "header_hover": "rgba(214, 224, 245, 0.12)",
        "sidebar_bg": "linear-gradient(180deg, #2B3040 0px, #2B3040 56px, #252A3A 56px, #252A3A 100%)",
        "sidebar_border": "rgba(214, 224, 245, 0.10)",
        "sidebar_cap_ink": "#EEF2FA",
        "sidebar_text": "#E2E8F5",
        "card_bg": "#343A4F",
        "card_solid": "#343A4F",
        "card_border": "rgba(214, 224, 245, 0.13)",
        "card_shadow": "0 12px 30px -12px rgba(12, 15, 24, 0.55), 0 2px 6px -2px rgba(12, 15, 24, 0.28)",
        "small_shadow": "0 6px 18px -8px rgba(12, 15, 24, 0.48)",
        "hero_bg": (
            "radial-gradient(circle at 88% 18%, rgba(169, 205, 250, 0.18) 0%, transparent 45%),"
            "radial-gradient(circle at 72% 86%, rgba(169, 223, 198, 0.15) 0%, transparent 44%),"
            "radial-gradient(circle at 12% 10%, rgba(206, 190, 244, 0.16) 0%, transparent 42%),"
            "#343A4F"
        ),
        "hero_shadow": "0 16px 38px -16px rgba(12, 15, 24, 0.60), 0 2px 8px -2px rgba(12, 15, 24, 0.30)",
        "hero_sub_color": "#A9CDFA",
        "eyebrow_bg": "rgba(206, 190, 244, 0.18)",
        "eyebrow_ink": "#DFD4FA",
        "eyebrow_bd": "rgba(206, 190, 244, 0.36)",
        "pill_bg": "#2B3040",
        "pill_border": "rgba(214, 224, 245, 0.16)",
        "pill_shadow": "0 4px 12px -4px rgba(10, 12, 20, 0.40)",
        "btn_bg": "#343A4F",
        "btn_border": "rgba(214, 224, 245, 0.16)",
        "btn_hover": "#3E4660",
        "btn_hover_bd": "rgba(206, 190, 244, 0.45)",
        "btn_shadow": "0 4px 12px -4px rgba(10, 12, 20, 0.45)",
        "btn_pri_bg": "linear-gradient(135deg, rgba(169, 205, 250, 0.30) 0%, rgba(206, 190, 244, 0.30) 100%), #343A4F",
        "btn_pri_bd": "rgba(169, 205, 250, 0.52)",
        "btn_pri_hover": "linear-gradient(135deg, rgba(169, 205, 250, 0.40) 0%, rgba(206, 190, 244, 0.40) 100%), #3A4158",
        "btn_pri_shadow": "0 8px 20px -8px rgba(130, 170, 240, 0.35)",
        "code_bg": "#252A3A",
        "code_ink": "#C3EDD9",
        "code_bd": "rgba(169, 223, 198, 0.25)",
        "select_bg": "#343A4F",
        "select_bd": "rgba(214, 224, 245, 0.18)",
        "popover_bg": "#2B3040",
        "popover_hover": "#3A4158",
        "table_bg": "#2E3447",
        "table_head_bg": "#252A3A",
        "table_head_ink": "#B8C3D9",
        "table_head_bd": "rgba(214, 224, 245, 0.14)",
        "table_row_bd": "rgba(214, 224, 245, 0.09)",
        "table_active_bg": "rgba(169, 223, 198, 0.16)",
        "callout_bg": "linear-gradient(135deg, rgba(169, 223, 198, 0.14) 0%, rgba(169, 205, 250, 0.12) 100%), #2B3040",
        "callout_ink": "#D7EADF",
        "callout_bd": "rgba(169, 223, 198, 0.34)",
        "wait_banner_bg": "linear-gradient(90deg, rgba(246, 207, 159, 0.16) 0%, rgba(246, 207, 159, 0.09) 100%), #343A4F",
        "wait_banner_ink": "#E9DFCE",
        "wait_banner_strong": "#F8DFBC",
        "wait_banner_bd": "rgba(246, 207, 159, 0.36)",
        "wait_chart_bg": "linear-gradient(180deg, rgba(246, 207, 159, 0.11) 0%, rgba(246, 207, 159, 0.05) 100%), #2B3040",
        "wait_chart_bd": "rgba(246, 207, 159, 0.42)",
        "ok_bg": "linear-gradient(90deg, rgba(169, 223, 198, 0.16) 0%, rgba(169, 223, 198, 0.08) 100%), #343A4F",
        "ok_ink": "#C3EDD9",
        "ok_bd": "rgba(169, 223, 198, 0.36)",
        "divider": "rgba(214, 224, 245, 0.11)",
        "toast_bg": "#252A3A",
        "toast_bd": "rgba(169, 205, 250, 0.35)",
        "chip_bd_on": True,
        "theme_color": "#2B3040",
        "plotly_font": "#DCE3F0",
        "plotly_tick": "#B8C3D9",
        "plotly_title": "#A9B4C9",
        "plotly_axis_line": "rgba(214, 224, 245, 0.20)",
        "plotly_grid": "rgba(214, 224, 245, 0.09)",
        "plotly_hover_bg": "#252A3A",
        "plotly_hover_bd": "rgba(169, 205, 250, 0.45)",
        "imac_rect": "rgba(169, 223, 198, 0.14)",
        "line_normal": "#F3B6C4",
        "line_aura": "#A9CDFA",
        "line_imac": "#F6CF9F",
        "line_ashrae": "#A9DFC6",
        "ripple_bg": "#262B3D",
        "ripple_core_fill": "#262B3D",
        "ripple_div": "rgba(226,232,240,0.14)",
        "ripple_lbl_bg": "rgba(38,43,61,0.88)",
        "ripple_muted_ink": "#B4BFD4",
        "alert_crit_bg": "linear-gradient(90deg, rgba(243,182,196,0.16), rgba(243,182,196,0.08)), #343A4F",
        "alert_warn_bg": "linear-gradient(90deg, rgba(246,207,159,0.16), rgba(246,207,159,0.08)), #343A4F",
        "sb_offline_bg": "linear-gradient(90deg, rgba(243,182,196,0.18), rgba(243,182,196,0.10)), #343A4F",
        "pastel": {
            "mint": "#A9DFC6",
            "mint_bar_line": "rgba(255,255,255,0.18)",
            "mint_soft": "rgba(169, 223, 198, 0.17)",
            "mint_border": "rgba(169, 223, 198, 0.38)",
            "mint_ink": "#C3EDD9",
            "sky": "#A9CDFA",
            "sky_bar_line": "rgba(255,255,255,0.18)",
            "sky_soft": "rgba(169, 205, 250, 0.17)",
            "sky_border": "rgba(169, 205, 250, 0.38)",
            "sky_ink": "#C5DFFC",
            "rose": "#F3B6C4",
            "rose_bar_line": "rgba(255,255,255,0.18)",
            "rose_soft": "rgba(243, 182, 196, 0.17)",
            "rose_border": "rgba(243, 182, 196, 0.40)",
            "rose_ink": "#F7CED7",
            "peach": "#F6CF9F",
            "peach_bar_line": "rgba(255,255,255,0.18)",
            "peach_soft": "rgba(246, 207, 159, 0.17)",
            "peach_border": "rgba(246, 207, 159, 0.40)",
            "peach_ink": "#F8DFBC",
            "lilac": "#CEBEF4",
            "lilac_bar_line": "rgba(255,255,255,0.18)",
            "lilac_soft": "rgba(206, 190, 244, 0.17)",
            "lilac_border": "rgba(206, 190, 244, 0.38)",
            "lilac_ink": "#DFD4FA",
            "mist": "#7E8AA3",
            "mist_bar_line": "rgba(255,255,255,0.16)",
            "mist_soft": "rgba(203, 213, 225, 0.13)",
            "mist_border": "rgba(203, 213, 225, 0.30)",
            "mist_ink": "#D2DAE8",
        },
    },
    "light": {
        "color_scheme": "light",
        "base_bg": "#F2F5FB",
        "app_bg": "linear-gradient(135deg, #F6F3FB 0%, #EEF4FA 48%, #F2F9F5 100%)",
        "ink": "#2B3040",
        "ink_alt": "#2B3040",
        "body": "#525C6E",
        "muted": "#667085",
        "label": "#667085",
        "sensor_lbl": "#5C6577",
        "header_bg": "#F2F5FB",
        "header_border": "rgba(100, 116, 139, 0.12)",
        "header_ink": "#2B3040",
        "header_hover": "rgba(100, 116, 139, 0.10)",
        "sidebar_bg": "rgba(255, 255, 255, 0.86)",
        "sidebar_border": "rgba(100, 116, 139, 0.16)",
        "sidebar_cap_ink": "#2B3040",
        "sidebar_text": "#2B3040",
        "card_bg": "rgba(255, 255, 255, 0.92)",
        "card_solid": "#FFFFFF",
        "card_border": "rgba(100, 116, 139, 0.14)",
        "card_shadow": "0 10px 28px -10px rgba(71, 85, 105, 0.12), 0 2px 8px -2px rgba(71, 85, 105, 0.05)",
        "small_shadow": "0 6px 18px -8px rgba(71, 85, 105, 0.12)",
        "hero_bg": (
            "radial-gradient(circle at 88% 18%, rgba(220, 235, 255, 0.88) 0%, transparent 46%),"
            "radial-gradient(circle at 72% 86%, rgba(217, 242, 230, 0.78) 0%, transparent 44%),"
            "radial-gradient(circle at 12% 10%, rgba(252, 225, 231, 0.62) 0%, transparent 42%),"
            "rgba(255, 255, 255, 0.92)"
        ),
        "hero_shadow": "0 14px 36px -14px rgba(71, 85, 105, 0.14), 0 2px 8px -2px rgba(71, 85, 105, 0.05)",
        "hero_sub_color": "#52749F",
        "eyebrow_bg": "rgba(234, 227, 250, 0.88)",
        "eyebrow_ink": "#5B4397",
        "eyebrow_bd": "rgba(178, 158, 230, 0.45)",
        "pill_bg": "rgba(255, 255, 255, 0.94)",
        "pill_border": "rgba(100, 116, 139, 0.16)",
        "pill_shadow": "0 3px 10px -4px rgba(71, 85, 105, 0.12)",
        "btn_bg": "#FFFFFF",
        "btn_border": "rgba(100, 116, 139, 0.22)",
        "btn_hover": "#F2EFFC",
        "btn_hover_bd": "rgba(139, 118, 204, 0.42)",
        "btn_shadow": "0 3px 10px -3px rgba(100, 116, 139, 0.14)",
        "btn_pri_bg": "linear-gradient(135deg, #DCEBFF 0%, #EAE3FA 100%)",
        "btn_pri_bd": "rgba(120, 140, 200, 0.42)",
        "btn_pri_hover": "linear-gradient(135deg, #CFE2FF 0%, #E0D6F8 100%)",
        "btn_pri_shadow": "0 6px 16px -6px rgba(100, 120, 190, 0.34)",
        "code_bg": "#F2F4F8",
        "code_ink": "#2B3040",
        "code_bd": "rgba(100, 116, 139, 0.18)",
        "select_bg": "#FFFFFF",
        "select_bd": "rgba(100, 116, 139, 0.22)",
        "popover_bg": "#FFFFFF",
        "popover_hover": "#F2EFFC",
        "table_bg": "#FFFFFF",
        "table_head_bg": "#F4F6FA",
        "table_head_ink": "#525C6E",
        "table_head_bd": "rgba(100, 116, 139, 0.16)",
        "table_row_bd": "rgba(100, 116, 139, 0.10)",
        "table_active_bg": "#E9F7F0",
        "callout_bg": "linear-gradient(135deg, #EAF8F1 0%, #F1F8FE 100%)",
        "callout_ink": "#265944",
        "callout_bd": "rgba(136, 201, 172, 0.50)",
        "wait_banner_bg": "#FFF6EA",
        "wait_banner_ink": "#7A4B1A",
        "wait_banner_strong": "#6A3F13",
        "wait_banner_bd": "rgba(217, 165, 106, 0.50)",
        "wait_chart_bg": "linear-gradient(180deg, #FFF9F2 0%, #FFFFFF 100%)",
        "wait_chart_bd": "rgba(148, 120, 88, 0.36)",
        "ok_bg": "#E9F7F0",
        "ok_ink": "#256C50",
        "ok_bd": "rgba(136, 201, 172, 0.50)",
        "divider": "rgba(100, 116, 139, 0.14)",
        "toast_bg": "#FFFFFF",
        "toast_bd": "rgba(100, 116, 139, 0.22)",
        "chip_bd_on": False,
        "theme_color": "#F2F5FB",
        "plotly_font": "#2B3040",
        "plotly_tick": "#4B5565",
        "plotly_title": "#667085",
        "plotly_axis_line": "rgba(100, 116, 139, 0.22)",
        "plotly_grid": "rgba(100, 116, 139, 0.11)",
        "plotly_hover_bg": "#FFFFFF",
        "plotly_hover_bd": "rgba(100, 116, 139, 0.28)",
        "imac_rect": "rgba(169, 223, 198, 0.28)",
        "line_normal": "#A5445E",
        "line_aura": "#2C5E96",
        "line_imac": "#945B22",
        "line_ashrae": "#256C50",
        "ripple_bg": "#F1EFF8",
        "ripple_core_fill": "#FFFFFF",
        "ripple_div": "rgba(43,48,64,0.14)",
        "ripple_lbl_bg": "rgba(255,255,255,0.88)",
        "ripple_muted_ink": "#667085",
        "alert_crit_bg": "#FCEFF2",
        "alert_warn_bg": "#FFF6EB",
        "sb_offline_bg": "#FCE1E7",
        "pastel": {
            "mint": "#A9DFC6",
            "mint_bar_line": "#88C9AC",
            "mint_soft": "#D9F2E6",
            "mint_border": "rgba(136, 201, 172, 0.50)",
            "mint_ink": "#256C50",
            "sky": "#A9CDFA",
            "sky_bar_line": "#84B2EE",
            "sky_soft": "#DCEBFF",
            "sky_border": "rgba(132, 178, 238, 0.50)",
            "sky_ink": "#2C5E96",
            "rose": "#F3B6C4",
            "rose_bar_line": "#E598AA",
            "rose_soft": "#FCE1E7",
            "rose_border": "rgba(229, 152, 170, 0.55)",
            "rose_ink": "#A5445E",
            "peach": "#F6CF9F",
            "peach_bar_line": "#E6B67D",
            "peach_soft": "#FDECD6",
            "peach_border": "rgba(230, 182, 125, 0.55)",
            "peach_ink": "#945B22",
            "lilac": "#CEBEF4",
            "lilac_bar_line": "#B29EE6",
            "lilac_soft": "#EAE3FA",
            "lilac_border": "rgba(178, 158, 230, 0.50)",
            "lilac_ink": "#5B4397",
            "mist": "#E6EAF2",
            "mist_bar_line": "#C7D0DF",
            "mist_soft": "#E6EAF2",
            "mist_border": "rgba(199, 208, 223, 0.70)",
            "mist_ink": "#4B5565",
        },
    },
}


def get_theme():
    is_dark = bool(st.session_state.get("dark_mode", True))
    return is_dark, THEMES["dark" if is_dark else "light"]


def _html(markup: str) -> str:
    """Strip leading indentation so Streamlit Markdown renders HTML cleanly."""
    return "\n".join(line.strip() for line in markup.strip().splitlines() if line.strip())


def fmt_val(val, spec="", suffix="", fallback="—"):
    """Format sensor numbers cleanly while keeping missing readings as '—'."""
    if val is None or (isinstance(val, float) and math.isnan(val)):
        return fallback
    return f"{val:{spec}}{suffix}" if spec else f"{val}{suffix}"


def panel_card(key: str):
    """Render a consistent st-key-* container styled directly as a rounded card."""
    try:
        return st.container(border=False, key=key)
    except TypeError:
        return st.container(border=True)


def _init_demo_state():
    if "demo_state" not in st.session_state:
        st.session_state["demo_state"] = {
            "mode": "AuraGrid",
            "climate": "Warm-Humid",
            "dr_event_active": False,
            "fault_refrigerant_leak": False,
            "cumulative_inr_used": 42.60,
            "cumulative_inr_saved": 28.40,
        }
    return st.session_state["demo_state"]


def build_demo_dashboard():
    ds = _init_demo_state()
    mode = ds["mode"]
    climate = ds["climate"]
    dr_on = ds["dr_event_active"]
    leak_on = ds["fault_refrigerant_leak"]

    tariff = 11.25 if dr_on else 8.50
    climate_offset = {"Warm-Humid": 0.0, "Composite": 1.2, "Hot-Dry": 2.4}.get(climate, 0.0)
    imac_bounds = {
        "Warm-Humid": (24.5, 28.5, 29.5),
        "Composite": (24.0, 28.0, 29.2),
        "Hot-Dry": (24.5, 29.0, 30.0),
    }.get(climate, (24.5, 28.5, 29.5))

    hvac_mult = {"Normal": 1.00, "Traditional": 0.78, "AuraGrid": 0.58}[mode]
    light_mult = {"Normal": 1.00, "Traditional": 0.80, "AuraGrid": 0.52}[mode]
    if dr_on and mode == "AuraGrid":
        hvac_mult *= 0.88
        light_mult *= 0.90
    cop_penalty = 1.45 if leak_on else 1.00

    t_tick = time.time()
    z1_h = int(58 + 24 * math.sin(t_tick * 0.45))
    z2_h = int(28 + 18 * math.cos(t_tick * 0.35))
    z3_h = int(8 + 6 * math.sin(t_tick * 0.25))

    zones_base = [
        ("Zone 1 — Lab Node (ESP32 Live)", 3, 25.8 + climate_offset, 54, 412, None, 2.2, 0.45),
        ("Zone 2 — Open Office", 11, 26.4 + climate_offset, 51, None, 690, 4.8, 0.95),
        ("Zone 3 — Conference Room", 4, 25.5 + climate_offset, 49, None, 620, 3.6, 0.70),
        ("Zone 4 — Reception / Lobby", 2, 27.1 + climate_offset, 56, None, 540, 2.9, 0.65),
    ]

    zones = []
    tot_hvac_norm = tot_light_norm = tot_hvac_act = tot_light_act = 0.0
    for idx, (name, occ, temp_c, rh, mq_raw, co2_ppm, hn, ln) in enumerate(zones_base):
        mult_z = cop_penalty if idx == 0 else 1.0
        ha = round(hn * hvac_mult * mult_z, 2)
        la = round(ln * light_mult, 2)
        fan_pct = int(min(100, round(hvac_mult * (95 if idx == 0 else 88))))
        led_pct = int(min(100, round(light_mult * 96)))
        damper_pct = int(42 if mode == "AuraGrid" else (65 if mode == "Traditional" else 100))

        tot_hvac_norm += hn
        tot_light_norm += ln
        tot_hvac_act += ha
        tot_light_act += la

        zones.append(
            {
                "name": name,
                "connected": True,
                "headcount": occ,
                "temp_c": round(temp_c + (1.4 if leak_on and idx == 0 else 0.0), 1),
                "humidity": rh,
                "mq_raw": mq_raw,
                "co2_ppm": co2_ppm,
                "fan_pct": fan_pct,
                "led_dim_pct": led_pct,
                "damper_pct": damper_pct,
                "tracked_zone": "Z1-DESK" if idx == 0 else "NONE",
                "zone_heat": [z1_h, z2_h, z3_h] if idx == 0 else [0, 0, 0],
                "hvac_norm_kw": hn,
                "light_norm_kw": ln,
                "hvac_active_kw": ha,
                "light_active_kw": la,
            }
        )

    base_kw = tot_hvac_norm + tot_light_norm

    def fin_row(m_name, hm, lm):
        kw = (tot_hvac_norm * hm * (cop_penalty if m_name == mode else 1.0)) + (tot_light_norm * lm)
        cost_hr = kw * tariff
        cost_day = cost_hr * 12
        cost_mo = cost_day * 26
        norm_day = base_kw * tariff * 12
        norm_mo = norm_day * 26
        saved_day = max(0.0, norm_day - cost_day)
        saved_mo = max(0.0, norm_mo - cost_mo)
        return {
            "mode": m_name,
            "power_kw": round(kw, 2),
            "cost_inr_hr": round(cost_hr, 2),
            "cost_inr_day": round(cost_day, 2),
            "cost_inr_month": round(cost_mo, 2),
            "saved_inr_day": round(saved_day, 2),
            "saved_inr_month": round(saved_mo, 2),
            "savings_pct": round((saved_day / norm_day) * 100, 1) if norm_day else 0.0,
        }

    finance_comparison = [
        fin_row("Normal", 1.00, 1.00),
        fin_row("Traditional", 0.78, 0.80),
        fin_row("AuraGrid", 0.58 * (0.88 if dr_on else 1.0), 0.52 * (0.90 if dr_on else 1.0)),
    ]

    act_cost_hr = (tot_hvac_act + tot_light_act) * tariff
    norm_cost_hr = base_kw * tariff
    saved_hr = max(0.0, norm_cost_hr - act_cost_hr)

    timeline = [f"+{m}m" for m in range(0, 65, 5)]
    t0 = 25.8 + climate_offset
    baseline_temp = [round(t0 + 2.8 * (1 - math.exp(-i / 5.0)), 2) for i in range(len(timeline))]
    auragrid_temp = [round(t0 + (1.2 if not dr_on else 1.9) * (1 - math.exp(-i / 6.0)), 2) for i in range(len(timeline))]

    alerts = []
    if leak_on:
        wasted_kwh = round((2.2 * 0.45) * 12, 1)
        alerts.append(
            {
                "severity": "CRITICAL",
                "zone": "Zone 1 — Lab Node",
                "fault": "Refrigerant Leak / COP Drift (1.45× penalty)",
                "action": "Inspect suction pressure & evaporator coil before peak tariff.",
                "wasted_kwh_day": wasted_kwh,
                "loss_inr_day": round(wasted_kwh * tariff, 2),
            }
        )
    if dr_on:
        alerts.append(
            {
                "severity": "WARNING",
                "zone": "Building Gateway",
                "fault": "OpenADR 2.0b Peak DR Event Active",
                "action": "Automated 10–12% HVAC & LED micro-shedding engaged across zones.",
                "wasted_kwh_day": 0.0,
                "loss_inr_day": 0.0,
            }
        )

    return {
        "mode": mode,
        "climate": climate,
        "dr_event_active": dr_on,
        "fault_refrigerant_leak": leak_on,
        "tariff_inr": tariff,
        "esp32_status": "live",
        "esp32_last_seen_s": 1.2,
        "summary": {
            "hvac_reduction_pct": round((1 - tot_hvac_act / tot_hvac_norm) * 100, 1),
            "light_reduction_pct": round((1 - tot_light_act / tot_light_norm) * 100, 1),
            "active_cost_inr_hr": round(act_cost_hr, 2),
            "active_saved_inr_day": round(saved_hr * 12, 2),
            "cumulative_inr_used": ds["cumulative_inr_used"],
            "cumulative_inr_saved": ds["cumulative_inr_saved"],
        },
        "finance_comparison": finance_comparison,
        "zones": zones,
        "forecast": {
            "timeline": timeline,
            "baseline_temp_c": baseline_temp,
            "auragrid_temp_c": auragrid_temp,
            "imac_lower": imac_bounds[0],
            "imac_upper": imac_bounds[1],
            "ashrae_upper": imac_bounds[2],
        },
        "alerts": alerts,
    }


def fetch_dashboard_data(timeout=2):
    try:
        r = requests.get(f"{API_URL}/api/dashboard", timeout=timeout)
        r.raise_for_status()
        return r.json(), False  # live backend
    except Exception:
        return build_demo_dashboard(), True  # Demo Mode fallback


def post_action(endpoint: str, ok_message: str):
    """Send control action to FastAPI; fall back to local Demo Mode state if offline."""
    try:
        r = requests.post(f"{API_URL}{endpoint}", timeout=2)
        r.raise_for_status()
        st.toast(ok_message, icon="✅")
    except Exception:
        ds = _init_demo_state()
        if endpoint.startswith("/api/control/mode/"):
            ds["mode"] = endpoint.rsplit("/", 1)[-1]
        elif endpoint.startswith("/api/control/climate/"):
            ds["climate"] = endpoint.rsplit("/", 1)[-1]
        elif endpoint.startswith("/api/control/dr_event/"):
            ds["dr_event_active"] = endpoint.endswith("true")
        elif endpoint.startswith("/api/control/fault/"):
            ds["fault_refrigerant_leak"] = endpoint.endswith("true")
        elif endpoint == "/api/control/reset_session":
            ds["cumulative_inr_used"] = 0.0
            ds["cumulative_inr_saved"] = 0.0
        st.toast(f"{ok_message} (Demo Mode)", icon="ℹ️")


def build_css(t: dict) -> str:
    template = """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Outfit:wght@500;600;700&display=swap');

    :root {
        color-scheme: __COLOR_SCHEME__;
    }

    html, body, [data-testid="stAppViewContainer"] {
        background-color: __BASE_BG__ !important;
        color: __INK_ALT__ !important;
    }

    .stApp {
        min-height: 100vh;
        background: __APP_BG__ !important;
        color: __INK_ALT__;
        font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    header[data-testid="stHeader"] {
        height: 56px !important;
        background: __HEADER_BG__ !important;
        backdrop-filter: none !important;
        border-bottom: 1px solid __HEADER_BORDER__ !important;
    }

    header[data-testid="stHeader"] button,
    header[data-testid="stHeader"] a,
    header[data-testid="stHeader"] p,
    header[data-testid="stHeader"] span,
    header[data-testid="stHeader"] [data-testid="stStatusWidget"] *,
    header[data-testid="stHeader"] [data-testid="stToolbar"] {
        color: __HEADER_INK__ !important;
    }

    header[data-testid="stHeader"] svg {
        fill: __HEADER_INK__ !important;
        color: __HEADER_INK__ !important;
    }

    header[data-testid="stHeader"] button:hover {
        background-color: __HEADER_HOVER__ !important;
    }

    div[data-testid="stDecoration"] {
        display: none !important;
    }

    .block-container {
        padding: 4.7rem 2.2rem 3.8rem 2.2rem;
        max-width: 1380px;
    }

    /* Inline code chips */
    code {
        background: __CODE_BG__ !important;
        color: __CODE_INK__ !important;
        border: 1px solid __CODE_BD__;
        border-radius: 6px;
        padding: 1px 6px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.85em;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: __SIDEBAR_BG__ !important;
        backdrop-filter: blur(14px);
        border-right: 1px solid __SIDEBAR_BORDER__;
    }

    section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
        padding: 0 0 2rem 0 !important;
    }

    section[data-testid="stSidebar"] [data-testid="stSidebarHeader"] {
        position: sticky !important;
        top: 0 !important;
        z-index: 999 !important;
        height: 56px !important;
        min-height: 56px !important;
        padding: 0 1rem !important;
        margin-bottom: 0 !important;
        display: flex !important;
        align-items: center !important;
        background: __HEADER_BG__ !important;
        border-bottom: 1px solid __HEADER_BORDER__ !important;
        box-sizing: border-box !important;
    }

    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
        padding: 0.25rem 1.2rem 0 1.2rem !important;
    }

    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        font-family: 'Outfit', sans-serif;
        font-weight: 600;
        color: __INK__ !important;
        letter-spacing: -0.015em;
        margin-bottom: 0.45rem;
    }

    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] div[data-testid="stWidgetLabel"] p {
        color: __SIDEBAR_TEXT__ !important;
        opacity: 1 !important;
    }

    section[data-testid="stSidebar"] div[data-testid="stCaptionContainer"] p {
        color: __MUTED__ !important;
        font-size: 0.72rem !important;
    }

    section[data-testid="stSidebar"] [data-testid="stSidebarHeader"] svg,
    section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] svg {
        color: __SIDEBAR_CAP_INK__ !important;
        fill: __SIDEBAR_CAP_INK__ !important;
    }

    section[data-testid="stSidebar"] [data-testid="stSidebarHeader"] button:hover,
    section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button:hover {
        background-color: __HEADER_HOVER__ !important;
    }

    /* Sidebar radio selector card */
    section[data-testid="stSidebar"] div[role="radiogroup"] {
        background-color: __CARD_SOLID__;
        border: 1px solid __CARD_BORDER__;
        border-radius: 14px;
        box-shadow: __SMALL_SHADOW__;
        padding: 12px 14px;
        gap: 10px;
        margin-top: 6px;
        margin-bottom: 10px;
    }

    section[data-testid="stSidebar"] div[role="radiogroup"] label {
        font-family: 'DM Sans', sans-serif !important;
        font-weight: 600 !important;
        font-size: 0.90rem !important;
        color: __INK__ !important;
        padding: 2px 0;
    }

    /* Selectbox + dropdown popover portal (theme-synced in both modes) */
    section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
        background-color: __SELECT_BG__ !important;
        color: __INK__ !important;
        border: 1px solid __SELECT_BD__ !important;
        border-radius: 12px !important;
        box-shadow: __SMALL_SHADOW__;
    }

    section[data-testid="stSidebar"] div[data-baseweb="select"] span,
    section[data-testid="stSidebar"] div[data-baseweb="select"] input,
    section[data-testid="stSidebar"] div[data-baseweb="select"] svg {
        color: __INK__ !important;
        fill: __INK__ !important;
    }

    div[data-baseweb="popover"],
    div[data-baseweb="popover"] ul[role="listbox"],
    div[data-baseweb="popover"] > div {
        background-color: __POPOVER_BG__ !important;
        color: __INK__ !important;
        border-color: __CARD_BORDER__ !important;
    }

    div[data-baseweb="popover"] li[role="option"] {
        background-color: __POPOVER_BG__ !important;
        color: __INK__ !important;
    }

    div[data-baseweb="popover"] li[role="option"]:hover,
    div[data-baseweb="popover"] li[aria-selected="true"] {
        background-color: __POPOVER_HOVER__ !important;
        color: __INK__ !important;
    }

    div[role="tooltip"],
    div[data-testid="stTooltipContent"] {
        background-color: __POPOVER_BG__ !important;
        color: __INK__ !important;
        border: 1px solid __CARD_BORDER__ !important;
    }

    div[data-testid="stToast"] {
        background-color: __TOAST_BG__ !important;
        color: __INK__ !important;
        border: 1px solid __TOAST_BD__ !important;
    }

    div[data-testid="stToast"] p {
        color: __INK__ !important;
    }

    section[data-testid="stSidebar"] hr {
        border-color: __DIVIDER__;
        margin: 1.05rem 0;
    }

    /* Sidebar buttons */
    .stButton > button {
        border: 1px solid __BTN_BORDER__;
        border-radius: 12px;
        background-color: __BTN_BG__;
        color: __INK__ !important;
        font-family: 'DM Sans', sans-serif;
        font-weight: 600;
        font-size: 0.81rem;
        padding: 0.5rem 0.65rem;
        box-shadow: __BTN_SHADOW__;
        transition: transform 0.16s ease, box-shadow 0.16s ease, background-color 0.16s ease, border-color 0.16s ease;
    }

    .stButton > button p {
        color: __INK__ !important;
        white-space: nowrap !important;
    }

    .stButton > button:hover {
        background-color: __BTN_HOVER__;
        border-color: __BTN_HOVER_BD__;
        transform: translateY(-1px);
    }

    .stButton > button:active {
        transform: translateY(0);
    }

    .stButton > button[kind="primary"] {
        background: __BTN_PRI_BG__;
        border: 1px solid __BTN_PRI_BD__;
        box-shadow: __BTN_PRI_SHADOW__;
    }

    .stButton > button[kind="primary"]:hover {
        background: __BTN_PRI_HOVER__;
        border-color: __BTN_PRI_BD__;
    }

    /* Chart & ripple card containers (zero horizontal padding on outer ResizeObserver box) */
    div[class*="st-key-ag_card_"] {
        background-color: __CARD_BG__ !important;
        backdrop-filter: blur(12px) !important;
        border: 1px solid __CARD_BORDER__ !important;
        border-radius: 20px !important;
        box-shadow: __CARD_SHADOW__ !important;
        padding: 20px 0 18px 0 !important;
        box-sizing: border-box !important;
        width: 100% !important;
        overflow: hidden !important;
    }

    div[class*="st-key-ag_card_"] [data-testid="stMarkdown"] {
        padding-left: 22px !important;
        padding-right: 22px !important;
        box-sizing: border-box !important;
        width: 100% !important;
    }

    div[class*="st-key-ag_card_"] [data-testid="stPlotlyChart"] {
        margin-left: 18px !important;
        margin-right: 18px !important;
        width: calc(100% - 36px) !important;
        max-width: calc(100% - 36px) !important;
        box-sizing: border-box !important;
    }

    div[class*="st-key-ag_card_"] .plot-container,
    div[class*="st-key-ag_card_"] .svg-container {
        max-width: 100% !important;
        box-sizing: border-box !important;
    }

    div[class*="st-key-ag_card_ripple"] [data-testid="stPlotlyChart"] {
        border-radius: 14px !important;
        overflow: hidden !important;
    }

    /* Self-contained HTML panel (Monthly Cost Projection) */
    .ag-panel {
        background-color: __CARD_BG__;
        backdrop-filter: blur(12px);
        border: 1px solid __CARD_BORDER__;
        border-radius: 20px;
        box-shadow: __CARD_SHADOW__;
        padding: 20px 22px 20px 22px;
        box-sizing: border-box;
        width: 100%;
        min-height: 362px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }

    /* Waiting states */
    .ag-waiting-chart {
        height: 285px;
        border: 1.5px dashed __WAIT_CHART_BD__;
        border-radius: 14px;
        background: __WAIT_CHART_BG__;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        text-align: center;
        padding: 22px;
        box-sizing: border-box;
    }

    .ag-waiting-banner {
        background: __WAIT_BANNER_BG__;
        border: 1px solid __WAIT_BANNER_BD__;
        border-radius: 14px;
        padding: 13px 18px;
        margin-bottom: 14px;
        font-size: 0.85rem;
        color: __WAIT_BANNER_INK__;
        line-height: 1.5;
        box-shadow: __SMALL_SHADOW__;
    }

    .ag-waiting-banner strong {
        color: __WAIT_BANNER_STRONG__;
    }

    /* Expander */
    div[data-testid="stExpander"] {
        background-color: __CARD_BG__;
        border: 1px solid __CARD_BORDER__;
        border-radius: 16px;
        box-shadow: __SMALL_SHADOW__;
        margin-top: 20px;
    }

    div[data-testid="stExpander"] summary,
    div[data-testid="stExpander"] summary p,
    div[data-testid="stExpander"] summary svg {
        color: __INK__ !important;
        fill: __INK__ !important;
        font-weight: 600;
    }

    /* Sidebar active status card */
    .ag-side-status {
        background: __CARD_SOLID__;
        border: 1px solid __CARD_BORDER__;
        border-radius: 14px;
        box-shadow: __SMALL_SHADOW__;
        padding: 13px 14px;
        margin: 8px 0 16px 0;
    }

    .ag-side-kicker {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.65rem;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: __MUTED__;
        margin-bottom: 8px;
    }

    .ag-side-row {
        display: flex;
        flex-wrap: wrap;
        gap: 6px;
        align-items: center;
    }

    /* Hero Card */
    .ag-hero {
        background: __HERO_BG__;
        backdrop-filter: blur(14px);
        border: 1px solid __CARD_BORDER__;
        border-radius: 24px;
        box-shadow: __HERO_SHADOW__;
        padding: 32px 34px 30px 34px;
        margin: 4px 0 20px 0;
        box-sizing: border-box;
    }

    .ag-eyebrow {
        display: inline-block;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.70rem;
        font-weight: 500;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        color: __EYEBROW_INK__;
        background: __EYEBROW_BG__;
        border: 1px solid __EYEBROW_BD__;
        border-radius: 999px;
        padding: 4px 12px;
        margin-bottom: 14px;
    }

    .ag-hero-title {
        font-family: 'Outfit', sans-serif;
        font-weight: 700;
        font-size: clamp(2.1rem, 3.6vw, 3.1rem);
        line-height: 1.08;
        color: __INK__;
        margin: 0 0 6px 0;
        letter-spacing: -0.03em;
    }

    .ag-hero-sub {
        font-family: 'Outfit', sans-serif;
        font-weight: 500;
        font-size: clamp(1.16rem, 1.9vw, 1.50rem);
        line-height: 1.25;
        color: __HERO_SUB_COLOR__;
        margin: 0 0 14px 0;
    }

    .ag-hero-desc {
        font-size: 0.96rem;
        line-height: 1.62;
        color: __BODY__;
        max-width: 720px;
        margin: 0 0 20px 0;
    }

    .ag-hero-desc strong {
        color: __INK__;
        font-weight: 600;
    }

    .ag-pill-row {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
        align-items: center;
    }

    .ag-pill {
        display: inline-flex;
        align-items: center;
        gap: 7px;
        padding: 6px 14px;
        border-radius: 999px;
        border: 1px solid __PILL_BORDER__;
        background: __PILL_BG__;
        font-size: 0.78rem;
        font-weight: 600;
        color: __INK_ALT__;
        box-shadow: __PILL_SHADOW__;
        white-space: nowrap;
    }

    .ag-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        display: inline-block;
        flex-shrink: 0;
    }

    /* 6 individual pastel status boxes strictly on one row */
    .ag-status-grid {
        display: grid;
        grid-template-columns: repeat(6, minmax(0, 1fr));
        gap: 12px;
        margin: 0 0 26px 0;
        width: 100%;
        box-sizing: border-box;
    }

    .ag-status-box {
        border-radius: 14px;
        border: 1px solid transparent;
        box-shadow: __SMALL_SHADOW__;
        padding: 12px 10px;
        text-align: center;
        box-sizing: border-box;
        min-width: 0;
        overflow: hidden;
    }

    .ag-sb-lbl {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.62rem;
        font-weight: 600;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        margin-bottom: 4px;
        white-space: nowrap;
    }

    .ag-sb-val {
        font-family: 'Outfit', sans-serif;
        font-size: clamp(0.78rem, 0.96vw, 0.92rem);
        font-weight: 700;
        color: __INK__;
        line-height: 1.15;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }

    /* Section headings */
    .ag-sec-head {
        display: flex;
        align-items: baseline;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 10px;
        margin: 34px 0 16px 0;
    }

    .ag-sec-title {
        font-family: 'Outfit', sans-serif;
        font-weight: 700;
        font-size: 1.38rem;
        color: __INK__;
        margin: 0;
        letter-spacing: -0.02em;
    }

    .ag-sec-tag {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.69rem;
        color: __BODY__;
        background: __CARD_SOLID__;
        border: 1px solid __CARD_BORDER__;
        border-radius: 999px;
        padding: 4px 12px;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    .ag-card-title {
        font-family: 'Outfit', sans-serif;
        font-weight: 600;
        font-size: 1.08rem;
        color: __INK__;
        margin: 0 0 3px 0;
        letter-spacing: -0.01em;
    }

    .ag-card-sub {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.67rem;
        color: __MUTED__;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin: 0 0 12px 0;
    }

    /* Bento KPI Cards */
    .ag-kpi {
        border: 1px solid __CARD_BORDER__;
        border-radius: 18px;
        box-shadow: __CARD_SHADOW__;
        padding: 17px 17px 15px 17px;
        min-height: 124px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        box-sizing: border-box;
    }

    .ag-kpi-label {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.66rem;
        text-transform: uppercase;
        letter-spacing: 0.07em;
        color: __LABEL__;
        font-weight: 600;
        min-height: 2.0em;
    }

    .ag-kpi-value {
        font-family: 'Outfit', sans-serif;
        font-size: clamp(1.22rem, 1.56vw, 1.62rem);
        font-weight: 700;
        color: __INK__;
        line-height: 1.15;
        letter-spacing: -0.025em;
        margin: 6px 0 8px 0;
        white-space: nowrap;
    }

    .ag-kpi-chip {
        display: inline-block;
        width: fit-content;
        font-size: 0.72rem;
        font-weight: 600;
        padding: 3px 9px;
        border-radius: 999px;
        border: 1px solid transparent;
        line-height: 1.3;
        white-space: nowrap;
    }

    /* Theme-aware HTML Table (used for both Cost Projection and raw telemetry expander) */
    .ag-tbl-wrap {
        width: 100%;
        overflow-x: auto;
        box-sizing: border-box;
        border-radius: 14px;
        border: 1px solid __TABLE_HEAD_BD__;
    }

    table.ag-table {
        width: 100%;
        border-collapse: collapse;
        color: __INK_ALT__;
        background: __TABLE_BG__;
        box-sizing: border-box;
    }

    table.ag-table thead th {
        background: __TABLE_HEAD_BG__;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.61rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: __TABLE_HEAD_INK__;
        text-align: right;
        padding: 9px 6px;
        border-bottom: 1px solid __TABLE_HEAD_BD__;
        white-space: nowrap;
    }

    table.ag-table thead th:first-child,
    table.ag-table tbody td:first-child {
        text-align: left;
    }

    table.ag-table tbody td {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        text-align: right;
        padding: 10px 6px;
        border-bottom: 1px solid __TABLE_ROW_BD__;
        color: __INK_ALT__;
        white-space: nowrap;
    }

    table.ag-table tbody td:first-child {
        font-family: 'DM Sans', sans-serif;
        font-weight: 700;
        font-size: 0.80rem;
    }

    table.ag-table tbody tr.ag-row-active {
        background: __TABLE_ACTIVE_BG__;
    }

    table.ag-table tbody tr:last-child td {
        border-bottom: none;
    }

    /* Modeled projection callout */
    .ag-callout {
        background: __CALLOUT_BG__;
        border: 1px solid __CALLOUT_BD__;
        border-radius: 14px;
        padding: 13px 16px;
        margin-top: 16px;
        font-size: 0.83rem;
        color: __CALLOUT_INK__;
        line-height: 1.5;
        box-sizing: border-box;
        width: 100%;
    }

    .ag-callout strong {
        color: __INK__;
    }

    .ag-callout-tag {
        display: inline-block;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.61rem;
        font-weight: 600;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        background: __WAIT_BANNER_BG__;
        color: __WAIT_BANNER_STRONG__;
        border: 1px solid __WAIT_BANNER_BD__;
        border-radius: 999px;
        padding: 2px 9px;
        margin-bottom: 7px;
    }

    /* Pastel Sensor Tiles (Zone 1 Live Node) */
    .ag-sensor-tile {
        border-radius: 15px;
        border: 1px solid __CARD_BORDER__;
        box-shadow: __SMALL_SHADOW__;
        padding: 14px 7px;
        text-align: center;
        min-height: 82px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        box-sizing: border-box;
    }

    .ag-sensor-lbl {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.62rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: __SENSOR_LBL__;
        margin-bottom: 5px;
        white-space: nowrap;
    }

    .ag-sensor-val {
        font-family: 'Outfit', sans-serif;
        font-size: clamp(1.06rem, 1.30vw, 1.30rem);
        font-weight: 700;
        color: __INK__;
        line-height: 1.15;
        white-space: nowrap;
    }

    /* Bento Zone Cards */
    .ag-zone-card {
        background: __CARD_BG__;
        backdrop-filter: blur(10px);
        border: 1px solid __CARD_BORDER__;
        border-radius: 20px;
        box-shadow: __CARD_SHADOW__;
        padding: 20px 19px 18px 19px;
        height: 100%;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        box-sizing: border-box;
    }

    .ag-zone-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 8px;
        margin-bottom: 12px;
    }

    .ag-zone-badge {
        width: 46px;
        height: 46px;
        border-radius: 14px;
        border: 1px solid transparent;
        display: flex;
        align-items: center;
        justify-content: center;
        font-family: 'Outfit', sans-serif;
        font-weight: 700;
        font-size: 1.25rem;
    }

    .ag-zone-chip {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.60rem;
        font-weight: 600;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        padding: 4px 10px;
        border-radius: 999px;
        border: 1px solid transparent;
        white-space: nowrap;
    }

    .ag-zone-name {
        font-family: 'Outfit', sans-serif;
        font-weight: 600;
        font-size: 1.03rem;
        color: __INK__;
        margin-bottom: 10px;
        min-height: 2.5em;
        line-height: 1.25;
        letter-spacing: -0.01em;
    }

    .ag-zone-list {
        border-top: 1px solid __DIVIDER__;
        border-bottom: 1px solid __DIVIDER__;
        padding: 11px 0;
        margin: 4px 0 12px 0;
        font-size: 0.82rem;
        color: __LABEL__;
    }

    .ag-zone-item {
        display: flex;
        justify-content: space-between;
        align-items: baseline;
        gap: 10px;
        padding: 4.5px 0;
        white-space: nowrap;
    }

    .ag-zone-item span:last-child {
        font-family: 'JetBrains Mono', monospace;
        font-weight: 600;
        font-size: 0.78rem;
        color: __INK_ALT__;
    }

    .ag-zone-foot {
        font-size: 0.79rem;
        line-height: 1.45;
        color: __BODY__;
    }

    .ag-zone-foot strong {
        color: __INK__;
    }

    /* Fault Diagnostic Cards */
    .ag-alert {
        border-radius: 18px;
        border: 1px solid transparent;
        box-shadow: __SMALL_SHADOW__;
        padding: 18px 22px;
        margin-bottom: 14px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 18px;
        flex-wrap: wrap;
        box-sizing: border-box;
    }

    .ag-alert-title {
        font-family: 'Outfit', sans-serif;
        font-weight: 600;
        font-size: 1.05rem;
        color: __INK__;
        margin: 6px 0 3px 0;
    }

    .ag-alert-action {
        font-size: 0.84rem;
        color: __BODY__;
        line-height: 1.4;
    }

    .ag-alert-cost {
        font-family: 'JetBrains Mono', monospace;
        text-align: right;
        min-width: 135px;
    }

    .ag-ok-banner {
        background: __OK_BG__;
        border: 1px solid __OK_BD__;
        border-radius: 16px;
        box-shadow: __SMALL_SHADOW__;
        padding: 17px 22px;
        font-weight: 600;
        color: __OK_INK__;
    }

    .ag-footer {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.70rem;
        color: __MUTED__;
        text-align: center;
        margin-top: 40px;
        padding-top: 18px;
        border-top: 1px solid __DIVIDER__;
    }
    </style>
    """
    tokens = {
        "COLOR_SCHEME": t["color_scheme"],
        "BASE_BG": t["base_bg"],
        "APP_BG": t["app_bg"],
        "INK": t["ink"],
        "INK_ALT": t["ink_alt"],
        "BODY": t["body"],
        "MUTED": t["muted"],
        "LABEL": t["label"],
        "SENSOR_LBL": t["sensor_lbl"],
        "HEADER_BG": t["header_bg"],
        "HEADER_BORDER": t["header_border"],
        "HEADER_INK": t["header_ink"],
        "HEADER_HOVER": t["header_hover"],
        "SIDEBAR_BG": t["sidebar_bg"],
        "SIDEBAR_BORDER": t["sidebar_border"],
        "SIDEBAR_CAP_INK": t["sidebar_cap_ink"],
        "SIDEBAR_TEXT": t["sidebar_text"],
        "CARD_BG": t["card_bg"],
        "CARD_SOLID": t["card_solid"],
        "CARD_BORDER": t["card_border"],
        "CARD_SHADOW": t["card_shadow"],
        "SMALL_SHADOW": t["small_shadow"],
        "HERO_BG": t["hero_bg"],
        "HERO_SHADOW": t["hero_shadow"],
        "HERO_SUB_COLOR": t["hero_sub_color"],
        "EYEBROW_BG": t["eyebrow_bg"],
        "EYEBROW_INK": t["eyebrow_ink"],
        "EYEBROW_BD": t["eyebrow_bd"],
        "PILL_BG": t["pill_bg"],
        "PILL_BORDER": t["pill_border"],
        "PILL_SHADOW": t["pill_shadow"],
        "BTN_BG": t["btn_bg"],
        "BTN_BORDER": t["btn_border"],
        "BTN_HOVER": t["btn_hover"],
        "BTN_HOVER_BD": t["btn_hover_bd"],
        "BTN_SHADOW": t["btn_shadow"],
        "BTN_PRI_BG": t["btn_pri_bg"],
        "BTN_PRI_BD": t["btn_pri_bd"],
        "BTN_PRI_HOVER": t["btn_pri_hover"],
        "BTN_PRI_SHADOW": t["btn_pri_shadow"],
        "CODE_BG": t["code_bg"],
        "CODE_INK": t["code_ink"],
        "CODE_BD": t["code_bd"],
        "SELECT_BG": t["select_bg"],
        "SELECT_BD": t["select_bd"],
        "POPOVER_BG": t["popover_bg"],
        "POPOVER_HOVER": t["popover_hover"],
        "TABLE_BG": t["table_bg"],
        "TABLE_HEAD_BG": t["table_head_bg"],
        "TABLE_HEAD_INK": t["table_head_ink"],
        "TABLE_HEAD_BD": t["table_head_bd"],
        "TABLE_ROW_BD": t["table_row_bd"],
        "TABLE_ACTIVE_BG": t["table_active_bg"],
        "CALLOUT_BG": t["callout_bg"],
        "CALLOUT_INK": t["callout_ink"],
        "CALLOUT_BD": t["callout_bd"],
        "WAIT_BANNER_BG": t["wait_banner_bg"],
        "WAIT_BANNER_INK": t["wait_banner_ink"],
        "WAIT_BANNER_STRONG": t["wait_banner_strong"],
        "WAIT_BANNER_BD": t["wait_banner_bd"],
        "WAIT_CHART_BG": t["wait_chart_bg"],
        "WAIT_CHART_BD": t["wait_chart_bd"],
        "OK_BG": t["ok_bg"],
        "OK_INK": t["ok_ink"],
        "OK_BD": t["ok_bd"],
        "DIVIDER": t["divider"],
        "TOAST_BG": t["toast_bg"],
        "TOAST_BD": t["toast_bd"],
    }
    for k, v in tokens.items():
        template = template.replace(f"__{k}__", v)
    return template


# -------------------- Theme-Aware Presence Ripple Field --------------------
def build_zone_ripple_fig(zone_heat, tracked_zone, is_dark: bool, t: dict, waiting=False):
    p = t["pastel"]
    zone_pos = [
        ("Z1-DESK",   1.8, 2.5, "Z1 · Desk"),
        ("Z2-CENTER", 5.0, 2.5, "Z2 · Center"),
        ("Z3-ENTRY",  8.2, 2.5, "Z3 · Entry"),
    ]
    heats = [max(0.0, min(100.0, float(v))) for v in (zone_heat or [0, 0, 0])[:3]]
    while len(heats) < 3:
        heats.append(0.0)

    max_heat = max(heats)
    active = (not waiting) and (max_heat > 0)

    name_to_idx = {z[0]: i for i, z in enumerate(zone_pos)}
    if active:
        if tracked_zone in name_to_idx and heats[name_to_idx[tracked_zone]] > 0:
            primary_idx = name_to_idx[tracked_zone]
        else:
            primary_idx = heats.index(max_heat)
        cx, cy = zone_pos[primary_idx][1], zone_pos[primary_idx][2]
        strength = (0.40 + 0.60 * (max_heat / 100.0)) if is_dark else (0.38 + 0.62 * (max_heat / 100.0))
    else:
        primary_idx = -1
        cx, cy = 5.0, 2.5
        strength = 0.42 if is_dark else 0.38

    phase = (time.time() * 0.9) % (2.0 * math.pi)
    theta = np.linspace(0.0, 2.0 * np.pi, 180)
    cos_t = np.cos(theta)
    sin_t = np.sin(theta)

    bg = t["ripple_bg"]
    core_fill = t["ripple_core_fill"]
    fig = go.Figure()
    core_r = 0.62 if waiting else 0.54
    n_rings = 28
    r_inner = core_r + 0.05
    dr = 0.28

    for k in range(n_rings):
        frac = k / (n_rings - 1)
        r_base = r_inner + k * dr
        amp = (0.04 + 0.22 * (frac ** 0.8)) * (0.45 + 0.55 * strength)
        wobble = amp * (
            0.52 * np.sin(5.0 * theta + phase - k * 0.36)
            + 0.31 * np.cos(9.0 * theta - phase * 0.7 + k * 0.24)
            + 0.17 * np.sin(3.0 * theta + 0.6 * phase + k * 0.15)
        )

        pull = np.zeros_like(theta)
        if active:
            for j, (_, zx, zy, _) in enumerate(zone_pos):
                if j != primary_idx and heats[j] > 0:
                    dir_ang = math.atan2(zy - cy, zx - cx)
                    pull += (0.28 * (heats[j] / 100.0) * math.exp(-((frac - 0.38) ** 2) / 0.12)) * np.cos(theta - dir_ang)

        r = np.maximum(core_r + 0.02, r_base + wobble + pull)
        xs = cx + r * cos_t
        ys = cy + r * sin_t

        if active:
            if is_dark:
                if frac < 0.42:
                    u = frac / 0.42
                    red = int(169 + (206 - 169) * u)
                    green = int(205 + (190 - 205) * u)
                    blue = int(250 + (244 - 250) * u)
                else:
                    u = (frac - 0.42) / 0.58
                    red = int(206 + (243 - 206) * u)
                    green = int(190 + (182 - 190) * u)
                    blue = int(244 + (196 - 244) * u)
                alpha = (0.90 - 0.58 * (frac ** 0.85)) * strength
                width = 2.0 - 0.95 * frac
            else:
                if frac < 0.42:
                    u = frac / 0.42
                    red = int(84 + (136 - 84) * u)
                    green = int(134 + (108 - 134) * u)
                    blue = int(206 + (198 - 206) * u)
                else:
                    u = (frac - 0.42) / 0.58
                    red = int(136 + (214 - 136) * u)
                    green = int(108 + (122 - 108) * u)
                    blue = int(198 + (152 - 198) * u)
                alpha = (0.86 - 0.56 * (frac ** 0.85)) * strength
                width = 2.1 - 1.0 * frac
        else:
            if is_dark:
                red, green, blue = (246, 207, 159) if waiting else (206, 190, 244)
                alpha = (0.52 - 0.30 * frac) if waiting else (0.50 - 0.28 * frac)
                width = 1.25 - 0.35 * frac
            else:
                red, green, blue = (204, 146, 86) if waiting else (136, 122, 184)
                alpha = (0.48 - 0.28 * frac) if waiting else (0.48 - 0.26 * frac)
                width = 1.3 - 0.4 * frac

        fig.add_scatter(
            x=xs,
            y=ys,
            mode="lines",
            line=dict(color=f"rgba({red},{green},{blue},{alpha:.3f})", width=width),
            hoverinfo="skip",
            showlegend=False,
        )

    if active:
        sec_rgb = "169,223,198" if is_dark else "62,150,116"
        sec_border = "rgba(169,223,198,0.75)" if is_dark else "rgba(82,170,136,0.75)"
        for j, (_, zx, zy, _) in enumerate(zone_pos):
            if j != primary_idx and heats[j] >= 5:
                h_frac = heats[j] / 100.0
                for s_k in range(7):
                    st_t = s_k / 6.0
                    sr_base = 0.34 + s_k * 0.16 * (0.65 + 0.35 * h_frac)
                    s_wob = (0.025 + 0.055 * st_t) * np.sin(5.0 * theta - phase + s_k * 0.5)
                    sr = sr_base + s_wob
                    s_alpha = ((0.86 - 0.50 * st_t) if is_dark else (0.82 - 0.48 * st_t)) * (0.40 + 0.60 * h_frac)
                    fig.add_scatter(
                        x=zx + sr * cos_t,
                        y=zy + sr * sin_t,
                        mode="lines",
                        line=dict(color=f"rgba({sec_rgb},{s_alpha:.3f})", width=1.65 - 0.55 * st_t),
                        hoverinfo="skip",
                        showlegend=False,
                    )
                fig.add_shape(
                    type="circle",
                    x0=zx - 0.30, y0=zy - 0.30, x1=zx + 0.30, y1=zy + 0.30,
                    fillcolor=core_fill,
                    line=dict(color=sec_border, width=1.4),
                    layer="above",
                )

    if active:
        core_line = f"rgba({'169,205,250' if is_dark else '104,148,214'},{0.55 + 0.4 * strength:.2f})"
    elif waiting:
        core_line = "rgba(246,207,159,0.60)" if is_dark else "rgba(210,152,92,0.55)"
    else:
        core_line = "rgba(206,190,244,0.52)" if is_dark else "rgba(148,132,196,0.50)"

    fig.add_shape(
        type="circle",
        x0=cx - core_r, y0=cy - core_r, x1=cx + core_r, y1=cy + core_r,
        fillcolor=core_fill,
        line=dict(color=core_line, width=1.7),
        layer="above",
    )

    for x_div in (3.4, 6.6):
        fig.add_vline(x=x_div, line_dash="dot", line_color=t["ripple_div"], line_width=1)

    for j, (zname, zx, zy, zlabel) in enumerate(zone_pos):
        h_val = int(round(heats[j]))
        is_main = (j == primary_idx)
        val_txt = "—" if waiting else f"{h_val}%"
        fig.add_annotation(
            x=zx, y=0.40,
            text=f"<b>{zlabel}</b> · {val_txt}",
            showarrow=False,
            font=dict(
                family="JetBrains Mono, monospace",
                size=11,
                color=t["ink"] if is_main else (p["mint_ink"] if (active and h_val >= 5) else t["ripple_muted_ink"]),
            ),
            bgcolor=t["ripple_lbl_bg"],
            borderpad=6,
        )
        if is_main:
            fig.add_annotation(
                x=cx, y=cy,
                text=f"<b>{zname.split('-')[0]}</b><br>{h_val}%",
                showarrow=False,
                font=dict(family="JetBrains Mono, monospace", size=11.5, color=t["ink"]),
            )
        elif active and h_val >= 5:
            fig.add_annotation(
                x=zx, y=zy,
                text=f"{zname.split('-')[0]}<br>{h_val}%",
                showarrow=False,
                font=dict(family="JetBrains Mono, monospace", size=9.5, color=p["mint_ink"]),
            )

    if waiting:
        fig.add_annotation(
            x=5.0, y=2.5,
            text="WAITING<br>FOR ESP32",
            showarrow=False,
            font=dict(family="JetBrains Mono, monospace", size=10, color=p["peach_ink"]),
        )
    elif not active:
        fig.add_annotation(
            x=5.0, y=2.5,
            text="STANDBY",
            showarrow=False,
            font=dict(family="JetBrains Mono, monospace", size=10.5, color=p["lilac_ink"]),
        )

    fig.update_layout(
        autosize=True,
        height=310,
        margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor=bg,
        plot_bgcolor=bg,
        xaxis=dict(range=[0, 10], visible=False, fixedrange=True),
        yaxis=dict(range=[0, 5], visible=False, fixedrange=True, scaleanchor="x", scaleratio=1),
    )
    return fig


def style_themed_plotly(fig, t: dict, height=280, top_margin=46, y_title=""):
    fig.update_layout(
        autosize=True,
        height=height,
        margin=dict(l=8, r=45, t=top_margin, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans, sans-serif", color=t["plotly_font"], size=12),
        yaxis_title=dict(text=y_title, font=dict(family="JetBrains Mono, monospace", size=10.5, color=t["plotly_title"])),
        xaxis=dict(
            showgrid=False,
            linecolor=t["plotly_axis_line"],
            linewidth=1,
            automargin=True,
            tickfont=dict(family="JetBrains Mono, monospace", size=10, color=t["plotly_tick"]),
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor=t["plotly_grid"],
            gridwidth=1,
            zeroline=False,
            showline=False,
            automargin=True,
            tickfont=dict(family="JetBrains Mono, monospace", size=10, color=t["plotly_tick"]),
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.04,
            xanchor="left",
            x=0,
            font=dict(family="JetBrains Mono, monospace", size=10, color=t["plotly_font"]),
            bgcolor="rgba(0,0,0,0)",
        ),
        hoverlabel=dict(
            bgcolor=t["plotly_hover_bg"],
            bordercolor=t["plotly_hover_bd"],
            font=dict(family="JetBrains Mono, monospace", size=11, color=t["ink_alt"]),
        ),
    )
    return fig


# -------------------- Sidebar Controls + Light/Dark Mode Toggle --------------------
with st.sidebar:
    brand_slot = st.empty()
    is_dark = st.toggle("🌙 Dark mode", value=True, key="dark_mode")
    st.caption("On = Midnight slate · Off = Soft light")
    _, theme = get_theme()
    p = theme["pastel"]

    brand_slot.markdown(
        _html(
            f"""
            <div style="margin-top:18px;margin-bottom:10px;">
              <div style="font-family:'Outfit',sans-serif;font-weight:700;font-size:1.52rem;line-height:1.1;color:{theme['ink']};letter-spacing:-0.02em;">
                ⚡ AuraGrid
              </div>
              <div style="font-family:'JetBrains Mono',monospace;font-size:0.66rem;letter-spacing:0.08em;text-transform:uppercase;color:{theme['muted']};margin-top:4px;">
                Control Studio · OpenADR 2.0b
              </div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )

    sidebar_status = st.empty()

    st.header("Operating Mode")
    selected_mode = st.radio(
        "Building control strategy",
        ["Normal", "Traditional", "AuraGrid"],
        index=2,
        help="Normal = Blind 100% | Traditional = Binary Occupancy On/Off | AuraGrid = Adaptive PWM + IAQ + OpenADR",
    )
    if st.button("Apply Operating Mode →", use_container_width=True, type="primary"):
        post_action(f"/api/control/mode/{selected_mode}", f"Operating mode set to {selected_mode}")

    st.divider()
    st.header("Climate & Grid Events")
    climate = st.selectbox("Indian Climate Profile", ["Warm-Humid", "Composite", "Hot-Dry"])
    if st.button("Apply Climate Profile", use_container_width=True):
        post_action(f"/api/control/climate/{climate}", f"Climate profile set to {climate}")

    col_dr1, col_dr2 = st.columns(2)
    if col_dr1.button("🚨 Peak DR", use_container_width=True):
        post_action("/api/control/dr_event/true", "OpenADR peak-demand event activated")
    if col_dr2.button("✓ Clear DR", use_container_width=True):
        post_action("/api/control/dr_event/false", "OpenADR peak-demand event cleared")

    col_f1, col_f2 = st.columns(2)
    if col_f1.button("❄ Leak", use_container_width=True):
        post_action("/api/control/fault/true", "Zone 1 refrigerant leak injected")
    if col_f2.button("✓ Clear", use_container_width=True):
        post_action("/api/control/fault/false", "Refrigerant leak fault cleared")

    st.divider()
    st.button("↻ Refresh Telemetry", use_container_width=True)
    if st.button("↺ Reset Session Totals (₹)", use_container_width=True):
        post_action("/api/control/reset_session", "Session spend & savings reset to ₹0.00")

    sb_data, sb_demo = fetch_dashboard_data(timeout=1.5)
    sb_mode = html.escape(str(sb_data["mode"]))
    sb_dr = "ON" if sb_data["dr_event_active"] else "OFF"
    sb_fault = "LEAK" if sb_data["fault_refrigerant_leak"] else "NONE"
    sb_esp = sb_data.get("esp32_status", "waiting")
    mode_bg, mode_ink = (
        (p["mint_soft"], p["mint_ink"]) if sb_mode == "AuraGrid"
        else ((p["peach_soft"], p["peach_ink"]) if sb_mode == "Traditional" else (p["rose_soft"], p["rose_ink"]))
    )
    dr_bg, dr_ink = (p["rose_soft"], p["rose_ink"]) if sb_data["dr_event_active"] else (p["mist_soft"], p["mist_ink"])
    flt_bg, flt_ink = (p["peach_soft"], p["peach_ink"]) if sb_data["fault_refrigerant_leak"] else (p["mist_soft"], p["mist_ink"])
    esp_bg, esp_ink = (p["lilac_soft"], p["lilac_ink"]) if sb_demo else ((p["sky_soft"], p["sky_ink"]) if sb_esp == "live" else (p["peach_soft"], p["peach_ink"]))
    esp_txt = "DEMO MODE" if sb_demo else ("ESP32: LIVE" if sb_esp == "live" else ("ESP32: IDLE" if sb_esp == "stale" else "ESP32: WAIT"))
    sb_kicker = "Demo Mode · Simulated Data" if sb_demo else "Currently Active on Backend"
    sidebar_status.markdown(
        _html(
            f"""
            <div class="ag-side-status">
              <div class="ag-side-kicker">{sb_kicker}</div>
              <div class="ag-side-row">
                <span class="ag-pill" style="background:{mode_bg};color:{mode_ink};padding:4px 10px;font-size:0.70rem;box-shadow:none;border-color:transparent;">{sb_mode}</span>
                <span class="ag-pill" style="background:{esp_bg};color:{esp_ink};padding:4px 10px;font-size:0.70rem;box-shadow:none;border-color:transparent;">{esp_txt}</span>
                <span class="ag-pill" style="background:{dr_bg};color:{dr_ink};padding:4px 10px;font-size:0.70rem;box-shadow:none;border-color:transparent;">DR: {sb_dr}</span>
                <span class="ag-pill" style="background:{flt_bg};color:{flt_ink};padding:4px 10px;font-size:0.70rem;box-shadow:none;border-color:transparent;">Fault: {sb_fault}</span>
              </div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


# Inject active theme CSS
st.markdown(build_css(theme), unsafe_allow_html=True)


# -------------------- Auto-Refreshing Live Dashboard (every 2s) --------------------
@st.fragment(run_every=2)
def render_live_dashboard():
    is_dark_live, t = get_theme()
    pal = t["pastel"]

    data, is_demo = fetch_dashboard_data(timeout=2)
    if is_demo:
        st.markdown(
            _html(
                """
                <div class="ag-waiting-banner">
                  <strong>Demo Mode (Cloud Preview):</strong> Local FastAPI backend on <code>:8000</code> is offline,
                  so simulated telemetry is shown. All sidebar controls remain interactive.
                </div>
                """
            ),
            unsafe_allow_html=True,
        )

    summary = data["summary"]
    zones = data["zones"]
    pz = zones[0]
    esp32_status = data.get("esp32_status", "waiting")
    z1_connected = bool(pz.get("connected"))
    z1_last_s = data.get("esp32_last_seen_s")

    fin_df = pd.DataFrame(data["finance_comparison"])
    active_mode = str(data["mode"])
    active_mode_esc = html.escape(active_mode)
    aura_row = fin_df[fin_df["mode"] == "AuraGrid"].iloc[0]
    trad_row = fin_df[fin_df["mode"] == "Traditional"].iloc[0]
    extra_vs_trad = round(aura_row["saved_inr_month"] - trad_row["saved_inr_month"], 2)

    dr_dot = pal["rose"] if data["dr_event_active"] else pal["mint"]
    dr_label = "Peak DR Active" if data["dr_event_active"] else "Normal Tariff"
    mode_dot = (
        pal["mint"] if active_mode == "AuraGrid"
        else (pal["peach"] if active_mode == "Traditional" else pal["rose"])
    )
    active_bar_fill, active_bar_line = (
        (pal["mint"], pal["mint_bar_line"]) if active_mode == "AuraGrid"
        else ((pal["peach"], pal["peach_bar_line"]) if active_mode == "Traditional" else (pal["rose"], pal["rose_bar_line"]))
    )

    if is_demo:
        esp_dot_bg = pal["lilac"]
        esp_pill_txt = "Demo Mode · Simulated Telemetry"
    elif esp32_status == "live":
        esp_dot_bg = pal["sky"]
        esp_pill_txt = "ESP32 Live · 2s Auto-Sync"
    elif esp32_status == "stale":
        esp_dot_bg = pal["peach"]
        esp_pill_txt = f"ESP32 Idle · {int(z1_last_s)}s ago"
    else:
        esp_dot_bg = pal["peach"]
        esp_pill_txt = "Waiting for ESP32 · POST :8000"

    # -------------------- Hero Card --------------------
    st.markdown(
        _html(
            f"""
            <div class="ag-hero">
              <div class="ag-eyebrow">Smart Building Digital Twin · 4 Zones · {html.escape(str(data['climate']))}</div>
              <h1 class="ag-hero-title">AuraGrid Control</h1>
              <div class="ag-hero-sub">Real sensors for calm, efficient buildings</div>
              <p class="ag-hero-desc">
                Zone 1 mirrors live ESP32 occupancy, air-quality, and PWM feedback alongside modeled commercial zones —
                visualizing comfort inside <strong>IMAC &amp; ASHRAE 55</strong> bounds with
                <strong>OpenADR 2.0b</strong> peak shedding.
              </p>
              <div class="ag-pill-row">
                <span class="ag-pill"><span class="ag-dot" style="background:{mode_dot};"></span>Mode: {active_mode_esc}</span>
                <span class="ag-pill"><span class="ag-dot" style="background:{dr_dot};"></span>{dr_label} · ₹{data['tariff_inr']:.2f}/kWh</span>
                <span class="ag-pill"><span class="ag-dot" style="background:{esp_dot_bg};"></span>{esp_pill_txt}</span>
              </div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )

    # -------------------- 6 Single-Row Pastel Status Boxes --------------------
    if not z1_connected:
        z1_box_val = "WAITING"
        air_box_val = "—"
    else:
        z1_box_val = f"{fmt_val(pz.get('temp_c'), '.1f', '°C')} · {fmt_val(pz.get('humidity'), '.0f', '%')}"
        air_box_val = (
            f"{int(pz['mq_raw'])} raw" if pz.get("mq_raw") is not None
            else (f"{int(pz['co2_ppm'])} ppm" if pz.get("co2_ppm") is not None else "—")
        )

    status_boxes = [
        ("Mode", active_mode_esc.upper(), pal["lilac_soft"], pal["lilac_ink"], pal["lilac_border"]),
        ("Tariff", f"₹{data['tariff_inr']:.2f}/kWh", pal["sky_soft"], pal["sky_ink"], pal["sky_border"]),
        ("Proj. Savings", f"₹{aura_row['saved_inr_month']:,.0f}/mo", pal["mint_soft"], pal["mint_ink"], pal["mint_border"]),
        ("Zone 1", z1_box_val, pal["peach_soft"], pal["peach_ink"], pal["peach_border"]),
        ("Air", air_box_val, pal["lilac_soft"], pal["lilac_ink"], pal["lilac_border"]),
        ("DR Event", "ACTIVE" if data["dr_event_active"] else "STANDBY", pal["rose_soft"], pal["rose_ink"], pal["rose_border"]),
    ]
    sb_html = "".join(
        f'<div class="ag-status-box" style="background:linear-gradient(180deg, {bg} 0%, {bg} 100%), {t["card_solid"]};border-color:{bd};">'
        f'<div class="ag-sb-lbl" style="color:{ink};">{lbl}</div>'
        f'<div class="ag-sb-val">{val}</div></div>'
        for lbl, val, bg, ink, bd in status_boxes
    )
    st.markdown(f'<div class="ag-status-grid">{sb_html}</div>', unsafe_allow_html=True)

    # -------------------- Top KPI Cards --------------------
    scope_note = "Z1–Z4 modeled" if z1_connected else "Z2–Z4 only"
    kpi_specs = [
        ("Active Mode", active_mode_esc, f"₹{data['tariff_inr']:.2f}/kWh", pal["lilac_soft"], pal["lilac_ink"], pal["lilac_border"]),
        ("Proj. HVAC Drop", f"{summary['hvac_reduction_pct']:.1f}%", scope_note, pal["sky_soft"], pal["sky_ink"], pal["sky_border"]),
        ("Proj. LED Drop", f"{summary['light_reduction_pct']:.1f}%", scope_note, pal["mint_soft"], pal["mint_ink"], pal["mint_border"]),
        ("Proj. Burn Rate", f"₹{summary['active_cost_inr_hr']:,.0f}/hr", f"Est. ₹{summary['active_saved_inr_day']:,.0f}/d", pal["peach_soft"], pal["peach_ink"], pal["peach_border"]),
        ("Session Model", f"₹{summary['cumulative_inr_used']:,.2f}", f"+₹{summary['cumulative_inr_saved']:,.2f} saved", pal["rose_soft"], pal["rose_ink"], pal["rose_border"]),
    ]
    kcols = st.columns(5, gap="medium")
    for col, (lbl, val, delta, chip_bg, chip_ink, chip_bd) in zip(kcols, kpi_specs):
        bd_style = chip_bd if t["chip_bd_on"] else "transparent"
        col.markdown(
            _html(
                f"""
                <div class="ag-kpi" style="background:radial-gradient(circle at 96% 4%, {chip_bg} 0%, transparent 62%), {t['card_solid']};">
                  <div class="ag-kpi-label">{lbl}</div>
                  <div class="ag-kpi-value">{val}</div>
                  <span class="ag-kpi-chip" style="background:{chip_bg};color:{chip_ink};border-color:{bd_style};">{delta}</span>
                </div>
                """
            ),
            unsafe_allow_html=True,
        )

    # -------------------- Cost & Energy Strategy Projection --------------------
    sec_scope = "Z1–Z4 rated-load model" if z1_connected else "Z2–Z4 only · awaiting ESP32"
    st.markdown(
        _html(
            f"""
            <div class="ag-sec-head">
              <div class="ag-sec-title">Cost &amp; Energy Strategy Projection</div>
              <div class="ag-sec-tag">{sec_scope} · 12 hrs/day · 26 days/mo</div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )
    f1, f2 = st.columns([1.0, 1.44], gap="large")

    with f1:
        with panel_card("ag_card_fin"):
            st.markdown('<div class="ag-card-title">Projected Spend vs. Savings (₹/day)</div>', unsafe_allow_html=True)
            st.markdown('<div class="ag-card-sub">Modeled against blind Normal baseline</div>', unsafe_allow_html=True)
            fig_fin = go.Figure()
            fig_fin.add_bar(
                name="Daily Cost",
                x=fin_df["mode"],
                y=fin_df["cost_inr_day"],
                marker=dict(color=pal["rose"], line=dict(color=pal["rose_bar_line"], width=1)),
            )
            fig_fin.add_bar(
                name="Proj. Saved",
                x=fin_df["mode"],
                y=fin_df["saved_inr_day"],
                marker=dict(color=pal["mint"], line=dict(color=pal["mint_bar_line"], width=1)),
            )
            fig_fin.update_layout(barmode="group", bargap=0.26, bargroupgap=0.08)
            style_themed_plotly(fig_fin, t, height=258, top_margin=44, y_title="₹ / Day")
            st.plotly_chart(fig_fin, use_container_width=True, key="fin_chart", config={"displayModeBar": False})

    with f2:
        rows_html = []
        for _, row in fin_df.iterrows():
            m_name = html.escape(str(row["mode"]))
            tr_cls = ' class="ag-row-active"' if str(row["mode"]) == active_mode else ""
            rows_html.append(
                f"<tr{tr_cls}>"
                f"<td>{m_name}</td>"
                f"<td>{row['power_kw']:.1f}</td>"
                f"<td>₹{row['cost_inr_hr']:,.0f}</td>"
                f"<td>₹{row['cost_inr_day']:,.0f}</td>"
                f"<td>₹{row['cost_inr_month']:,.0f}</td>"
                f"<td>₹{row['saved_inr_month']:,.0f}</td>"
                f"<td>{row['savings_pct']:.1f}%</td>"
                f"</tr>"
            )
        if z1_connected:
            callout_body = (
                f"Based on assumed rated-load multipliers (Zones 1–4, 12 hrs/day, 26 days/mo), AuraGrid is "
                f"projected to save <strong>₹{aura_row['saved_inr_month']:,.0f}/month</strong> vs. Normal "
                f"(<strong>₹{extra_vs_trad:,.0f}/month more</strong> than Traditional on/off automation)."
            )
        else:
            callout_body = (
                f"Based on assumed rated-load multipliers (<strong>simulated Zones 2–4 only</strong>, "
                f"12 hrs/day, 26 days/mo), AuraGrid is projected to save "
                f"<strong>₹{aura_row['saved_inr_month']:,.0f}/month</strong> vs. Normal "
                f"(<strong>₹{extra_vs_trad:,.0f}/month more</strong> than Traditional on/off automation). "
                f"Zone 1 is excluded until ESP32 telemetry arrives."
            )
        st.markdown(
            _html(
                f"""
                <div class="ag-panel">
                  <div>
                    <div class="ag-card-title">Monthly Cost Projection (₹ INR)</div>
                    <div class="ag-card-sub">Assumed multipliers · not meter-measured savings</div>
                    <div class="ag-tbl-wrap">
                      <table class="ag-table">
                        <thead>
                          <tr>
                            <th>Mode</th><th>kW</th><th>₹/hr</th><th>₹/day</th>
                            <th>₹/mo</th><th>Save/mo</th><th>Save %</th>
                          </tr>
                        </thead>
                        <tbody>
                          {''.join(rows_html)}
                        </tbody>
                      </table>
                    </div>
                  </div>
                  <div class="ag-callout">
                    <div class="ag-callout-tag">Modeled Projection · Not Measured Savings</div><br>
                    {callout_body}
                  </div>
                </div>
                """
            ),
            unsafe_allow_html=True,
        )

    # -------------------- Live Physical Hardware Node (Zone 1) --------------------
    if is_demo:
        z1_sec_tag = f"Simulated ESP32 telemetry · {active_mode_esc}"
    elif esp32_status == "waiting":
        z1_sec_tag = "Waiting for ESP32 · POST /api/esp32/telemetry"
    elif esp32_status == "stale":
        z1_sec_tag = f"Last ESP32 packet {int(z1_last_s)}s ago · {active_mode_esc}"
    else:
        z1_sec_tag = f"Physical ESP32 telemetry · {active_mode_esc} · {z1_last_s:.0f}s ago"

    st.markdown(
        _html(
            f"""
            <div class="ag-sec-head">
              <div class="ag-sec-title">Live Hardware Node — Zone 1 Lab</div>
              <div class="ag-sec-tag">{z1_sec_tag}</div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )

    if esp32_status == "waiting":
        st.markdown(
            _html(
                """
                <div class="ag-waiting-banner">
                  <strong>Waiting for ESP32:</strong> No telemetry packet has been received yet on
                  <code>POST /api/esp32/telemetry</code>. Zone 1 readings stay blank (<code>—</code>)
                  and contribute <code>0.0 kW</code> until your hardware connects.
                </div>
                """
            ),
            unsafe_allow_html=True,
        )

    aq_lbl = "MQ-135" if (not z1_connected or pz.get("mq_raw") is not None) else "CO₂ Est."
    aq_val = (
        fmt_val(pz.get("mq_raw"), ".0f") if pz.get("mq_raw") is not None
        else fmt_val(pz.get("co2_ppm"), ".0f")
    )
    sensor_specs = [
        ("People", fmt_val(pz.get("headcount")), pal["sky_soft"], pal["sky_border"]),
        ("Temp", fmt_val(pz.get("temp_c"), ".1f", "°C"), pal["peach_soft"], pal["peach_border"]),
        ("Humidity", fmt_val(pz.get("humidity"), ".0f", "%"), pal["mint_soft"], pal["mint_border"]),
        (aq_lbl, aq_val, pal["lilac_soft"], pal["lilac_border"]),
        ("Fan PWM", fmt_val(pz.get("fan_pct"), "", "%"), pal["sky_soft"], pal["sky_border"]),
        ("LED Dim", fmt_val(pz.get("led_dim_pct"), "", "%"), pal["peach_soft"], pal["peach_border"]),
        ("Damper", fmt_val(pz.get("damper_pct"), "", "%"), pal["mist_soft"], pal["mist_border"]),
    ]
    scols = st.columns(7, gap="small")
    for col, (lbl, val, tint, bd) in zip(scols, sensor_specs):
        col.markdown(
            _html(
                f"""
                <div class="ag-sensor-tile" style="background:linear-gradient(180deg, {tint} 0%, transparent 72%), {t['card_solid']};border-color:{bd};">
                  <div class="ag-sensor-lbl">{lbl}</div>
                  <div class="ag-sensor-val">{val}</div>
                </div>
                """
            ),
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:18px;'></div>", unsafe_allow_html=True)

    # -------------------- Presence Ripple Field --------------------
    tracked = pz.get("tracked_zone", "NONE")
    zone_heat = pz.get("zone_heat", [0, 0, 0])
    if esp32_status == "waiting":
        ripple_state = "Waiting for ESP32 telemetry"
    elif tracked == "NONE" and max(zone_heat or [0]) == 0:
        ripple_state = "Standby · No motion"
    else:
        ripple_state = f"Tracking {html.escape(str(tracked))}"

    with panel_card("ag_card_ripple"):
        st.markdown('<div class="ag-card-title">Live Presence Ripple Field</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="ag-card-sub">3-PIR zone heat decay · {ripple_state}</div>', unsafe_allow_html=True)
        ripple_fig = build_zone_ripple_fig(zone_heat, tracked, is_dark_live, t, waiting=(esp32_status == "waiting"))
        st.plotly_chart(ripple_fig, use_container_width=True, key="zone_ripple_chart", config={"displayModeBar": False})

    # -------------------- Load & Thermal Dynamics --------------------
    st.markdown(
        _html(
            """
            <div class="ag-sec-head">
              <div class="ag-sec-title">Load &amp; Thermal Dynamics</div>
              <div class="ag-sec-tag">Modeled kW draw vs. 60-min RC model</div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )
    c1, c2 = st.columns(2, gap="large")
    df_z = pd.DataFrame(zones)
    short_names = [f"Z{i+1}" for i in range(len(df_z))]

    with c1:
        with panel_card("ag_card_power"):
            st.markdown(f'<div class="ag-card-title">Zone Power Draw: Normal vs. {active_mode_esc}</div>', unsafe_allow_html=True)
            sub_pwr = "Combined HVAC + Lighting (modeled kW)" if z1_connected else "Z1 waiting (0 kW) · Z2–Z4 modeled kW"
            st.markdown(f'<div class="ag-card-sub">{sub_pwr}</div>', unsafe_allow_html=True)
            fig_p = go.Figure()
            fig_p.add_bar(
                name="Normal Blind",
                x=short_names,
                y=df_z["hvac_norm_kw"] + df_z["light_norm_kw"],
                marker=dict(color=pal["mist"], line=dict(color=pal["mist_bar_line"], width=1)),
                hovertext=df_z["name"],
            )
            fig_p.add_bar(
                name=f"{active_mode} Active",
                x=short_names,
                y=df_z["hvac_active_kw"] + df_z["light_active_kw"],
                marker=dict(color=active_bar_fill, line=dict(color=active_bar_line, width=1)),
                hovertext=df_z["name"],
            )
            fig_p.update_layout(barmode="group", bargap=0.26, bargroupgap=0.08)
            style_themed_plotly(fig_p, t, height=285, top_margin=46, y_title="kW")
            st.plotly_chart(fig_p, use_container_width=True, key="power_chart", config={"displayModeBar": False})

    with c2:
        with panel_card("ag_card_thermal"):
            st.markdown('<div class="ag-card-title">60-Min Thermal Forecast</div>', unsafe_allow_html=True)
            st.markdown('<div class="ag-card-sub">IMAC adaptive band &amp; ASHRAE 55 ceiling</div>', unsafe_allow_html=True)
            fc = data.get("forecast")
            if fc is None:
                st.markdown(
                    _html(
                        f"""
                        <div class="ag-waiting-chart">
                          <div style="font-family:'JetBrains Mono',monospace;font-size:0.74rem;letter-spacing:0.08em;text-transform:uppercase;color:{pal['peach_ink']};font-weight:600;margin-bottom:8px;">
                            Waiting for ESP32 Temperature
                          </div>
                          <div style="font-size:0.86rem;color:{t['body']};max-width:300px;line-height:1.5;">
                            The 60-minute RC thermal forecast starts once Zone 1 receives a live temperature reading.
                          </div>
                        </div>
                        """
                    ),
                    unsafe_allow_html=True,
                )
            else:
                fig_t = go.Figure()
                fig_t.add_hrect(
                    y0=fc["imac_lower"],
                    y1=fc["imac_upper"],
                    fillcolor=t["imac_rect"],
                    line_width=0,
                    annotation_text="IMAC Band",
                    annotation_position="bottom right",
                    annotation_font=dict(family="JetBrains Mono, monospace", size=9.5, color=pal["mint_ink"]),
                )
                fig_t.add_scatter(
                    x=fc["timeline"],
                    y=fc["baseline_temp_c"],
                    name="Normal Temp",
                    line=dict(color=t["line_normal"], dash="dash", width=2.2, shape="spline"),
                )
                fig_t.add_scatter(
                    x=fc["timeline"],
                    y=fc["auragrid_temp_c"],
                    name="AuraGrid Forecast",
                    line=dict(color=t["line_aura"], width=3.2, shape="spline"),
                )
                fig_t.add_hline(
                    y=fc["imac_upper"],
                    line_dash="dot",
                    line_color=t["line_imac"],
                    annotation_text="IMAC Max",
                    annotation_position="top right",
                    annotation_font=dict(family="JetBrains Mono, monospace", size=9.5, color=pal["peach_ink"]),
                )
                fig_t.add_hline(
                    y=fc["ashrae_upper"],
                    line_dash="dot",
                    line_color=t["line_ashrae"],
                    annotation_text="ASHRAE 55",
                    annotation_position="top right",
                    annotation_font=dict(family="JetBrains Mono, monospace", size=9.5, color=pal["mint_ink"]),
                )
                style_themed_plotly(fig_t, t, height=285, top_margin=46, y_title="°C")
                st.plotly_chart(fig_t, use_container_width=True, key="thermal_chart", config={"displayModeBar": False})

    # -------------------- Bento Building Zone Cards --------------------
    z1_sec_lbl = "01 demo mode" if is_demo else ("01 live hardware" if esp32_status == "live" else ("01 esp32 idle" if esp32_status == "stale" else "01 waiting for esp32"))
    st.markdown(
        _html(
            f"""
            <div class="ag-sec-head">
              <div class="ag-sec-title">Building Zones</div>
              <div class="ag-sec-tag">{z1_sec_lbl} · 02–04 simulated loads</div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )
    zone_styles = [
        (pal["sky_soft"], pal["sky_ink"], pal["sky_border"], "DEMO" if is_demo else "LIVE ESP32"),
        (pal["mint_soft"], pal["mint_ink"], pal["mint_border"], "SIMULATED"),
        (pal["rose_soft"], pal["rose_ink"], pal["rose_border"], "SIMULATED"),
        (pal["lilac_soft"], pal["lilac_ink"], pal["lilac_border"], "SIMULATED"),
    ]
    zcols = st.columns(4, gap="medium")
    for idx, (col, z) in enumerate(zip(zcols, zones)):
        bg_tint, ink_tint, bd_tint, chip_lbl = zone_styles[idx % len(zone_styles)]
        if idx == 0 and esp32_status == "waiting":
            bg_tint, ink_tint, bd_tint, chip_lbl = pal["peach_soft"], pal["peach_ink"], pal["peach_border"], "WAITING"
        elif idx == 0 and esp32_status == "stale":
            bg_tint, ink_tint, bd_tint, chip_lbl = pal["peach_soft"], pal["peach_ink"], pal["peach_border"], "ESP32 IDLE"
        bd_style = bd_tint if t["chip_bd_on"] else "transparent"

        raw_name = str(z["name"])
        short_title = raw_name.split("—", 1)[-1].strip() if "—" in raw_name else raw_name
        for suffix in ("(ESP32 Live)", "(ESP32 Idle)", "(Waiting for ESP32)"):
            short_title = short_title.replace(suffix, "").strip()

        if idx == 0 and not z1_connected:
            occ_str = climate_str = aq_str = pwm_str = load_str = "—"
            status_note = "<strong>Status:</strong> Waiting for first ESP32 telemetry packet."
        else:
            occ_str = fmt_val(z.get("headcount"))
            climate_str = f"{fmt_val(z.get('temp_c'), '.1f', '°C')} · {fmt_val(z.get('humidity'), '.0f', '%')}"
            aq_str = (
                f"{int(z['mq_raw'])} raw" if z.get("mq_raw") is not None
                else (f"{int(z['co2_ppm'])} ppm" if z.get("co2_ppm") is not None else "—")
            )
            pwm_str = f"{fmt_val(z.get('fan_pct'), '', '%')} / {fmt_val(z.get('led_dim_pct'), '', '%')}"
            tot_kw = z["hvac_active_kw"] + z["light_active_kw"]
            load_str = f"{tot_kw:.2f} kW"

            fan_val = z.get("fan_pct")
            led_val = z.get("led_dim_pct")
            if idx == 0 and data["fault_refrigerant_leak"]:
                status_note = "<strong>Alert:</strong> 1.45× COP fault penalty active."
            elif fan_val == 0 and (led_val is not None and led_val <= 5):
                status_note = "<strong>Status:</strong> Unoccupied 5% standby."
            elif active_mode == "Normal":
                status_note = "<strong>Status:</strong> Blind 100% baseline operation."
            elif active_mode == "Traditional":
                status_note = "<strong>Status:</strong> Binary occupancy on/off."
            else:
                status_note = "<strong>Status:</strong> Adaptive PWM &amp; comfort modulation."

        col.markdown(
            _html(
                f"""
                <div class="ag-zone-card">
                  <div>
                    <div class="ag-zone-top">
                      <div class="ag-zone-badge" style="background:{bg_tint};color:{ink_tint};border-color:{bd_style};">{idx + 1:02d}</div>
                      <span class="ag-zone-chip" style="background:{bg_tint};color:{ink_tint};border-color:{bd_style};">{chip_lbl}</span>
                    </div>
                    <div class="ag-zone-name">{html.escape(short_title)}</div>
                    <div class="ag-zone-list">
                      <div class="ag-zone-item"><span>Occupants</span><span>{occ_str}</span></div>
                      <div class="ag-zone-item"><span>Temp / RH</span><span>{climate_str}</span></div>
                      <div class="ag-zone-item"><span>Air Quality</span><span>{aq_str}</span></div>
                      <div class="ag-zone-item"><span>Fan / LED</span><span>{pwm_str}</span></div>
                      <div class="ag-zone-item"><span>Modeled Load</span><span>{load_str}</span></div>
                    </div>
                  </div>
                  <div class="ag-zone-foot">{status_note}</div>
                </div>
                """
            ),
            unsafe_allow_html=True,
        )

    # Theme-synced HTML table so toggling Light/Dark flips it immediately regardless of config.toml
    with st.expander("View raw multi-zone telemetry table"):
        t_rows = []
        for _, r in df_z.iterrows():
            if pd.notna(r.get("mq_raw")):
                aq_cell = f"{int(r['mq_raw'])} raw"
            elif pd.notna(r.get("co2_ppm")):
                aq_cell = f"{int(r['co2_ppm'])} ppm"
            else:
                aq_cell = "—"

            temp_cell = "—" if pd.isna(r["temp_c"]) else f"{r['temp_c']:.1f}"
            hvac_cell = "—" if not r["connected"] else f"{r['hvac_active_kw']:.2f}"
            light_cell = "—" if not r["connected"] else f"{r['light_active_kw']:.2f}"

            t_rows.append(
                "<tr>"
                f"<td>{html.escape(str(r['name']))}</td>"
                f"<td>{'—' if pd.isna(r['headcount']) else int(r['headcount'])}</td>"
                f"<td>{temp_cell}</td>"
                f"<td>{'—' if pd.isna(r['humidity']) else int(round(r['humidity']))}</td>"
                f"<td>{aq_cell}</td>"
                f"<td>{'—' if pd.isna(r['fan_pct']) else int(r['fan_pct'])}</td>"
                f"<td>{'—' if pd.isna(r['led_dim_pct']) else int(r['led_dim_pct'])}</td>"
                f"<td>{'—' if pd.isna(r['damper_pct']) else int(r['damper_pct'])}</td>"
                f"<td>{hvac_cell}</td>"
                f"<td>{light_cell}</td>"
                "</tr>"
            )
        st.markdown(
            _html(
                f"""
                <div class="ag-tbl-wrap">
                  <table class="ag-table">
                    <thead>
                      <tr>
                        <th>Zone</th><th>Count</th><th>Temp (°C)</th><th>RH (%)</th><th>Air Quality</th>
                        <th>Fan (%)</th><th>LED (%)</th><th>Damper (%)</th><th>HVAC (kW)</th><th>Light (kW)</th>
                      </tr>
                    </thead>
                    <tbody>
                      {''.join(t_rows)}
                    </tbody>
                  </table>
                </div>
                """
            ),
            unsafe_allow_html=True,
        )

    # -------------------- Fault Diagnostics --------------------
    st.markdown(
        _html(
            """
            <div class="ag-sec-head">
              <div class="ag-sec-title">Fault Diagnostics</div>
              <div class="ag-sec-tag">Ranked by modeled ₹/day loss</div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )
    if data["alerts"]:
        for al in data["alerts"]:
            is_crit = str(al.get("severity", "")).upper() == "CRITICAL"
            bg = t["alert_crit_bg"] if is_crit else t["alert_warn_bg"]
            bd = pal["rose_border"] if is_crit else pal["peach_border"]
            chip_bg = pal["rose_soft"] if is_crit else pal["peach_soft"]
            chip_ink = pal["rose_ink"] if is_crit else pal["peach_ink"]
            bd_style = bd if t["chip_bd_on"] else "transparent"
            sev_txt = html.escape(str(al.get("severity", "ALERT")))
            st.markdown(
                _html(
                    f"""
                    <div class="ag-alert" style="background:{bg};border-color:{bd};">
                      <div>
                        <span class="ag-zone-chip" style="background:{chip_bg};color:{chip_ink};border-color:{bd_style};">{sev_txt}</span>
                        <span style="font-family:'JetBrains Mono',monospace;font-size:0.71rem;color:{t['muted']};margin-left:8px;">
                          {html.escape(str(al['zone']))}
                        </span>
                        <div class="ag-alert-title">{html.escape(str(al['fault']))}</div>
                        <div class="ag-alert-action"><strong>Action:</strong> {html.escape(str(al['action']))}</div>
                      </div>
                      <div class="ag-alert-cost">
                        <div style="font-size:1.12rem;font-weight:700;color:{t['ink']};">₹{al['loss_inr_day']:,.2f}/day</div>
                        <div style="font-size:0.72rem;color:{t['muted']};">{al['wasted_kwh_day']} kWh/day modeled</div>
                      </div>
                    </div>
                    """
                ),
                unsafe_allow_html=True,
            )
    else:
        st.markdown(
            '<div class="ag-ok-banner">✓ All active zones operating within nominal modeled COP and air-quality bounds.</div>',
            unsafe_allow_html=True,
        )

    st.markdown(
        _html(
            """
            <div class="ag-footer">
              AuraGrid Digital Twin · Zone 1 physical ESP32 · Zones 2–4 simulated rated-load model · Savings are projections, not meter-measured · Auto-refreshes every 2s
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


render_live_dashboard()

# -------------------- Dynamic Safari Tab-Bar Theme Color Sync --------------------
active_tc = theme["theme_color"]
components.html(
    f"""
    <script>
    // mode: {active_tc}
    try {{
      const doc = window.parent.document;
      let meta = doc.head.querySelector('meta[name="theme-color"]');
      if (!meta) {{
        meta = doc.createElement('meta');
        meta.name = 'theme-color';
        doc.head.appendChild(meta);
      }}
      doc.head.querySelectorAll('meta[name="theme-color"]').forEach((m) => {{
        m.content = '{active_tc}';
      }});
      doc.documentElement.style.backgroundColor = '{active_tc}';
      doc.body.style.backgroundColor = '{active_tc}';
    }} catch (e) {{}}
    </script>
    """,
    height=0,
    width=0,
)
