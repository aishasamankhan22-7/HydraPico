from machine import ADC, Pin
import time

soil = ADC(Pin(26))          # Physical pin 31 / GP26 / ADC0
led = Pin("LED", Pin.OUT)    # Onboard LED (GP25)

DRY_RAW = 54541
WET_RAW = 30151
WATER_THRESHOLD = 30.0

def read_raw_avg(samples=16, delay_s=0.02):
    total = 0
    for _ in range(samples):
        total += soil.read_u16()
        time.sleep(delay_s)
    return total // samples

while True:
    raw = read_raw_avg()
    if DRY_RAW == WET_RAW:
        pct = 0.0
    else:
        pct = (DRY_RAW - raw) / (DRY_RAW - WET_RAW) * 100.0
        pct = max(0.0, min(100.0, pct))

    led.value(1 if pct < WATER_THRESHOLD else 0)
    print(f"moisture={pct:.1f}")
    time.sleep(0.5)

