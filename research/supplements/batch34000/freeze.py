"""Freeze or validate batch.csv (exact 3 new table keys) without altering a frozen batch."""
import csv
import hashlib
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
SUP = HERE.parent
REPO = SUP.parent.parent
EXPECTED_KEYS = 3

PINS = {
    "content/candidates.csv": "5e6578f43ec7ed9d6136b08c1219969094c9d60f6d86e1c31a3bbe28b1d58da8",
    "content-next/batch.csv": "9a60b10d40441294746b3d6744dd7956b4046979f0e7b3edb04819ab1ff6f884",
    "batch4000/batch.csv": "f3b5a3344bf5308b6baa48cacd4d6bccc92a4fb57553c45bc454ba760d4d8153",
    "batch6000/batch.csv": "46c2a8014deb3911bad3a03670e9ae5d2fc2a026d58f764b43cf25ff607f244e",
    "batch8000/batch.csv": "d2c3e03e7aee132de4b1b32183d30eae79f7eedd5857c6428b9f01e335f76e0d",
    "batch10000/batch.csv": "907aa8d44fac3ce08b4de21485f1d545529e6e1144da7f97ef79abbb01763f10",
    "batch12000/batch.csv": "027f7d1f5302bcb98ac212d8ef39aac2a1bacf5b291f96e6dbad200dac0b4233",
    "batch14000/batch.csv": "7264273ef97e146729e1cc345e4e087e5615454b1cf45bd707c995532a54450a",
    "batch16000/batch.csv": "f45f59180275b78840e303920790799d4abfcc157b22b6b6a19cc97d5b67c324",
    "batch18000/batch.csv": "2d54999de1f848d339f2b1d63f21d2873424a9db517fdf75b1e67bc1127aaead",
    "batch20000/batch.csv": "87425e60abaa16a84895887e280720a2d37998b8d8ba47e47705f14869d84bec",
    "batch26000/batch.csv": "d7108c10590dc323094858fb4f69a0533133aa2e8a84e50b0240e512d8f8940f",
    "batch32000/batch.csv": "4daa6e468af31c6cadd33e1d60bae11b690f6521a3bf0b3ce8b709ba1d266b66",
}
OBJECTS_SNAPSHOT_SHA = "44d254de7445216211273214269132e31de5da696dfb9a1cc28b4579c1c7be6d"


def load_csv(path):
  with path.open(newline="", encoding="utf-8") as f:
    return list(csv.DictReader(f))


def load_pinned(rel):
  p = SUP / rel
  digest = hashlib.sha256(p.read_bytes()).hexdigest()
  if digest != PINS[rel]:
    raise ValueError(f"Unexpected hash for {rel}: {digest}")
  return load_csv(p)


def prior_keys():
  out = set()
  for rel in PINS:
    out |= {r["key"] for r in load_pinned(rel)}
  return out


def validate_existing(batch_path):
  batch = load_csv(batch_path)
  if len(batch) != EXPECTED_KEYS:
    raise ValueError(f"Expected {EXPECTED_KEYS} rows in existing batch.csv, got {len(batch)}")
  objs = {r["key"]: r for r in load_csv(SUP / "objects.csv") if r["type"] == "table"}
  excluded = prior_keys()
  seen = set()
  for r in batch:
    k = r["key"]
    if k in seen:
      raise ValueError(f"Duplicate key in batch.csv: {k}")
    seen.add(k)
    if k in excluded:
      raise ValueError(f"Overlap with prior batch: {k}")
    cur = objs.get(k)
    if cur is None:
      raise ValueError(f"Key missing from current objects.csv (type==table): {k}")
    if cur["bytes"] != r["bytes"] or cur["modified_utc"] != r["modified_utc"]:
      raise ValueError(
          f"Metadata mismatch for {k}: batch=({r['bytes']},{r['modified_utc']}) "
          f"vs objects=({cur['bytes']},{cur['modified_utc']})"
      )
  sha = hashlib.sha256(batch_path.read_bytes()).hexdigest()
  pmcs = {r["pmcid"] for r in batch}
  print(f"Validated existing batch.csv read-only: {len(batch)} keys, {len(pmcs)} unique PMCIDs, objects_table_rows={len(objs)}, sha256={sha}")


def load_snapshot_objects(git_rev=None):
  p = SUP / "objects.csv"
  raw = p.read_bytes()
  if hashlib.sha256(raw).hexdigest() == OBJECTS_SNAPSHOT_SHA:
    return load_csv(p)
  if git_rev:
    blob = subprocess.check_output(["git", "-C", str(REPO), "show", f"{git_rev}:research/supplements/objects.csv"])
    digest = hashlib.sha256(blob).hexdigest()
    if digest != OBJECTS_SNAPSHOT_SHA:
      raise ValueError(f"Snapshot objects.csv at {git_rev} has hash {digest}, expected {OBJECTS_SNAPSHOT_SHA}")
    return list(csv.DictReader(blob.decode("utf-8").splitlines()))
  raise ValueError(
      f"Current objects.csv differs from frozen snapshot {OBJECTS_SNAPSHOT_SHA}; "
      "refusing to rebuild batch.csv without --git-rev pointing to the snapshot commit."
  )


def main():
  out = HERE / "batch.csv"
  args = sys.argv[1:]
  check_only = args == ["--check"]
  git_rev = args[1] if len(args) == 2 and args[0] == "--git-rev" else None
  if check_only:
    if not out.exists():
      raise FileNotFoundError(f"Missing {out} for --check")
    validate_existing(out)
    return
  if out.exists():
    validate_existing(out)
    return
  objs = load_snapshot_objects(git_rev=git_rev)
  excluded = prior_keys()
  tables = [r for r in objs if r["type"] == "table" and r["key"] not in excluded]
  pmcs = {r["pmcid"] for r in tables}
  assert len(tables) == EXPECTED_KEYS, f"Expected {EXPECTED_KEYS} tables, got {len(tables)}"
  with out.open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["item", "pmcid", "key", "bytes", "modified_utc"])
    for i, r in enumerate(tables, 1):
      w.writerow([i, r["pmcid"], r["key"], r["bytes"], r["modified_utc"]])
  sha = hashlib.sha256(out.read_bytes()).hexdigest()
  print(f"Wrote batch.csv: {len(tables)} keys, {len(pmcs)} unique PMCIDs, sha256={sha}")


if __name__ == "__main__":
  main()
