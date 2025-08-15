#!/usr/bin/env python3
import sys
import subprocess
import tkinter as tk
from tkinter import ttk, scrolledtext


def install_and_import(package):
    try:
        __import__(package)
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        __import__(package)

for pkg in ["psutil", "distro"]:
    install_and_import(pkg)

import os
import psutil
import distro
import locale
from pathlib import Path


def run(cmd):
    try:
        return subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL, text=True).strip()
    except:
        return ""

def read_file(path):
    try:
        return Path(path).read_text().strip()
    except:
        return ""


def get_host_info():
    name = run("hostname")
    model = run("sudo dmidecode -s system-product-name") or read_file("/sys/devices/virtual/dmi/id/product_name")
    vendor = run("sudo dmidecode -s system-manufacturer") or read_file("/sys/devices/virtual/dmi/id/sys_vendor")
    bios = run("sudo dmidecode -s bios-version")
    return f"Hostname: {name}\nVendor: {vendor}\nProduct Name: {model}\nBIOS Version: {bios}"

def get_os_info():
    dist = distro.name(pretty=True)
    kernel = run("uname -r")
    parts = run("lsblk -f -o NAME,FSTYPE,LABEL").splitlines()
    windows_parts = [p for p in parts if "ntfs" in p.lower() or "vfat" in p.lower()]
    return {"distro": dist, "kernel": kernel, "windows_partitions": windows_parts}

def get_cpu():
    info = run("lscpu") or run("cat /proc/cpuinfo")
    model = ""
    for line in info.splitlines():
        if "Model name" in line or "model name" in line:
            model = line.split(":",1)[1].strip()
            break
    return f"CPU Model: {model}"

def get_memory():
    vm = psutil.virtual_memory()
    total_bytes = vm.total
    total_gb = total_bytes // (1024**3)
    return f"Total RAM: {total_gb} GB ({total_bytes} bytes)"

def get_disks():
    return run("df -h --output=source,size,used,avail,pcent,target -x tmpfs -x devtmpfs")

def get_battery():
    base = "/sys/class/power_supply"
    res = {}
    if os.path.isdir(base):
        for name in os.listdir(base):
            p = os.path.join(base, name)
            typ = read_file(os.path.join(p,"type")).lower() if os.path.exists(os.path.join(p,"type")) else ""
            if "battery" in typ or "battery" in name.lower():
                res["name"] = name
                res["status"] = read_file(os.path.join(p,"status")) or run("acpi -b")
                v = read_file(os.path.join(p,"voltage_now"))
                if v:
                    try:
                        res["voltage_V"] = int(v)/1e6
                    except:
                        res["voltage_V"] = v
                cap = read_file(os.path.join(p,"capacity"))
                if cap:
                    res["percentage"] = cap + "%"
    if not res:
        res["note"] = "Battery not found or insufficient access."
    return res

def get_gpu():
    gpu = run("lspci | grep -i 'vga\\|3d\\|display'") or "Unknown"
    mon = run("xrandr --verbose 2>/dev/null | grep -m1 ' connected'") or ""
    return {"gpu": gpu, "monitor": mon}

def get_bluetooth_count():
    out = run("bluetoothctl devices")
    if not out:
        return 0
    lines = [l for l in out.splitlines() if l.strip()]
    return len(lines)

def get_wifi_info():
    out = run("nmcli -t -f ACTIVE,SSID dev wifi")
    active = [line.split(":",1)[1] for line in out.splitlines() if line.startswith("yes:")]
    conns = run("nmcli -t -f NAME,TYPE connection show | grep wifi | wc -l")
    try:
        conns = int(conns.strip())
    except:
        conns = 0
    return {"active_ssids": active, "saved_wifi_count": conns}

def get_brightness():
    path = "/sys/class/backlight"
    if os.path.isdir(path):
        for d in os.listdir(path):
            cur = read_file(os.path.join(path, d, "brightness"))
            mx = read_file(os.path.join(path, d, "max_brightness"))
            if cur and mx:
                try:
                    pct = int(cur) / int(mx) * 100
                    return f"{int(pct)}%"
                except Exception:
                    return "Unknown"
    return "Unknown"


def get_system_language():
    try:
        return locale.getdefaultlocale()
    except:
        return run("localectl status | grep 'System Locale' -m1") or "Unknown"

def get_installed_programs_count():
    apt = run("dpkg --get-selections | grep -v deinstall | wc -l")
    snap = run("snap list 2>/dev/null | tail -n +2 | wc -l")
    flatpak = run("flatpak list --app 2>/dev/null | wc -l")
    try:
        return {"apt": int(apt.strip()), "snap": int(snap.strip() or 0), "flatpak": int(flatpak.strip() or 0)}
    except:
        return {"apt": apt, "snap": snap, "flatpak": flatpak}

def get_usb_devices():
    out = run("lsusb")
    usb_list = out.splitlines()
    result = []
    for i, device in enumerate(usb_list, 1):
        result.append(f"USB Device {i}:\n{device}\n")
    return "\n".join(result)




def get_volume():
    out = run("pactl list sinks short 2>/dev/null")
    if out:
        default = run("pactl info | grep 'Default Sink' | cut -d: -f2 | tr -d ' '")
        vol_line = run(f"pactl list sinks | sed -n '/Name: {default}/,/^$/p' | grep -i 'Volume:' | head -n1")
        device = run("pactl info | grep 'Default Sink' | cut -d: -f2").strip()
        
       
        volume_percent = "Unknown"
        if vol_line:
            import re
            m = re.search(r'(\d+)%', vol_line)
            if m:
                volume_percent = m.group(1) + "%"
        
        return f"Output Device: {device}\nVolume: {volume_percent}"
    else:
        return "Volume info: Unknown"
def show_welcome_text():
    name = run("hostname")
    welcome_text = f"""    Hello dear {name}!
    Welcome to the System Information program

    This program tells you your system information, including:
    
    1. System language
    2. Number of installed programs
    3. Brightness percentage
    4. CPU
    5. Battery type and voltage
    6. Disks
    7. GPU
    8. Pre-connected Bluetooth
    9. Connected Wi-Fi
    10. Audio output
    11. USB devices
    12. Operating system
    13. Host Info
    
    Written by MR.101 / Alpha Team
    """
    return welcome_text


root = tk.Tk()
root.title("System Information || Alpha Team")
root.geometry("1366x800")

text_area = scrolledtext.ScrolledText(root, wrap=tk.WORD, font=("Consolas", 10))
text_area.pack(fill=tk.BOTH, expand=True)


text_area.tag_configure("title", foreground="darkblue", font=("Consolas", 14, "bold"))


def load_info():
    sections = {
        "===========": show_welcome_text(),
        "Basic Host Info": get_host_info(),
        "Operating System": get_os_info(),
        "Number of Installed Programs": get_installed_programs_count(),
        "System Language": get_system_language(),
        "Brightness": get_brightness(),
        "Battery": get_battery(),
        "CPU": get_cpu(),
        "Memory": get_memory(),
        "Disk Usage": get_disks(),
        "GPU": get_gpu(),
        "Bluetooth": get_bluetooth_count(),
        "WiFi": get_wifi_info(),
        "Audio Output": get_volume(),
        "USB Devices": get_usb_devices()
    }

    for title, content in sections.items():
        start_index = text_area.index(tk.END)
        text_area.insert(tk.END, f"=== {title} ===\n")
        end_index = text_area.index(tk.END)
        text_area.tag_add("title", start_index, end_index)
        text_area.insert(tk.END, f"{content}\n\n")

load_info()
text_area.config(state=tk.DISABLED)
root.mainloop()


