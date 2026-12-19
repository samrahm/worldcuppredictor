"""Turn the Google Form responses CSV into study_labels.csv and sus_scores.csv.

Usage (from the repo root):
    python -m ml.forms_to_labels data/raw/form_responses.csv
"""
import re
import sys
from pathlib import Path

import pandas as pd

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
N_TASKS = 7
PILOT_IDS = {"P90", "P91"}          # pilot participants are excluded


def col(df, pattern):
    for c in df.columns:
        if re.match(pattern, str(c).strip(), re.IGNORECASE):
            return c
    raise KeyError(
        f"No Form column matches {pattern!r}. Check the question titles in "
        f"study/google_form_questions.md. Columns found: {list(df.columns)}"
    )


def to_int(value, what):
    try:
        return int(float(value))
    except (TypeError, ValueError):
        raise ValueError(f"Bad number for {what}: {value!r}")


def main(path):
    df = pd.read_csv(path)
    pid_col = col(df, r"^Participant ID")
    df["_pid"] = df[pid_col].astype(str).str.strip().str.upper()

    bad = df[~df["_pid"].str.match(r"^P\d{2}$")]["_pid"].tolist()
    if bad:
        print(f"WARNING: unusual participant IDs (expected P01, P02, ...): {bad}")

    if "Timestamp" in df.columns:
        df = df.sort_values("Timestamp")
    dup = int(df["_pid"].duplicated(keep="last").sum())
    if dup:
        print(f"NOTE: {dup} duplicate response(s); keeping the latest per participant.")
    df = df.drop_duplicates("_pid", keep="last")

    pilots = df["_pid"].isin(PILOT_IDS).sum()
    if pilots:
        print(f"NOTE: dropping {pilots} pilot response(s) ({sorted(PILOT_IDS)}).")
    df = df[~df["_pid"].isin(PILOT_IDS)]

    label_rows, sus_rows = [], []
    for _, r in df.iterrows():
        pid = r["_pid"]
        for t in range(1, N_TASKS + 1):
            success = str(r[col(df, rf"^T{t} success")]).strip().lower()
            rating = to_int(r[col(df, rf"^T{t} difficulty")], f"{pid} T{t} difficulty")
            label_rows.append({
                "participant_id": pid,
                "task_id": f"T{t}",
                "success": 1 if success in ("yes", "y", "1", "true") else 0,
                "difficulty_rating": rating,
            })
        total = 0
        for i in range(1, 11):
            v = to_int(r[col(df, rf"^SUS\s*{i}\b")], f"{pid} SUS{i}")
            total += (v - 1) if i % 2 == 1 else (5 - v)
        sus_rows.append({"participant_id": pid, "sus_score": total * 2.5})

    labels = pd.DataFrame(label_rows)
    sus = pd.DataFrame(sus_rows)
    RAW.mkdir(parents=True, exist_ok=True)
    labels.to_csv(RAW / "study_labels.csv", index=False)
    sus.to_csv(RAW / "sus_scores.csv", index=False)

    print(f"\n{df['_pid'].nunique()} participants, {len(labels)} task rows written.")
    print("\nPer task: success rate and mean difficulty")
    print(labels.groupby("task_id").agg(
        success_rate=("success", "mean"),
        mean_difficulty=("difficulty_rating", "mean"),
        n=("success", "size")).round(2).to_string())
    if len(sus):
        print(f"\nMean SUS: {sus['sus_score'].mean():.1f} (n={len(sus)})")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python -m ml.forms_to_labels data/raw/form_responses.csv")
    main(sys.argv[1])