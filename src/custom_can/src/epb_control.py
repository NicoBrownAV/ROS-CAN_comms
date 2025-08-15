#!/usr/bin/env python3
import can
import threading
import time

CAN_ID = 0x1F1
HZ = 500  # Send at 500Hz
INTERVAL = 1.0 / HZ

engaged_data = [0xA2, 0x0A, 0x00, 0x00, 0x18, 0x00, 0x00, 0x7A]
disengaged_data = [0xA2, 0x0A, 0x00, 0x00, 0x08, 0x00, 0x00, 0x7A]

class EPBSender:
    def __init__(self, channel='can0'):
        self.bus = can.interface.Bus(channel=channel, interface='socketcan')
        self.engaged = False
        self.running = True
        self.lock = threading.Lock()

    def build_msg(self, engaged):
        return can.Message(arbitration_id=CAN_ID,
                           data=engaged_data if engaged else disengaged_data,
                           is_extended_id=False)

    def loop_send(self):
        while self.running:
            with self.lock:
                msg = self.build_msg(self.engaged)
            try:
                self.bus.send(msg)
            except can.CanError:
                print("⚠️  CAN send failed")
            time.sleep(INTERVAL)

    def loop_input(self):
        print("\n🧭 EPB Command Input")
        print("  [e] Engage\n  [d] Disengage\n  [q] Quit\n")
        while self.running:
            cmd = input("Command (e/d/q): ").strip().lower()
            with self.lock:
                if cmd == 'e':
                    self.engaged = True
                    print("✅ Now sending: ENGAGED")
                elif cmd == 'd':
                    self.engaged = False
                    print("✅ Now sending: DISENGAGED")
                elif cmd == 'q':
                    self.running = False
                    print("🛑 Quitting...")
                else:
                    print("❌ Invalid input.")

    def start(self):
        send_thread = threading.Thread(target=self.loop_send)
        send_thread.start()
        self.loop_input()
        send_thread.join()
        print("👋 Done.")

if __name__ == "__main__":
    epb = EPBSender(channel='can0')
    epb.start()

