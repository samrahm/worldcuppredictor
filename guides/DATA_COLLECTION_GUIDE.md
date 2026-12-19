# Data Collection Guide (for both team members)

**Goal:** 15 participants, each doing 7 tasks, giving about **105 task sessions** of real data.
**Minimum acceptable:** 10 participants (70 sessions).

---

## 1. What we collect, and where it comes from

The model needs two kinds of information for every (participant, task) pair, joined by `participant_id` + `task_id`.

| What | How it is collected | Where it ends up |
|---|---|---|
| **Behaviour** (clicks, scrolls, mouse movement, page changes) | **Automatically**, by the tracker on the staging site | Supabase table `study_events`, then `data/raw/events.db` |
| **Ground truth** (did they succeed? how hard was it, 1-5?) | **By hand**: the facilitator writes it on a note sheet, then types it into the Google Form | Google Form, then `data/raw/study_labels.csv` |
| **SUS score** (overall usability, 0-100) | Participant answers 10 questions in the same Google Form | `data/raw/sus_scores.csv` |

The tracker does not know whether someone struggled. The Form tells us that. The model learns to predict the Form answers from the behaviour.

## 2. Answer to "do we just collect now?"

**Almost.** First a pilot (2 test people) to prove the whole pipeline works. Then the real collection. If you collect 15 people and discover a broken logger afterwards, that data is lost.

| When | What |
|---|---|
| **Day 3** | Setup values + Google Form + **pilot** (P90, P91) + go/no-go checklist |
| **Day 4-5** | Real sessions: **Person A runs P01-P08, Person B runs P09-P15** |
| **End of every day** | Daily data routine (section 6) |
| **Day 5 evening** | Final pull, final check, hand-off to modelling |

## 3. Who does what

| | Person A | Person B |
|---|---|---|
| Participant IDs | **P01 to P08** | **P09 to P15** |
| Recruits | 8 people | 7 people |
| Runs sessions | Yes, for their own recruits | Yes, for their own recruits |
| Supabase access (service key) | **Yes** (pulls data, deletes stray rows, cleans test bookings) | **No** (never needs it) |
| Daily routine | Pull events, convert Form data, run checks, send files | Receive files, run `features.py` and the models, report problems |

Never reuse a participant ID, even if a session failed.

## 4. One-time setup (Day 3)

1. **Fill in the setup values** in `study/tasks.md`, section A (lawn, menu, capacity, correct answers). Do the T6 and T7 tasks yourself on staging to get the correct answers.
2. **Build the Google Form** exactly as in `study/google_form_questions.md`. Share the Form link with Person B.
3. **Install the scripts** (in the `uxsense` repo, both people): `ml/forms_to_labels.py` and `ml/check_data.py` (already in the repo files you were given).
4. **Print or copy** the note sheet and task cards from `study/tasks.md`.
5. **Prepare consent forms** (`study/consent.md`), one per participant.
6. **Tag the frozen website version.** In the RMK staging repo: `git tag study-freeze && git push --tags`. After this the website must not change.

## 5. Pilot and go/no-go checklist (Day 3)

Run **two** pilot participants with IDs **P90** and **P91** through all 7 tasks, exactly like a real session. Then tick all of these:

- [ ] Every task link worked and the participant never saw a login screen
- [ ] Supabase `study_events` has rows for P90 for **every** task T1-T7 (at least 30 rows each)
- [ ] The participant understood every task card without asking "what do you mean?" (if not, rewrite that task wording **now**)
- [ ] After T4, reopening the form and choosing the same lawn and **19 May 2027** still shows the date as available. If it says "reserved", stop: use a different T4 date per participant and tell me.
- [ ] The whole session took **25 minutes or less**
- [ ] The Google Form was submitted for P90 and P91
- [ ] `python -m ml.pull_events` worked, `python -m ml.forms_to_labels ...` worked, and `python -m ml.check_data` printed no problems (see section 6)
- [ ] Person B ran `features.py` on the pilot data **without errors** and looked at the output
- [ ] The website looks the planted-flaw version on staging (tiny button, plain terms page, etc.)

**All ticked: GO.** Anything not ticked: fix it, then re-run that part of the pilot. Do not start real sessions before it's all ticked.

## 6. Daily data routine (Person A, end of each day, about 10 minutes)

```bash
cd ~/uxsense && source .venv/bin/activate
set -a; source .env; set +a                      # loads the Supabase keys

# 1. Pull behaviour data from Supabase into events.db
python -m ml.pull_events

# 2. Download the Form CSV (Responses tab > three dots > Download responses)
#    and save it as data/raw/form_responses.csv, then:
python -m ml.forms_to_labels data/raw/form_responses.csv

# 3. Check that the two sources line up
python -m ml.check_data
```

