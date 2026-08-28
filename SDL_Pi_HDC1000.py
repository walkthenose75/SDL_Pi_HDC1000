#
# SDL_Pi_HDC1000
# Raspberry Pi Driver for the SwitchDoc Labs HDC1000 Breakout Board
#
# SwitchDoc Labs
# January 2017
#
# Version 2.0

import array
import time
import io
import fcntl

# I2C Address
HDC1000_ADDRESS = 0x40

# Registers
HDC1000_TEMPERATURE_REGISTER = 0x00
HDC1000_HUMIDITY_REGISTER = 0x01
HDC1000_CONFIGURATION_REGISTER = 0x02
HDC1000_MANUFACTURERID_REGISTER = 0xFE
HDC1000_DEVICEID_REGISTER = 0xFF
HDC1000_SERIALIDHIGH_REGISTER = 0xFB
HDC1000_SERIALIDMID_REGISTER = 0xFC
HDC1000_SERIALIDBOTTOM_REGISTER = 0xFD

# Configuration Register Bits
HDC1000_CONFIG_RESET_BIT = 0x8000
HDC1000_CONFIG_HEATER_ENABLE = 0x2000
HDC1000_CONFIG_ACQUISITION_MODE = 0x1000
HDC1000_CONFIG_BATTERY_STATUS = 0x0800
HDC1000_CONFIG_TEMPERATURE_RESOLUTION = 0x0400
HDC1000_CONFIG_HUMIDITY_RESOLUTION_HBIT = 0x0200
HDC1000_CONFIG_HUMIDITY_RESOLUTION_LBIT = 0x0100

HDC1000_CONFIG_TEMPERATURE_RESOLUTION_14BIT = 0x0000
HDC1000_CONFIG_TEMPERATURE_RESOLUTION_11BIT = 0x0400

HDC1000_CONFIG_HUMIDITY_RESOLUTION_14BIT = 0x0000
HDC1000_CONFIG_HUMIDITY_RESOLUTION_11BIT = 0x0100
HDC1000_CONFIG_HUMIDITY_RESOLUTION_8BIT = 0x0200

I2C_SLAVE = 0x0703


class SDL_Pi_HDC1000:
    def __init__(self, twi=1, addr=HDC1000_ADDRESS):
        self._addr = addr
        self._fr = io.open("/dev/i2c-" + str(twi), "rb", buffering=0)
        self._fw = io.open("/dev/i2c-" + str(twi), "wb", buffering=0)

        # set device address
        fcntl.ioctl(self._fr, I2C_SLAVE, self._addr)
        fcntl.ioctl(self._fw, I2C_SLAVE, self._addr)
        time.sleep(0.015)  # 15ms startup time

        # Temperature & Humidity enabled, Resolution = 14-bits, Heater off
        config = HDC1000_CONFIG_ACQUISITION_MODE
        self._write_config(config)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False

    def close(self):
        """Close I2C file handles."""
        if self._fr:
            self._fr.close()
            self._fr = None
        if self._fw:
            self._fw.close()
            self._fw = None

    def _read_register(self, register, wait=0.0625):
        """Read a 16-bit value from the specified register."""
        s = bytearray([register])
        self._fw.write(s)
        time.sleep(wait)
        data = self._fr.read(2)
        if len(data) != 2:
            raise IOError("Failed to read 2 bytes from register 0x{:02X}".format(register))
        buf = array.array('B', data)
        return (buf[0] << 8) | buf[1]

    def _write_config(self, config):
        """Write a 16-bit config value to the configuration register."""
        s = bytearray([HDC1000_CONFIGURATION_REGISTER, config >> 8, config & 0xFF])
        self._fw.write(s)
        time.sleep(0.015)

    def readTemperature(self):
        """Read temperature in degrees Celsius."""
        raw = self._read_register(HDC1000_TEMPERATURE_REGISTER)
        return (raw / 65536.0) * 165.0 - 40.0

    def readHumidity(self):
        """Read relative humidity as a percentage."""
        time.sleep(0.015)
        raw = self._read_register(HDC1000_HUMIDITY_REGISTER)
        return (raw / 65536.0) * 100.0

    def readConfigRegister(self):
        """Read the current configuration register value."""
        return self._read_register(HDC1000_CONFIGURATION_REGISTER)

    def turnHeaterOn(self):
        """Enable the on-chip heater."""
        config = self.readConfigRegister()
        config = config | HDC1000_CONFIG_HEATER_ENABLE
        self._write_config(config)

    def turnHeaterOff(self):
        """Disable the on-chip heater."""
        config = self.readConfigRegister()
        config = config & ~HDC1000_CONFIG_HEATER_ENABLE
        self._write_config(config)

    def setHumidityResolution(self, resolution):
        """Set humidity measurement resolution."""
        config = self.readConfigRegister()
        config = (config & ~0x0300) | resolution
        self._write_config(config)

    def setTemperatureResolution(self, resolution):
        """Set temperature measurement resolution."""
        config = self.readConfigRegister()
        config = (config & ~0x0400) | resolution
        self._write_config(config)

    def readBatteryStatus(self):
        """Read battery status. Returns True if battery voltage > 2.8V."""
        config = self.readConfigRegister()
        return (config & HDC1000_CONFIG_BATTERY_STATUS) == 0

    def readManufacturerID(self):
        """Read the manufacturer ID (expected: 0x5449 for TI)."""
        return self._read_register(HDC1000_MANUFACTURERID_REGISTER)

    def readDeviceID(self):
        """Read the device ID (expected: 0x1000 for HDC1000)."""
        return self._read_register(HDC1000_DEVICEID_REGISTER)

    def readSerialNumber(self):
        """Read the 40-bit unique serial number."""
        high = self._read_register(HDC1000_SERIALIDHIGH_REGISTER)
        mid = self._read_register(HDC1000_SERIALIDMID_REGISTER)
        low = self._read_register(HDC1000_SERIALIDBOTTOM_REGISTER)
        return (high << 32) | (mid << 16) | low
