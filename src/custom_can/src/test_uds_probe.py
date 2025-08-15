#!/usr/bin/env python3

import can
import isotp
from udsoncan.connections import PythonIsoTpConnection
from udsoncan.client import Client
from udsoncan.services import (
    DiagnosticSessionControl,
    ReadDataByIdentifier,
    ReadDTCInformation
)
from udsoncan.exceptions import *

can_interface = 'can1'
tx_id = 0x7E4
rx_id = tx_id + 8

try:
    print(f"🔧 Connecting to ECU at 0x{tx_id:X} via {can_interface}...")

    bus = can.interface.Bus(channel=can_interface, interface='socketcan')
    tp_addr = isotp.Address(isotp.AddressingMode.Normal_11bits, txid=tx_id, rxid=rx_id)
    conn = PythonIsoTpConnection(bus, tp_addr)

    with Client(conn, request_timeout=2.0) as client:
        print("🔄 Trying default diagnostic session (0x10 01)...")
        try:
            response = client.change_session(DiagnosticSessionControl.Session.defaultSession)
            print(f"✅ Default session: {response.service_data.session_name}")
        except NegativeResponseException as e:
            print(f"❌ Negative response to 0x10 01: {e.response.code_name}")
        except Exception as e:
            print(f"❌ Error in default session: {e}")

        print("🔄 Trying extended diagnostic session (0x10 03)...")
        try:
            response = client.change_session(DiagnosticSessionControl.Session.extendedDiagnosticSession)
            print(f"✅ Extended session: {response.service_data.session_name}")
        except NegativeResponseException as e:
            print(f"❌ Negative response to 0x10 03: {e.response.code_name}")
        except Exception as e:
            print(f"❌ Error in extended session: {e}")

        print("📦 Trying to read DTCs (0x19)...")
        try:
            response = client.read_dtc_information(ReadDTCInformation.Subfunction.reportNumberOfDTCByStatusMask, 0xFF)
            print(f"✅ DTC count: {response.service_data.dtc_count}")
        except NegativeResponseException as e:
            print(f"❌ Negative response to DTC request: {e.response.code_name}")
        except Exception as e:
            print(f"❌ Error reading DTCs: {e}")

        print("🔍 Trying to read VIN (0x22 F190)...")
        try:
            response = client.read_data_by_identifier(0xF190)
            print(f"✅ VIN: {response.service_data}")
        except NegativeResponseException as e:
            print(f"❌ Negative response to VIN request: {e.response.code_name}")
        except Exception as e:
            print(f"❌ Error reading VIN: {e}")

except Exception as e:
    print(f"🚫 General failure: {e}")