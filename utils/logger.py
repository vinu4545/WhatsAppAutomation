import csv
from datetime import datetime
from pathlib import Path


# ==========================================
# CREATE LOGS DIRECTORY
# ==========================================

logs_dir = Path("logs")
logs_dir.mkdir(exist_ok=True)


# ==========================================
# CREATE UNIQUE LOG FILE
# ==========================================

timestamp = datetime.now().strftime(
    "%d%m%y_%H%M%S"
)

log_file = logs_dir / f"log_{timestamp}.csv"


# ==========================================
# CREATE CSV HEADER
# ==========================================

with open(
    log_file,
    "w",
    newline="",
    encoding="utf-8"
) as file:

    writer = csv.writer(file)

    writer.writerow([
        "timestamp",
        "number",
        "name",
        "status",
        "error"
    ])


# ==========================================
# LOGGER FUNCTION
# ==========================================

def log_result(
    number,
    name,
    status,
    error=""
):

    with open(
        log_file,
        "a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
            number,
            name,
            status,
            error
        ])