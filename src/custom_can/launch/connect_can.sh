#!/bin/bash

# Ensure CAN interface is down before setting up
sudo ip link set down can0
sudo ip link set down can1
sudo ip link set down can2


# Set up the CAN interface with appropriate bitrate (adjust if needed)
sudo ip link set can0 type can bitrate 500000
sudo ip link set can1 type can bitrate 500000
sudo ip link set can2 type can bitrate 500000


# Bring up the CAN interface
sudo ip link set up can0
sudo ip link set up can1
sudo ip link set up can2


# Confirm the interface is active
#ip -details -statistics link show can1 
 


