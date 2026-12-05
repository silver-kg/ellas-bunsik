import json
from pathlib import Path


RECORDS_PATH = Path.home() / ".ellas-bunsik-records.json"


def update_record(difficulty, score, path=RECORDS_PATH):
    try:
        records = json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        records = {}

    if not isinstance(records, dict):
        records = {}

    previous = records.get(difficulty)
    if type(previous) is int and score <= previous:
        return previous, False

    records[difficulty] = score

    # 기록 다 쓴 뒤 교체
    temp_path = path.with_suffix(".tmp")
    temp_path.write_text(
        json.dumps(records, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    temp_path.replace(path)

    return score, True