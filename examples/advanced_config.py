#!/usr/bin/env python3
"""
Example: Demonstrate heater control and resolution changes.

The on-chip heater can remove condensation from the sensor element.
Lower resolution means faster measurements at the cost of precision.
"""

import time
import SDL_Pi_HDC1000


def main():
    with SDL_Pi_HDC1000.SDL_Pi_HDC1000() as sensor:
        print("=== Resolution Demo ===\n")

        # Default 14-bit reading
        print("14-bit resolution (default):")
        print(f"  Temp: {sensor.readTemperature():.2f} °C")
        print(f"  Hum:  {sensor.readHumidity():.2f} %\n")

        # Switch to lower resolution (faster)
        sensor.setTemperatureResolution(
            SDL_Pi_HDC1000.HDC1000_CONFIG_TEMPERATURE_RESOLUTION_11BIT
        )
        sensor.setHumidityResolution(
            SDL_Pi_HDC1000.HDC1000_CONFIG_HUMIDITY_RESOLUTION_8BIT
        )
        print("11-bit temp / 8-bit humidity (faster, less precise):")
        print(f"  Temp: {sensor.readTemperature():.2f} °C")
        print(f"  Hum:  {sensor.readHumidity():.2f} %\n")

        # Restore defaults
        sensor.setTemperatureResolution(
            SDL_Pi_HDC1000.HDC1000_CONFIG_TEMPERATURE_RESOLUTION_14BIT
        )
        sensor.setHumidityResolution(
            SDL_Pi_HDC1000.HDC1000_CONFIG_HUMIDITY_RESOLUTION_14BIT
        )

        print("=== Heater Demo ===\n")

        print(f"  Config before heater: 0x{sensor.readConfigRegister():04X}")
        sensor.turnHeaterOn()
        print(f"  Config with heater:   0x{sensor.readConfigRegister():04X}")
        time.sleep(2.0)
        sensor.turnHeaterOff()
        print(f"  Config after heater:  0x{sensor.readConfigRegister():04X}")
        print("\nDone.")


if __name__ == "__main__":
    main()
