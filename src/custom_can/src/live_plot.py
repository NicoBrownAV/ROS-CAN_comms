#!/usr/bin/env python3

import rospy
import pyqtgraph as pg
from pyqtgraph.Qt import QtWidgets, QtCore
from custom_can.msg import CustomCANSignal
from collections import deque
import sys

pg.setConfigOption('background', 'w')  # white background
pg.setConfigOption('foreground', 'k')  # black text/lines

class LiveCANPlot(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Live CAN Plot")

        # Layout
        self.central_widget = QtWidgets.QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QtWidgets.QVBoxLayout(self.central_widget)

        # Dropdown for topics
        self.topic_dropdown = QtWidgets.QComboBox()
        self.topic_dropdown.currentIndexChanged.connect(self.change_topic)
        self.layout.addWidget(self.topic_dropdown)

        # Plot
        self.plot_widget = pg.PlotWidget(title="CAN Signal")
        self.plot_curve = self.plot_widget.plot([], [], pen='b')
        self.layout.addWidget(self.plot_widget)

        # ROS buffers
        self.data = deque(maxlen=1000)
        self.timestamps = deque(maxlen=1000)
        self.current_sub = None

        # Load topics
        self.load_can_topics()

        # Timer to update plot
        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self.update_plot)
        self.timer.start(100)  # 10 Hz

    def load_can_topics(self):
        """Search for available CAN signal topics and populate the dropdown."""
        topics = rospy.get_published_topics()
        can_topics = []
        for topic, msg_type in topics:
            if topic.startswith("/can") and msg_type == "custom_can/CustomCANSignal":
                can_topics.append(topic)
        can_topics.sort()
        self.topic_dropdown.addItems(can_topics)

    def change_topic(self, index):
        """Triggered when user selects a new topic from dropdown."""
        if self.current_sub:
            self.current_sub.unregister()

        topic = self.topic_dropdown.currentText()
        self.data.clear()
        self.timestamps.clear()
        self.current_sub = rospy.Subscriber(topic, CustomCANSignal, self.callback)
        self.plot_widget.setTitle(topic)

    def callback(self, msg):
        self.timestamps.append(msg.header.stamp.to_sec())
        self.data.append(float(msg.decimal_data))

    def update_plot(self):
        if self.timestamps and self.data:
            try:
                self.plot_curve.setData(
                    x=list(self.timestamps),
                    y=list(self.data)
                )
            except Exception as e:
                rospy.logwarn(f"Plotting failed: {e}")


def main():
    rospy.init_node("live_can_plot_qt", anonymous=True)

    app = QtWidgets.QApplication(sys.argv)
    win = LiveCANPlot()
    win.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()

