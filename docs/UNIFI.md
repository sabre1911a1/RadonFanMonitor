# UniFi Protect and water-column configuration

The original Pico W, MPRLS, BME280 and wiring are unchanged. Keep existing calibrated settings.json. Positive suction = (ambient - pipe - offset) / 2.49089 inH2O. Raw pressures and stored calibration remain in hPa. Compare the result with the existing manometer; do not interpret suction as radon concentration.

Optional settings:
- minimum_suction_inh2o: null (existing percent-of-baseline behavior), or a positive absolute minimum below calibrated baseline. This takes precedence over alarm_loss_percent; effective loss must be 1–100%.
- hysteresis_inh2o: null (legacy hysteresis_hpa), or a nonnegative water-column recovery margin smaller than the loss margin.
- unifi_enabled: false by default.
- unifi_api_key: private Protect integration key.
- unifi_low_suction_url: required when enabled.
- unifi_sensor_fault_url and unifi_recovery_url: optional separate HTTPS trigger URLs.
- unifi_ca_file: optional path to trusted CA PEM on CIRCUITPY.

In Protect's local Alarm Manager, create webhook-triggered alarms with the desired notification actions and copy their trigger URLs. Generate a Protect integration API key. Example local URL: https://protect.example.net/proxy/protect/integration/v1/alarm-manager/webhook/radon-low. Use a hostname matching the certificate and configure a trusted CA if necessary. Do not disable TLS verification. Install CircuitPython 9.x compatible adafruit_requests and dependencies. Keep the key and settings.json private. See https://developer.ui.com/protect . Verify local webhook support on the installed Protect version.

Test each URL from a trusted workstation using curl with a valid CA, POST and X-API-Key header; then test on Pico. No payload required. An accepted HTTP response means the trigger was accepted, not that a human received the notification.

Events are queued in RAM on entry into low-suction alarm or monitor fault, and on subsequent return to NORMAL. Acknowledging the buzzer does not suppress notification generation. Wi-Fi outage delays delivery; the eight-event FIFO drops its oldest event if full and is lost on reset. Failed requests retry every 30 seconds; ambiguous failures can duplicate notifications. Dashboard/JSON expose last result and queue count, not secrets. HTTPS is synchronous; a two-second socket timeout is not a hard whole-request deadline. The existing watchdog may reset on a stalled network operation. Notifications are attempted during silent intervals, so a very short alarm repeat interval can prevent delivery. Use the default 15-second repeat interval.

Commissioning:
1. Back up device, retain local mechanical manometer and required alarms. Check zero and baseline against manometer across temperatures.
2. With notifications disabled verify the original buzzer, web dashboard, sensor-fault and recovery behavior.
3. Enable notifications and safely simulate low suction by exposing the sensor to room air, restoring the sealed tubing afterward; verify alarm and recovery notifications. Account for existing averaging and delay.
4. Simulate a sensor disconnect with power off; test fault and recovery. Check watchdog reset reason and free heap.
5. Interrupt Wi-Fi and Protect reachability; verify the audible alarm remains functional, queued messages retry, and client-offline notifications work independently in UniFi Network. Test wrong CA and rejected API key.
6. Test power loss separately; the Pico cannot notify when unpowered. Do not rely on this supplemental monitor as a certified safety instrument.

Hardware and live Protect tests are required before deployment. No high-suction alarm is introduced: the existing calibrated low-suction threshold is preserved.
