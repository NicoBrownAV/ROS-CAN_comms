#!/usr/bin/env python3

import can
import isotp
from udsoncan.connections import PythonIsoTpConnection
from udsoncan.client import Client
from udsoncan.services import DiagnosticSessionControl

can_interface = 'can1'
ecu_ids = list(range(0x7E0, 0x7E8))

reachable_ecus = []
with can.interface.Bus(channel='can1', interface='socketcan') as bus:
    
    for tx_id in ecu_ids:
        rx_id = tx_id + 8

        try:
            print(f"🔎 Testing ECU 0x{tx_id:X}...")
            # Create a new CAN bus connection per ECU
            bus = can.interface.Bus(channel=can_interface, interface='socketcan')

            tp_addr = isotp.Address(isotp.AddressingMode.Normal_11bits, txid=tx_id, rxid=rx_id)
            conn = PythonIsoTpConnection(bus, tp_addr)

            with Client(conn, request_timeout=1.0) as client:
                response = client.change_session(DiagnosticSessionControl.Session.extendedDiagnosticSession)
                print(f"✅ ECU at 0x{tx_id:X} responded: {response.service_data.session_name}")
                reachable_ecus.append((tx_id, rx_id))

        except Exception as e:
            print(f"❌ ECU at 0x{tx_id:X} failed: {type(e).__name__}: {e}")

    print("\n=== Reachable ECUs ===")
    for tx, rx in reachable_ecus:
        print(f"Request ID: 0x{tx:X}, Response ID: 0x{rx:X}")



