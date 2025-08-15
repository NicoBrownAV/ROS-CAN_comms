#!/usr/bin/env python3

import can
import isotp
from udsoncan.connections import PythonIsoTpConnection
from udsoncan.client import Client
from udsoncan.services import DiagnosticSessionControl

can_interface = 'can1'
tx_id = 0x7E0
rx_id = 0x7E8

# Setup bus and ISO-TP stack
bus = can.interface.Bus(channel=can_interface, interface='socketcan')
address = isotp.Address(isotp.AddressingMode.Normal_11bits, txid=tx_id, rxid=rx_id)
stack = isotp.CanStack(bus=bus, address=address)
conn = PythonIsoTpConnection(stack)

# Try to switch to extended diagnostic session
try:
    with Client(conn, request_timeout=1.0) as client:
        response = client.change_session(DiagnosticSessionControl.Session.extendedDiagnosticSession)
        print(f"✅ ECU at 0x{tx_id:X} responded: {response.service_data.session_name}")
except Exception as e:
    print(f"❌ ECU at 0x{tx_id:X} failed: {e}")
