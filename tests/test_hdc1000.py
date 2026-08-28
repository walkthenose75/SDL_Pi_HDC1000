"""Unit tests for SDL_Pi_HDC1000 driver with mocked I2C."""

import sys
import array
import struct
from unittest.mock import patch, MagicMock, call
import pytest

# fcntl is Linux-only; provide a mock for cross-platform testing
if "fcntl" not in sys.modules:
    sys.modules["fcntl"] = MagicMock()

import SDL_Pi_HDC1000


@pytest.fixture
def mock_i2c():
    """Create a sensor instance with mocked I2C file handles."""
    with patch("io.open") as mock_open, \
         patch("fcntl.ioctl") as mock_ioctl:
        mock_fr = MagicMock()
        mock_fw = MagicMock()
        mock_open.side_effect = [mock_fr, mock_fw]

        sensor = SDL_Pi_HDC1000.SDL_Pi_HDC1000(twi=1, addr=0x40)

        yield sensor, mock_fr, mock_fw, mock_ioctl


def _encode_16bit(value):
    """Encode a 16-bit integer as 2 bytes (big-endian)."""
    return bytes([(value >> 8) & 0xFF, value & 0xFF])


class TestInit:
    def test_uses_correct_i2c_bus(self):
        with patch("io.open") as mock_open, \
             patch("fcntl.ioctl"):
            mock_open.return_value = MagicMock()
            SDL_Pi_HDC1000.SDL_Pi_HDC1000(twi=2, addr=0x40)

            calls = mock_open.call_args_list
            assert "/dev/i2c-2" in calls[0][0][0]
            assert "/dev/i2c-2" in calls[1][0][0]

    def test_uses_custom_address(self):
        with patch("io.open") as mock_open, \
             patch("fcntl.ioctl") as mock_ioctl:
            mock_open.return_value = MagicMock()
            SDL_Pi_HDC1000.SDL_Pi_HDC1000(twi=1, addr=0x41)

            ioctl_calls = mock_ioctl.call_args_list
            for c in ioctl_calls:
                assert c[0][2] == 0x41

    def test_writes_initial_config(self, mock_i2c):
        sensor, mock_fr, mock_fw, _ = mock_i2c
        # Constructor should write config register with ACQUISITION_MODE
        config_write = mock_fw.write.call_args_list[0][0][0]
        assert config_write[0] == SDL_Pi_HDC1000.HDC1000_CONFIGURATION_REGISTER
        assert config_write[1] == (SDL_Pi_HDC1000.HDC1000_CONFIG_ACQUISITION_MODE >> 8)


class TestTemperature:
    def test_read_temperature_0c(self, mock_i2c):
        sensor, mock_fr, mock_fw, _ = mock_i2c
        # 0°C = (raw / 65536) * 165 - 40 → raw = (40/165) * 65536 ≈ 15888
        raw = int((40.0 / 165.0) * 65536)
        mock_fr.read.return_value = _encode_16bit(raw)

        temp = sensor.readTemperature()
        assert abs(temp - 0.0) < 0.1

    def test_read_temperature_25c(self, mock_i2c):
        sensor, mock_fr, mock_fw, _ = mock_i2c
        # 25°C → raw = (65/165) * 65536 ≈ 25206
        raw = int((65.0 / 165.0) * 65536)
        mock_fr.read.return_value = _encode_16bit(raw)

        temp = sensor.readTemperature()
        assert abs(temp - 25.0) < 0.1

    def test_read_temperature_minus40(self, mock_i2c):
        sensor, mock_fr, mock_fw, _ = mock_i2c
        mock_fr.read.return_value = _encode_16bit(0x0000)

        temp = sensor.readTemperature()
        assert abs(temp - (-40.0)) < 0.01


