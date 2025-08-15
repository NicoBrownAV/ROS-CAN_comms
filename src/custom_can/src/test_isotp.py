#!/usr/bin/env python3

import can
import isotp

bus = can.interface.Bus(channel='can1', interface='socketcan')
address = isotp.Address(isotp.AddressingMode.Normal_11bits, txid=0x7E0, rxid=0x7E8)
stack = isotp.CanStack(bus=bus, address=address)
print("✅ CanStack initialized successfully")


