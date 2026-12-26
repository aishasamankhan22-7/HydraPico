# Pico-to-PC Soil Telemetry


![Raspberry Pi Pico 2 and capacitive soil moisture sensor connection diagram](../assets/demo.png)


## 1. Copy the firmware to the Pico

The sample firmware is [`main.py`](../samples/pico_to_pc_soil_telemetry/firmware/main.py).

1. Connect the Pico to your computer and open Thonny.
2. In Thonny, open `main.py` from `samples/pico_to_pc_soil_telemetry/firmware/`.
3. Save the file to the Pico, not to your computer. In Thonny, choose **File → Save copy...**, select **Raspberry Pi Pico** as the destination, and save it as `main.py` in the device's root directory.
4. Disconnect the Pico after the file has been copied.

## 2. Start the PC HUD, then connect the Pico

With the Pico disconnected, open a terminal at the repository root and install the host dependencies:

```bash
python3 -m pip install -r samples/pico_to_pc_soil_telemetry/host/requirements.txt
```

Start the HUD:

```bash
python3 samples/pico_to_pc_soil_telemetry/host/serial_hud.py
```

Once the HUD is running, plug in the programmed Pico. The HUD reads moisture data from `/dev/ttyACM0` at 115200 baud. If your Pico appears on a different serial port, update the `PORT` value near the top of `serial_hud.py` before starting the HUD.