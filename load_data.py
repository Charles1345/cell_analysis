"""Build the trial database from the supplied CSV."""
import csv
import os
import sqlite3
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB = ROOT / "trial.db"
POPULATIONS = ("b_cell", "cd8_t_cell", "cd4_t_cell", "nk_cell", "monocyte")


def load():
    with tempfile.NamedTemporaryFile(dir=ROOT, delete=False) as tmp:
        path = Path(tmp.name)
    try:
        conn = sqlite3.connect(path)
        try:
            conn.execute("PRAGMA foreign_keys=ON")
            conn.executescript((ROOT / "schema.sql").read_text())
            conn.executemany("INSERT INTO populations VALUES (?)", [(p,) for p in POPULATIONS])
            subjects = {}
            with (ROOT / "cell-count.csv").open(newline="") as source:
                for row in csv.DictReader(source):
                    subject = row["subject"]
                    metadata = (row["project"], row["condition"], int(row["age"]),
                                row["sex"], row["treatment"], row["response"] or None)
                    if subject not in subjects:
                        subjects[subject] = metadata
                        conn.execute("INSERT OR IGNORE INTO projects VALUES (?)", (row["project"],))
                        conn.execute("INSERT INTO subjects VALUES (?,?,?,?,?,?,?)", (subject, *metadata))
                    elif subjects[subject] != metadata:
                        raise ValueError(f"Inconsistent metadata for {subject}")
                    sample = row["sample"]
                    conn.execute("INSERT INTO samples VALUES (?,?,?,?)",
                                 (sample, subject, row["sample_type"], int(row["time_from_treatment_start"])))
                    conn.executemany("INSERT INTO counts VALUES (?,?,?)",
                                     [(sample, p, int(row[p])) for p in POPULATIONS])
            conn.commit()
        finally:
            conn.close()
        os.replace(path, DB)
    finally:
        path.unlink(missing_ok=True)


if __name__ == "__main__":
    load()
    print(f"Loaded {DB.name}")
