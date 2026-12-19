import hashlib
import json
from datetime import datetime, timezone
from typing import Any


def canonical_json(entry: dict[str, Any]) -> str:
    return json.dumps(entry, sort_keys=True, separators=(",", ":"), default=str)


def entry_hash(entry: dict[str, Any], previous: str = "") -> str:
    return hashlib.sha256((previous + canonical_json(entry)).encode()).hexdigest()


def verify_chain(entries: list[dict[str, Any]]) -> tuple[bool, int | None]:
    previous = ""
    for index, entry in enumerate(entries):
        body = {key: value for key, value in entry.items() if key not in {"entry_hash", "prev_hash"}}
        if entry.get("prev_hash", "") != previous or entry.get("entry_hash") != entry_hash(body, previous):
            return False, index
        previous = entry["entry_hash"]
    return True, None
