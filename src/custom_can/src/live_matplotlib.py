#!/usr/bin/env python3

import rospy
import matplotlib.pyplot as plt
from can_utils import CANSignalListener, list_can_topics

def main():
    rospy.init_node("live_can_plot", anonymous=True)

    print("\nAvailable CAN topics:")
    can_topics = list_can_topics()
    for interface, signals in can_topics.items():
        for signal in signals:
            print(f"  /{interface}/{signal}")

    topic = input("\nEnter the full topic name to plot (e.g., /can0/Speed): ").strip()
    if not topic:
        print("No topic provided. Exiting.")
        return

    # Extract signal name for legend
    parts = topic.strip("/").split("/")
    signal_name = parts[-1] if len(parts) == 2 else topic

    print(f"\nPlotting topic: {topic}")
    listener = CANSignalListener(topic, max_len=1000)

    plt.ion()
    fig, ax = plt.subplots()
    line, = ax.plot([], [], label=signal_name)
    ax.set_title("Live CAN Signal Plot")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Value")
    ax.legend(loc="upper left")

    rate = rospy.Rate(10)  # 10 Hz update

    
    
    while not rospy.is_shutdown():
        x, y = listener.get_latest()
        if x and y:
            line.set_xdata(x)
            line.set_ydata(y)
            ax.relim()
            ax.autoscale_view()
            fig.canvas.draw()
            fig.canvas.flush_events()

        rate.sleep()

if __name__ == "__main__":
    main()

