import asyncio
from datetime import datetime, timezone, timedelta
import requests
from openleadr import OpenADRServer, OpenADRClient

BACKEND_URL = "http://127.0.0.1:8000"

# -------------------- Mock Utility VTN Server --------------------
async def on_create_party_registration(registration_info):
    return "ven_auragrid_01", "reg_auragrid_01"

async def on_register_report(ven_id, resource_id, measurement, unit, scale,
                             min_sampling_interval, max_sampling_interval):
    return None

async def run_vtn():
    server = OpenADRServer(vtn_id="AuraGrid_Mock_Utility_VTN", http_port=8080)
    server.add_handler("on_create_party_registration", on_create_party_registration)
    server.add_handler("on_register_report", on_register_report)
    await server.run()

    # Wait 5 seconds for VEN to register, then dispatch a real OpenADR 2.0b DR event
    await asyncio.sleep(5)
    print("[VTN] Issuing OpenADR 2.0b Peak-Demand Event (Level 2 Micro-Shed)...")
    server.add_event(
        ven_id="ven_auragrid_01",
        signal_name="simple",
        signal_type="level",
        intervals=[{
            "dtstart": datetime.now(timezone.utc),
            "duration": timedelta(minutes=15),
            "signal_payload": 2.0,
        }],
        callback=lambda ven_id, event_id, opt_type: print(f"[VTN] VEN {ven_id} responded: {opt_type}")
    )

# -------------------- AuraGrid VEN Client --------------------
async def handle_event(event):
    print(f"[VEN] Received OpenADR 2.0b Event! Activating micro-shedding on AuraGrid...")
    try:
        requests.post(f"{BACKEND_URL}/api/control/dr_event/true", timeout=3)
    except Exception as e:
        print(f"[VEN] Backend notify failed: {e}")
    return "optIn"

async def run_ven():
    await asyncio.sleep(2)  # Give VTN a moment to bind port 8080
    client = OpenADRClient(
        ven_name="AuraGrid_Node_VEN",
        vtn_url="http://127.0.0.1:8080/OpenADR2/Simple/2.0b"
    )
    client.add_handler("on_event", handle_event)
    await client.run()

async def main():
    await asyncio.gather(run_vtn(), run_ven())

if __name__ == "__main__":
    asyncio.run(main())