import hashlib

SECRET = "orbit_services_2026"


def generate_key(serial_prefix):
    serial_prefix = serial_prefix.strip().upper()

    digest = hashlib.sha256(
        f"{serial_prefix}:{SECRET}".encode()
    ).hexdigest()

    return f"ORB-{digest[:12].upper()}"


if __name__ == "__main__":

    serial_prefix = input(
        "Run Command: wmic bios get serialnumber\nEnter first 6 characters of BIOS serial: "
    )

    print(
        "\nGenerated Product Key:"
    )

    print(
        "Generated Key: " + generate_key(serial_prefix) +
        "\n\n" +
        "Run Command: setx ORBIT_KEY " + generate_key(serial_prefix) + "\n"
    )