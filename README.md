# HydraPico
A pixel-art soil moisture monitor born from a 2 AM doomscroll: because instead of just going to sleep or watering my plant, I obviously needed a live RP2350 telemetry pipeline to do it for me.

# Pre-requisites 
- A human
- Ubuntu 20.04
- python 3.12
- Rasberry pi pico 2
- Breadboard 
- Soil sensor [recommended](https://www.flyrobo.in/capacitive-soil-moisture-sensor-v2.0?tracking=ads&tracking=4a9a9a&gad_source=1&gad_campaignid=17426303996&gbraid=0AAAAAC6AkE_zPQ4GSJwAhV90g0LBSPpZ2&gclid=Cj0KCQiAorPZBhDGARIsALE1dIZXbFBvxOVGKtbEa7j5IqhJuD0K5voDFXM6V-1l7ckF-4C0Lawpzu0aAulpEALw_wcB) 
- male to male jumper wire
- micro usb cable
- thonny ide (optional)

# Setup

## RP2350 MicroPython firmware

Download the latest MicroPython .uf2 build for Raspberry Pi Pico 2 (RP2350) from the [official MicroPython](https://micropython.org/download/RPI_PICO2/) downloads page

> for more information look into this [source](https://www.raspberrypi.com/documentation/microcontrollers/micropython.html#what-is-micropython)

## Mount the Pico 2 as a USB drive

Unplug the Pico 2, hold down the BOOTSEL button, plug the USB cable back in, and release BOOTSEL.

## Flash the UF2 file

```bash
cp ~/<downloaded_micropython>.uf2 /media/<path_to_raspberry_pi_pico>/RP2350/ && sync
```

## Confirm MicroPython in Thonny

Open Thonny, check the bottom-right interpreter selector (MicroPython on RP2350 / /dev/ttyACM0)

> Note: if you don't see the interpreter its because of permission issue so try the below steps

```bash 
sudo groupadd dialout
sudo usermod -aG dialout "$USER"
#reboot after this for the changes to take effect
```

## Samples

- [pico to pc soil telemetry](./docs/pico_to_pc_soil_telemetry.md)
