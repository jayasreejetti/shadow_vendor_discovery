import json
from pathlib import Path


def load_approved_vendors():

    path = (
        Path(__file__).parent.parent
        / "data"
        / "approved_vendors.json"
    )

    with open(path, "r") as f:
        return json.load(f)