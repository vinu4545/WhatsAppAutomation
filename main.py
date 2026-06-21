import os
import sys
import hashlib
import subprocess
import tkinter as tk
from tkinter import messagebox


SECRET = "orbit_services_2026"


def get_bios_serial():

    try:

        output = subprocess.check_output(
            "wmic bios get serialnumber",
            shell=True,
            text=True
        )

        lines = [
            line.strip()
            for line in output.splitlines()
            if line.strip()
        ]

        if len(lines) < 2:
            return None

        return lines[1]

    except Exception:
        return None


def generate_expected_key():

    serial = get_bios_serial()

    if not serial:
        return None

    serial_prefix = (
        serial.upper()
        .strip()[:6]
    )

    digest = hashlib.sha256(
        f"{serial_prefix}:{SECRET}".encode()
    ).hexdigest()

    return f"ORB-{digest[:12].upper()}"


def validate_product_key():

    stored_key = os.environ.get(
        "ORBIT_KEY",
        ""
    ).strip().upper()

    expected_key = generate_expected_key()
    # print(f"Stored Key: {stored_key}")
    # print(f"Expected Key: {expected_key}")

    if not expected_key:
        return False

    return stored_key == expected_key


def show_error():

    root = tk.Tk()

    root.withdraw()

    messagebox.showerror(
        "Product Key Not Matched",
        (
            "Sorry, the application could not be opened "
            "because the product key is not matched."
        )
    )

    root.destroy()


if not validate_product_key():

    show_error()

    sys.exit(1)


# ==========================================
# START APP
# ==========================================

from gui.app import WhatsAppAutomationApp

app = WhatsAppAutomationApp()
app.mainloop()