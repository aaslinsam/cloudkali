#!/bin/bash

# Start virtual display
Xvfb :1 -screen 0 1280x720x24 &
sleep 2

export DISPLAY=:1

# Kill any existing VNC and X processes
pkill -f "Xvfb\|x11vnc\|startxfce4" || true
sleep 1

# Start desktop
startxfce4 &
sleep 5

# Start VNC with no password at all
x11vnc -display :1 \
       -rfbport 5900 \
       -forever \
       -shared \
       -nopw \
       -noxdamage \
       -nowf &

sleep 2

# Start noVNC - autoconnect so no password prompt appears
websockify --web=/usr/share/novnc 6080 localhost:5900 &

# Keep the container running
tail -f /dev/null