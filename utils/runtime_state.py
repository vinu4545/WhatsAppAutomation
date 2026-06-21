import json
from pathlib import Path


runtime_file = Path(
    "runtime/current_run.json"
)

runtime_file.parent.mkdir(
    exist_ok=True
)


def runtime_exists():

    return (
        runtime_file.exists()
        and runtime_file.stat().st_size > 0
    )

def load_runtime_state():

    if not runtime_file.exists():
        return {}

    with open(
        runtime_file,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)

def save_runtime_state(state):

    with open(
        runtime_file,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            state,
            file,
            indent=4
        )

def get_failed_count():

    if not runtime_exists():
        return 0

    with open(
        runtime_file,
        "r",
        encoding="utf-8"
    ) as file:

        data = json.load(file)

    count = 0

    for item in data.values():

        if item["status"] == "FAILED":

            count += 1

    return count

def update_contact_status(
    number,
    status
):

    state = load_runtime_state()

    state[number] = {
        "status": status
    }

    save_runtime_state(state)

def clear_runtime_state():

    if runtime_file.exists():

        runtime_file.unlink()