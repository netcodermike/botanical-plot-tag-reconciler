"""Exercise the bundled input and edge cases."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def invoke(*arguments, success=True):
    result = subprocess.run(
        [sys.executable, "app.py", *arguments],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=30,
    )
    if success:
        assert result.returncode == 0, result.stderr
        return json.loads(result.stdout)
    assert result.returncode == 2 and "error" in result.stderr.lower(), result


def rejects(payload, filename):
    with TemporaryDirectory() as directory:
        path = Path(directory) / filename
        path.write_text(payload, encoding="utf-8")
        invoke(str(path), "--json", success=False)

report = invoke("sample.json", "--json")
assert report["unchanged"] == 1
assert report["added"] == [{"tag": "A-07", "plot": "South bed"}]
assert report["missing"] == [{"tag": "A-04", "plot": "South bed"}]
assert [row["tag"] for row in report["moves"]] == ["A-01", "A-06"]
assert report["moves"][0] == {"tag": "A-01", "from": "East bed", "to": "West bed"}
assert report["record_changes"] == [
    {"tag": "A-02", "fields": {"status": ["active", "dormant"]}},
    {"tag": "A-06", "fields": {"status": ["active", "flowering"]}},
]
duplicates, = report["duplicates"]
assert duplicates["tag"] == "A-03"
assert [row["row"] for row in duplicates["current_rows"]] == [3, 4]
from app import reconcile

assert reconcile({"previous": [], "current": []})["unchanged"] == 0
rejects('{"previous": [{"tag": "A-01"}], "current": []}', "bad.json")

print("Sample and edge cases passed.")
