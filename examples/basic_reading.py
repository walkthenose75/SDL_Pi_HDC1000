#!/usr/bin/env python3
"""
Example: Read temperature and humidity from HDC1000/HDC1080 sensor.

Wiring:
    Sensor VCC -> Pi 3.3V (Pin 1)
    Sensor GND -> Pi GND  (Pin 6)
    Sensor SDA -> Pi SDA  (Pin 3)
    Sensor SCL -> Pi SCL  (Pin 5)

Prerequisites:
    - I2C enabled (sudo raspi-config -> Interface Options -> I2C)
    - Sensor connected to I2C bus 1 at address 0x40
"""

import time
import SDL_Pi_HDC1000


def main():
    with SDL_Pi_HDC1000.SDL_Pi_HDC1000() as sensor:
        # Print device info
        print("HDC1000/HDC1080 Sensor Example")
        print(f"  Manufacturer ID: 0x{sensor.readManufacturerID():04X}")
        print(f"  Device ID:       0x{sensor.readDeviceID():04X}")
        print(f"  Serial Number:   0x{sensor.readSerialNumber():012X}")
        print(f"  Battery OK:      {sensor.readBatteryStatus()}")
        print()

        # Continuous readings
        try:
            while True:
                temp = sensor.readTemperature()
                hum = sensor.readHumidity()
                print(f"  Temperature: {temp:6.2f} °C  |  Humidity: {hum:5.2f} %")
                time.sleep(3.0)
        except KeyboardInterrupt:
            print("\nStopped.")


if __name__ == "__main__":
    main()