class TestHumidity:
    def test_read_humidity_50_percent(self, mock_i2c):
        sensor, mock_fr, mock_fw, _ = mock_i2c
        # 50% → raw = 0.5 * 65536 = 32768
        mock_fr.read.return_value = _encode_16bit(32768)

        hum = sensor.readHumidity()
        assert abs(hum - 50.0) < 0.1

    def test_read_humidity_100_percent(self, mock_i2c):
        sensor, mock_fr, mock_fw, _ = mock_i2c
        mock_fr.read.return_value = _encode_16bit(0xFFFF)

        hum = sensor.readHumidity()
        assert abs(hum - 100.0) < 0.1

    def test_read_humidity_0_percent(self, mock_i2c):
        sensor, mock_fr, mock_fw, _ = mock_i2c
        mock_fr.read.return_value = _encode_16bit(0x0000)

        hum = sensor.readHumidity()
        assert abs(hum - 0.0) < 0.01


class TestHeater:
    def test_heater_on_sets_bit(self, mock_i2c):
        sensor, mock_fr, mock_fw, _ = mock_i2c
        # readConfigRegister returns 0x1000 (acquisition mode only)
        mock_fr.read.return_value = _encode_16bit(0x1000)

        sensor.turnHeaterOn()

        last_write = mock_fw.write.call_args[0][0]
        config_written = (last_write[1] << 8) | last_write[2]
        assert config_written & SDL_Pi_HDC1000.HDC1000_CONFIG_HEATER_ENABLE

    def test_heater_off_clears_bit(self, mock_i2c):
        sensor, mock_fr, mock_fw, _ = mock_i2c
        # readConfigRegister returns 0x3000 (acquisition + heater)
        mock_fr.read.return_value = _encode_16bit(0x3000)

        sensor.turnHeaterOff()

        last_write = mock_fw.write.call_args[0][0]
        config_written = (last_write[1] << 8) | last_write[2]
        assert not (config_written & SDL_Pi_HDC1000.HDC1000_CONFIG_HEATER_ENABLE)


class TestBatteryStatus:
    def test_battery_ok(self, mock_i2c):
        sensor, mock_fr, mock_fw, _ = mock_i2c
        # Bit 11 clear = battery OK
        mock_fr.read.return_value = _encode_16bit(0x1000)

        assert sensor.readBatteryStatus() is True

    def test_battery_low(self, mock_i2c):
        sensor, mock_fr, mock_fw, _ = mock_i2c
        # Bit 11 set = battery low
        mock_fr.read.return_value = _encode_16bit(0x1800)

        assert sensor.readBatteryStatus() is False


class TestIDs:
    def test_manufacturer_id(self, mock_i2c):
        sensor, mock_fr, mock_fw, _ = mock_i2c
        mock_fr.read.return_value = _encode_16bit(0x5449)

        assert sensor.readManufacturerID() == 0x5449

    def test_device_id(self, mock_i2c):
        sensor, mock_fr, mock_fw, _ = mock_i2c
        mock_fr.read.return_value = _encode_16bit(0x1000)

        assert sensor.readDeviceID() == 0x1000


class TestSerialNumber:
    def test_serial_number_concatenation(self, mock_i2c):
        sensor, mock_fr, mock_fw, _ = mock_i2c
        # Three 16-bit reads: 0xAABB, 0xCCDD, 0xEEFF
        mock_fr.read.side_effect = [
            _encode_16bit(0xAABB),
            _encode_16bit(0xCCDD),
            _encode_16bit(0xEEFF),
        ]

        serial = sensor.readSerialNumber()
        expected = (0xAABB << 32) | (0xCCDD << 16) | 0xEEFF
        assert serial == expected


class TestContextManager:
    def test_close_called_on_exit(self):
        with patch("io.open") as mock_open, \
             patch("fcntl.ioctl"):
            mock_fr = MagicMock()
            mock_fw = MagicMock()
            mock_open.side_effect = [mock_fr, mock_fw]

            with SDL_Pi_HDC1000.SDL_Pi_HDC1000() as sensor:
                pass

            mock_fr.close.assert_called_once()
            mock_fw.close.assert_called_once()


class TestErrorHandling:
    def test_short_read_raises(self, mock_i2c):
        sensor, mock_fr, mock_fw, _ = mock_i2c
        mock_fr.read.return_value = b'\x00'  # Only 1 byte

        with pytest.raises(IOError):
            sensor.readTemperature()
