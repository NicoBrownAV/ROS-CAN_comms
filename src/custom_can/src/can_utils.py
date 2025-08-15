#!/usr/bin/env python3

import rospy

from collections import deque
from custom_can.msg import CustomCANSignal


class CANSignalListener:
    def __init__(self, topic_name, max_len=1000):
        self.topic_name = topic_name
        self.data = deque(maxlen=max_len)
        self.timestamps = deque(maxlen=max_len)
        self.sub = rospy.Subscriber(topic_name, CustomCANSignal, self.callback)

    def callback(self, msg):
        self.data.append(msg.decimal_data)
        self.timestamps.append(msg.header.stamp.to_sec())

    def get_latest(self, n=100):
        return list(self.timestamps)[-n:], list(self.data)[-n:]

    def get_all(self):
        return list(self.timestamps), list(self.data)
        

def list_can_topics():
    """Returns a dictionary of all available /canX/signal_name topics."""
    topics = rospy.get_published_topics()
    can_topics = {}
    for topic, _type in topics:
        if topic.startswith("/can") and _type == "custom_can/CustomCANSignal":
            parts = topic.strip("/").split("/")
            if len(parts) == 2:
                interface, signal = parts
                if interface not in can_topics:
                    can_topics[interface] = []
                can_topics[interface].append(signal)
    return can_topics
