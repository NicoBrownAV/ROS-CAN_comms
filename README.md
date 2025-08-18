# ROS-CAN_comms
ROS1 package for CAN Bus communications

## Dependencies
1. ROS Noetic - **https://wiki.ros.org/noetic/Installation/Ubuntu**
2. Other tools

       sudo apt update
       sudo apt install can-utils
       pip install install cantool

## Installtion
    mkdir can_ws &&
    cd can_ws && git clone https://github.com/NicoBrownAV/ROS-CAN_comms.git &&
    catkin_make

## Source in terminal
    source devel/setup.bash

## Source in home dir .bashrc file (at bottom of file)
    source ~/can_ws/devel/setup.bash
