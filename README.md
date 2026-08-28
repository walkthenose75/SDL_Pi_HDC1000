# SDL_Pi_HDC1000

Pure Python Raspberry Pi driver for the Texas Instruments HDC1000/HDC1080 temperature and humidity sensor.

Originally designed for the SwitchDoc Labs HDC1000/HDC1080 breakout board.

## Features

- Read temperature (°C) and relative humidity (%)
- Configurable measurement resolution (8/11/14-bit)
- On-chip heater control for condensation removal
- Read manufacturer ID, device ID, and serial number
- Battery voltage monitoring
- Context manager support for safe resource cleanup
- Multiple sensor instances on different I2C addresses

## Requirements

- Raspberry Pi (any model with I2C)
- Python 3.6+
- I2C enabled on the Pi (`sudo raspi-config` → Interface Options → I2C → Enable)

## Installation

```bash
git clone https://github.com/walkthenose75/SDL_Pi_HDC1000.git
cd SDL_Pi_HDC1000
```

## Wiring

Connect the HDC1000/HDC1080 breakout board to the Raspberry Pi I2C bus:

| Sensor Pin | Pi Pin | Description |
|------------|--------|-------------|
| VCC | 3.3V (Pin 1) | Power |
| GND | GND (Pin 6) | Ground |
| SDA | SDA (Pin 3) | I2C Data |
| SCL | SCL (Pin 5) | I2C Clock |

Default I2C address: `0x40`

## Usage

### Basic reading

```python
import SDL_Pi_HDC1000

sensor = SDL_Pi_HDC1000.SDL_Pi_HDC1000()

print(f"Temperature: {sensor.readTemperature():.1f} °C")
print(f"Humidity: {sensor.readHumidity():.1f} %")

sensor.close()
```

### Using context manager (recommended)

```python
import SDL_Pi_HDC1000

with SDL_Pi_HDC1000.SDL_Pi_HDC1000() as sensor:
    print(f"Temperature: {sensor.readTemperature():.1f} °C")
    print(f"Humidity: {sensor.readHumidity():.1f} %")
```

### Custom I2C address

```python
sensor = SDL_Pi_HDC1000.SDL_Pi_HDC1000(twi=1, addr=0x41)
```

### Change measurement resolution

```python
import SDL_Pi_HDC1000

with SDL_Pi_HDC1000.SDL_Pi_HDC1000() as sensor:
    # Set humidity to 8-bit (faster, less precise)
    sensor.setHumidityResolution(SDL_Pi_HDC1000.HDC1000_CONFIG_HUMIDITY_RESOLUTION_8BIT)

    # Set temperature to 11-bit
    sensor.setTemperatureResolution(SDL_Pi_HDC1000.HDC1000_CONFIG_TEMPERATURE_RESOLUTION_11BIT)
```

### Heater control

The on-chip heater can remove condensation from the sensor element:

```python
sensor.turnHeaterOn()
# wait a few seconds
sensor.turnHeaterOff()
```

## API Reference

| Method | Returns | Description |
|--------|---------|-------------|
| `readTemperature()` | `float` | Temperature in °C |
| `readHumidity()` | `float` | Relative humidity in % |
| `readConfigRegister()` | `int` | Raw 16-bit config register |
| `turnHeaterOn()` | — | Enable on-chip heater |
| `turnHeaterOff()` | — | Disable on-chip heater |
| `setHumidityResolution(res)` | — | Set humidity resolution (8/11/14-bit) |
| `setTemperatureResolution(res)` | — | Set temperature resolution (11/14-bit) |
| `readBatteryStatus()` | `bool` | `True` if battery > 2.8V |
| `readManufacturerID()` | `int` | Manufacturer ID (0x5449 = TI) |
| `readDeviceID()` | `int` | Device ID (0x1000 = HDC1000) |
| `readSerialNumber()` | `int` | Unique 48-bit serial number |
| `close()` | — | Close I2C file handles |

## Running the test script

```bash
python3 testHDC1000.py
```

This will print sensor IDs, test configuration changes, and loop printing temperature/humidity every 3 seconds.

## Changelog

- **v2.0** — Full refactor: bug fixes (battery status, serial number, global state, addr param), added context manager, error handling, docstrings, consistent style
- **v1.1** — Fixed accuracy problem, added serial/manufacturer/device ID reads
- **v1.0** — Initial release (January 2017)

## Examples

See the [`examples/`](examples/) directory for runnable scripts:

- **[basic_reading.py](examples/basic_reading.py)** — Read temperature and humidity in a loop
- **[advanced_config.py](examples/advanced_config.py)** — Change resolution and toggle the heater

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for development setup, testing, and submission guidelines.

## Acknowledgments

Forked from [switchdoclabs/SDL_Pi_HDC1000](https://github.com/switchdoclabs/SDL_Pi_HDC1000).

## License

MIT — see [LICENSE](LICENSE) for details.
