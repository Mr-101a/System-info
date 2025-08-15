
# System Information GUI (Linux)

This program is a simple **Tkinter-based GUI** that displays detailed information about your Linux system.  
Displayed information includes:

- Host details (Hostname, Vendor, Device Model, BIOS)
- Operating System & Kernel
- Number of installed packages (APT, Snap, Flatpak)
- System language
- Screen brightness
- Battery (Status, Voltage, Charge Percentage)
- Processor (CPU)
- Memory (RAM)
- Disk usage
- Graphics card (GPU) & Monitor
- Number of detected Bluetooth devices
- Connected & saved Wi-Fi networks
- Audio output & volume level
- USB devices

---

## Requirements (for Python execution)

Make sure **Python 3** is installed on your system.  
Then install the required packages:

```bash
pip install psutil distro
```


## Run using Python  

```bash
python3 system_info.py
```

## Run Binary in Linux

- First, make it executable :

```bash
chmod +x system_info
```
- Then run it :
  
```bash
system_info
```

## Notes

- This program is designed only for Linux systems. 

- Some information (such as Vendor or Device Model) may require sudo privileges.

- **For proper functionality, tools like lscpu, lsusb, nmcli, and pactl should be installed.**

**Author**: MR.101 / Alpha Team
