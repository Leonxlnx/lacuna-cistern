"""One uniform draw. An existing draw is immutable."""
import hashlib, secrets, json
from pathlib import Path
base = Path(__file__).parent
options = (base / "worlds.txt").read_bytes()
worlds = options.decode().splitlines()
assert len(set(worlds)) == len(worlds) == 50
record = base / "result.json"
if not record.exists():
    index = secrets.randbelow(len(worlds))
    with record.open("x") as f:
        json.dump({"sha256": hashlib.sha256(options).hexdigest(),
                   "number": index + 1, "world": worlds[index]}, f, indent=2)
        f.write("\n")
result = json.loads(record.read_text())
assert result['sha256'] == hashlib.sha256(options).hexdigest()
assert result['world'] == worlds[result['number'] - 1]
print(record.read_text())
