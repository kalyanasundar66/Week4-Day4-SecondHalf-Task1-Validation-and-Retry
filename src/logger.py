import json
from pathlib import Path
from datetime import datetime, timezone


LOG_FILE = Path("outputs/validation_logs.jsonl")


def log_attempt(
    filename: str,
    attempt: int,
    status: str,
    input_tokens: int = 0,
    output_tokens: int = 0,
    error: str = None
):
    """Save one extraction attempt to a JSONL log."""

    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "filename": filename,
        "attempt": attempt,
        "status": status,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": input_tokens + output_tokens,
        "error": error
    }

    with LOG_FILE.open("a", encoding="utf-8") as file:
        file.write(json.dumps(record) + "\n")

    print(
        f"Attempt {attempt}: {status} | "
        f"Tokens: {record['total_tokens']}"
    )

    if error:
        print(f"  Reason: {error}")