#!/usr/bin/env python3

import can
import isotp
from udsoncan.connections import PythonIsoTpConnection
from udsoncan.client import Client
from udsoncan.services import DiagnosticSessionControl, SecurityAccess
from udsoncan.exceptions import TimeoutException, NegativeResponseException, InvalidResponseException

can_interface = 'can0'  # Change to 'can0' or your active interface

# Scan ECU IDs in the 0x700 to 0x7FF range
start_id = 0x700
end_id = 0x7FF

print(f"🔍 Scanning from 0x{start_id:X} to 0x{end_id:X} on {can_interface}...")

for tx_id in range(start_id, end_id + 1):
    rx_id = tx_id + 8
    print(f"🔎 Trying ECU ID 0x{tx_id:X}... ", end='', flush=True)

    try:
        bus = can.interface.Bus(channel=can_interface, interface='socketcan')
        address = isotp.Address(isotp.AddressingMode.Normal_11bits, txid=tx_id, rxid=rx_id)
        stack = isotp.CanStack(bus=bus, address=address)
        conn = PythonIsoTpConnection(stack)

        with Client(conn, request_timeout=1.0) as client:
            response = client.change_session(DiagnosticSessionControl.Session.extendedDiagnosticSession)
            print(f"✅ Responded: {response.service_data.session_name}")
    except TimeoutException:
        print("⏱️ Timeout")
    except NegativeResponseException as e:
        print(f"❌ Negative Response: {e}")
    except InvalidResponseException as e:
        print(f"❌ Invalid Response: {e}")
    except Exception as e:
        print(f"❌ Error: {type(e).__name__}: {e}")

