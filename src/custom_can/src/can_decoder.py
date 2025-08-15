#!/usr/bin/env python3

import rospy
import cantools
from can_msgs.msg import Frame
from custom_can.msg import CustomCANSignal
from cantools.database.can.signal import NamedSignalValue
from collections import defaultdict
import time

# === Load DBC files ===
dbc_files = [
    "/home/nic/ws_can/src/custom_can/storage/Chevy_Bolt_EV_DBC/chassis.dbc",
    "/home/nic/ws_can/src/custom_can/storage/Chevy_Bolt_EV_DBC/HV.dbc",
    "/home/nic/ws_can/src/custom_can/storage/Chevy_Bolt_EV_DBC/powertrain_expansion.dbc",
    "/home/nic/ws_can/src/custom_can/storage/Chevy_Bolt_EV_DBC/powertrain_generated.dbc"
]
db_list = [cantools.database.load_file(dbc) for dbc in dbc_files]

# === Caches ===
signal_publishers = {}
signal_stats = defaultdict(lambda: {"last_time": None, "count": 0, "rate": 0.0})

def decode_can_message(msg):
    for db in db_list:
        try:
            decoded = db.decode_message(msg.id, msg.data, decode_choices=True)
            metadata = db.get_message_by_frame_id(msg.id)
            return decoded, metadata
        except Exception:
            continue
    return None, None

def format_binary(data):
    return [format(b, '08b') for b in data]

def format_hex(data):
    return [f"0x{b:02X}" for b in data]

def update_rate(key, timestamp):
    stats = signal_stats[key]
    stats["count"] += 1
    if stats["last_time"]:
        dt = timestamp - stats["last_time"]
        rate = 1.0 / dt if dt > 0 else 0
        alpha = 0.2  # smoothing factor
        stats["rate"] = alpha * rate + (1 - alpha) * stats["rate"]
    stats["last_time"] = timestamp
    return stats["count"], stats["rate"]

def can_callback_with_interface(msg, interface):
    decoded_signals, metadata = decode_can_message(msg)
    timestamp = rospy.Time.now().to_sec()

    if decoded_signals and metadata:
        for signal in metadata.signals:
            signal_name = signal.name
            if signal_name not in decoded_signals:
                continue

            try:
                value = decoded_signals[signal_name]
                topic_name = f"/{interface}/{signal_name}"

                # Initialize publisher if needed
                if topic_name not in signal_publishers:
                    signal_publishers[topic_name] = rospy.Publisher(topic_name, CustomCANSignal, queue_size=10)

                count, rate = update_rate(topic_name, timestamp)

                msg_out = CustomCANSignal()
                msg_out.header.stamp = rospy.Time.now()
                msg_out.can_id = msg.id
                msg_out.dlc = msg.dlc
                msg_out.binary_data = format_binary(msg.data)
                msg_out.hex_data = format_hex(msg.data)
                msg_out.msg_count = count
                msg_out.msg_rate_hz = rate

                # Set value type
                if isinstance(value, NamedSignalValue):
                    msg_out.decimal_data = float(value.value)
                    msg_out.label_data = [str(value.name)]
                else:
                    msg_out.decimal_data = float(value)
                    msg_out.label_data = [""]

                # DBC metadata
                msg_out.signal_start_bit = signal.start
                msg_out.signal_length = signal.length
                msg_out.signal_factor = signal.scale
                msg_out.signal_offset = signal.offset
                msg_out.signal_min = signal.minimum or 0.0
                msg_out.signal_max = signal.maximum or 0.0

                signal_publishers[topic_name].publish(msg_out)

            except Exception as e:
                rospy.logwarn(f"Could not publish {signal_name} due to: {e}")

    else:
        # Unknown signal
        topic_name = f"/{interface}/unknown_{msg.id}"
        if topic_name not in signal_publishers:
            signal_publishers[topic_name] = rospy.Publisher(topic_name, CustomCANSignal, queue_size=10)

        count, rate = update_rate(topic_name, timestamp)

        msg_out = CustomCANSignal()
        msg_out.header.stamp = rospy.Time.now()
        msg_out.can_id = msg.id
        msg_out.dlc = msg.dlc
        msg_out.decimal_data = float(msg.data[0]) if msg.data else 0.0
        msg_out.binary_data = format_binary(msg.data)
        msg_out.hex_data = format_hex(msg.data)
        msg_out.label_data = [str(msg.id)]
        msg_out.msg_count = count
        msg_out.msg_rate_hz = int(rate)

        # Defaults
        msg_out.signal_start_bit = 0
        msg_out.signal_length = 0
        msg_out.signal_factor = 1.0
        msg_out.signal_offset = 0.0
        msg_out.signal_min = 0.0
        msg_out.signal_max = 0.0

        signal_publishers[topic_name].publish(msg_out)

def listener():
    rospy.init_node('dbc_can_decoder', anonymous=True)
    rospy.Subscriber("/can0_tx", Frame, lambda msg: can_callback_with_interface(msg, "can0"))
    rospy.Subscriber("/can1_tx", Frame, lambda msg: can_callback_with_interface(msg, "can1"))
    rospy.Subscriber("/can2_tx", Frame, lambda msg: can_callback_with_interface(msg, "can2"))
    rospy.spin()

if __name__ == "__main__":
    listener()

