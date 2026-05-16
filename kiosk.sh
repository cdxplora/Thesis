#!/bin/bash
# Wait for Node-Red to fully start up
sleep 15

# Hide the mouse cursor after 5 seconds of inactivity
unclutter -idle 5 &

# Start Chromium in kiosk mode

chromium-browser --noerrdialogs --disable-infobars --kiosk http://localhost:1880/dashboard
