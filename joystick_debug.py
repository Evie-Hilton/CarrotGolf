import usb.core, usb.backend.libusb1, usb.util

backend = usb.backend.libusb1.get_backend(
    find_library=lambda name: "/opt/homebrew/lib/libusb-1.0.dylib")

dev = usb.core.find(idVendor=0x045e, idProduct=0x02d1, backend=backend)
if dev is None:
    raise SystemExit("Controller not found")

print(dev)  # prints the full descriptor tree

# ====================

try:
    dev.set_configuration()
except usb.core.USBError as e:
    print("set_configuration:", e)  # often harmless on macOS

usb.util.claim_interface(dev, 0)  # let this raise if it fails

EP_IN, EP_OUT = 0x81, 0x01   # confirm against the printout above

dev.write(EP_OUT, bytes([0x05, 0x20, 0x00, 0x01, 0x00]))

while True:
    try:
        data = dev.read(EP_IN, 64, timeout=1000)
        print(bytes(data).hex(" "))
    except usb.core.USBTimeoutError:
        pass