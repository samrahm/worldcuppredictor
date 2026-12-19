"""Check that the logged events and the Form labels line up.

Run after:  python -m ml.pull_events   and   python -m ml.forms_to_labels ...
Usage:      python -m ml.check_data
"""
import pandas as pd

from collector.db import DB_PATH, ROOT, connect

RAW = ROOT / "data" / "raw"
PILOT = {"P90", "P91"}
N_TASKS = 7
MIN_EVENTS = 30        # fewer events than this in one task is suspicious
MAX_SECONDS = 400      # a task has a 3-minute limit, so much longer is suspicious


def main():
    con = connect(DB_PATH)
    ev = pd.read_sql(
        "SELECT participant_id, task_id, COUNT(*) AS events, "
        "MIN(ts) AS t0, MAX(ts) AS t1 FROM events GROUP BY participant_id, task_id",
        con,
    )
    con.close()
    labels = pd.read_csv(RAW / "study_labels.csv")

    stray = ev[(ev.participant_id == "anon") | (ev.task_id == "none")]
    ev = ev.drop(stray.index)
    ev = ev[~ev.participant_id.isin(PILOT)]
    labels = labels[~labels.participant_id.isin(PILOT)]

    print(f"Events logged: {len(ev)} sessions from {ev.participant_id.nunique()} participants")
    print(f"Labels in file: {len(labels)} rows from {labels.participant_id.nunique()} participants\n")

    problems = 0

    if len(stray):
        problems += 1
        print(f"[!] {int(stray.events.sum())} events have no participant or task "
              f"(link opened without ?pid=...&task=...). Delete them in Supabase.")

    m = ev.merge(labels, on=["participant_id", "task_id"], how="outer", indicator=True)
    no_labels = m[m["_merge"] == "left_only"]
    no_events = m[m["_merge"] == "right_only"]
    if len(no_labels):
        problems += 1
        print("[!] Events but no Form label (enter them in the Form):")
        print(no_labels[["participant_id", "task_id"]].to_string(index=False), "\n")
    if len(no_events):
        problems += 1
        print("[!] Form label but no events (tracker did not log this task):")
        print(no_events[["participant_id", "task_id"]].to_string(index=False), "\n")

    both = m[m["_merge"] == "both"].copy()
    both["seconds"] = (both.t1 - both.t0) / 1000
    low = both[both.events < MIN_EVENTS]
    long_ = both[both.seconds > MAX_SECONDS]
    if len(low):
        problems += 1
        print(f"[!] Sessions with fewer than {MIN_EVENTS} events (suspiciously empty):")
        print(low[["participant_id", "task_id", "events"]].astype({"events": int}).to_string(index=False), "\n")
    if len(long_):
        problems += 1
        print(f"[!] Sessions longer than {MAX_SECONDS}s (task id may have been left running):")
        print(long_[["participant_id", "task_id", "seconds"]].round(0).to_string(index=False), "\n")

    per_person = both.groupby("participant_id").size()
    short = per_person[per_person < N_TASKS]
    if len(short):
        problems += 1
        print(f"[!] Participants with fewer than {N_TASKS} complete tasks:")
        print(short.to_string(), "\n")

    print(f"{len(both)} complete sessions (events + label) ready for features.py")
    print("All checks passed." if problems == 0 else f"{problems} issue type(s) to fix above.")


if __name__ == "__main__":
    main()