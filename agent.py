
import json
import sys
import os
import platform
import socket
import subprocess
from pathlib import Path

import psutil
import requests

## agent that collects all the computer information
## some parts are collected with powershell because psutil cannot access them
def get_powershell_value(command):

    try:
        result = subprocess.check_output(
            [
                "powershell",
                "-NoProfile",
                "-Command",
                command
            ],
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=10
        )

        return result.strip()

    except Exception:
        return None


def collect_workstation_info():

    manufacturer = get_powershell_value(
        "(Get-CimInstance Win32_ComputerSystem).Manufacturer"
    )

    model = get_powershell_value(
        "(Get-CimInstance Win32_ComputerSystem).Model"
    )

    serial_number = get_powershell_value(
        "(Get-CimInstance Win32_BIOS).SerialNumber"
    )

    ram_gb = round(
        psutil.virtual_memory().total / (1024 ** 3), 2
    )

    drive = os.environ.get("SystemDrive", "C:") + "\\"

    disk = psutil.disk_usage(drive)

    disk_total_gb = round(
        disk.total / (1024 ** 3), 2
    )

    disk_free_gb = round(
        disk.free / (1024 ** 3), 2
    )

    try:
        ip_address = socket.gethostbyname(computer_name)
    except Exception:
        ip_address = None

    return {
        "computer_name": platform.node(),
        "location": "Oswego",
        "manufacturer": manufacturer,
        "model": model,
        "operating_system": platform.system(),
        "os_version": platform.version(),
        "processor": platform.processor(),
        "ram_gb": ram_gb,
        "disk_total_gb": disk_total_gb,
        "disk_free_gb": disk_free_gb,
        "serial_number": serial_number,
        "ip_address": ip_address
    }


def load_config():

    if getattr(sys, "frozen", False):
        config_path = Path(sys.executable).with_name(
            "orbit_agent_config.json"
        )
    else:
        config_path = Path(__file__).with_name(
            "orbit_agent_config.json"
        )

    with open(config_path, "r", encoding="utf-8") as file:
        return json.load(file)


def send_checkin():

    config = load_config()

    api_url = config["api_url"].rstrip("/")
    token = config["token"]

    workstation_info = collect_workstation_info()

    response = requests.post(
        api_url + "/api/workstations/checkin",
        json=workstation_info,
        headers={
            "X-pirate-token": token
        },
        timeout=10
    )

    response.raise_for_status()

    print(response.json())


if __name__ == "__main__":

    try:
        send_checkin()
    except Exception as error:
        print("ORBIT check-in failed")