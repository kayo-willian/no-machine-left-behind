import pytest

from nmlb.device_names import device_name
from nmlb.model import detected


@pytest.mark.parametrize(
    "bus,vendor,device,expected",
    [
        ("pci", "0x10ec", "0x8168", "Realtek RTL8111/8168 family (Gigabit Ethernet)"),
        ("usb", "0x0bda", "0xf179", "Realtek RTL8188FTV (Wi-Fi)"),
        ("sdio", "0x024c", "0xb723", "Realtek RTL8723BS (Wi-Fi)"),
        ("pci", "0x024c", "0xb723", ""),
        ("pci", "0x0bda", "0xf179", ""),
        ("usb", "0x1234", "0x5678", ""),
    ],
)
def test_device_lookup(bus, vendor, device, expected):
    adapter = {
        key: detected(value, "sysfs:network")
        for key, value in (
            ("bus", bus),
            ("vendor_id", vendor),
            ("device_id", device),
        )
    }
    assert device_name(adapter) == expected


def test_graphics_adapter_without_bus():
    adapter = {
        "vendor_id": detected("0x8086", "sysfs:graphics"),
        "device_id": detected("0x0162", "sysfs:graphics"),
    }
    assert device_name(adapter) == ""