`check_data` prints a line starting with `[!]` for every problem. **Fix problems the same day**, while the facilitator still remembers the session.

| Problem shown | What it means | Fix |
|---|---|---|
| Events with no participant or task | A link was opened without `?pid=...&task=...` | Delete those rows in Supabase: `delete from study_events where participant_id='anon' or task_id='none';` |
| Events but no Form label | Facilitator forgot to enter that session in the Form | Enter it in the Form from the note sheet |
| Form label but no events | The tracker did not log that task, or the participant ID in the link was wrong | Check the note sheet; if the data is truly missing, mark the session as excluded (see section 8) |
| Session with very few events | The tracker or page failed during that task | Same as above |
| Session much longer than 3 minutes | The task link was not changed between tasks | Note it; B may drop that session |
| Participant has fewer than 7 tasks | Session was incomplete | See section 8 |

Then clean test bookings from the website's database (Supabase SQL editor):
```sql
delete from bookings where customer_name ilike 'Test%';
```

Finally, **Person A sends Person B three files** (WhatsApp, Drive or email, never git): `data/raw/events.db`, `data/raw/study_labels.csv`, `data/raw/sus_scores.csv`. Person B puts them in their own `data/raw/` folder.

**Never share the Supabase service key. Person B never needs it.**

## 7. Running one session (facilitator runbook)

1. Greet. Explain: *"We are testing a website, not you. There are no wrong answers. I can't help during the tasks."*
2. Participant reads and signs the consent form.
3. Open a **fresh incognito Chrome window**, maximized, on a laptop with a mouse.
4. For each task T1 to T7:
   1. Open that task's link (`?pid=P07&task=T3` etc.) and wait for the page to load.
   2. Read the task card out loud, exactly as written. Hand over the card.
   3. Say "go". Watch silently. At 3:00 say "let's move on".
   4. Ask: *"How difficult was that? 1 very easy, 5 very hard."* Write the answer down at once.
   5. Write Yes/No for success on the note sheet.
5. After T7, enter the note sheet into the Google Form (Sections 1 and 2).
6. Hand the device to the participant to answer Section 3 (the 10 questions and the two optional comments).
7. Thank them. Do not discuss the planted flaws until all 15 sessions are done.

## 8. If something goes wrong

| Situation | What to do |
|---|---|
| Participant quits halfway | Do not enter them in the Form. Delete their events: `delete from study_events where participant_id='P07';`. The ID is not reused. |
| Site down or auto-login fails | Stop the session. Do not count it. Fix the problem, then run that participant again with a new ID. |
| Participant opened a new tab | The new tab logs as `anon`. Note it, delete the `anon` rows, and tell them to stay in one tab. |
| You gave a hint by accident | Mark that task as a failure (No) and write it in the notes. |
| Typo in the Form (wrong participant ID) | Edit the response in the Form, then re-download the CSV and re-run the routine. |
| `forms_to_labels` says a column is missing | A question title in the Form was edited. Copy the exact title from `study/google_form_questions.md`. |

## 9. Recruiting (start today)

- Recruit **15 people who have never used the RMK Farmhouse website** (not friends who helped build or test it).
- One person at a time, never in a group. Sessions take about 25 minutes. Book fixed time slots.
- Typical sources: classmates, hostel mates, juniors, family members who are comfortable with a computer.
- Message to copy:

> Hi! I'm doing a university project on website usability. Could you help with a 25 minute test? You'll do 7 short tasks on a website while I watch. It's anonymous and I'm testing the website, not you. When are you free on [day 1] or [day 2]?

## 10. What Person B does with the data

1. Put the three files in `data/raw/`.
2. `python -m ml.features` builds `data/processed/features.csv` (one row per participant per task, joined with labels).
3. Also compute features per **10-second window** to get more training rows.
4. Define the label (struggle = difficulty 4 or 5, or task failed), train the baseline and models, and evaluate with `GroupKFold` grouped by `participant_id`.
5. Tell Person A immediately if the data looks wrong (missing tasks, impossible values, one task with almost no events).

## 11. Privacy rules

- Participants are only a code (P01, P02...). No names, phone numbers, or emails in the Form, in the database, or in the repo.
- Signed consent forms stay on paper or in a private folder. They never go into git.
- Never commit `.env`, `events.db`, or the CSV files from `data/raw/`.
- The Supabase service key is only on Person A's computer.

## 12. Definition of done

- [ ] 15 participants (at least 10) complete, each with 7 tasks
- [ ] `check_data` shows **"All checks passed."**
- [ ] Person B has the three files and `features.py` runs on them
- [ ] The test bookings in the real database have been deleted
