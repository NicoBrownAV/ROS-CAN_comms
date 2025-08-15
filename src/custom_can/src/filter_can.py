#!/usr/bin/env python3

import binascii

last_payload = {}

def is_active(can_id, data):
    """Check if CAN ID has a changing value."""
    global last_payload
    if can_id not in last_payload or last_payload[can_id] != data:
        last_payload[can_id] = data
        return True
    return False

def display_binary(data):
    """Convert bytearray to binary string."""
    return ' '.join(format(byte, '08b') for byte in data)

def process_frame(frame):
    can_id = frame.arbitration_id
    data = frame.data
    if is_active(can_id, data):
        print(f"Active ID: {hex(can_id)} | Binary: {display_binary(data)}")

