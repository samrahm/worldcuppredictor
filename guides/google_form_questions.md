# Google Form: exact questions

Create **one Google Form** called "UXSense session results". The facilitator fills in sections 1 and 2 from the note sheet; the participant fills in section 3.
The question titles below must be copied **exactly**, because `ml/forms_to_labels.py` finds the columns by title.

## Form settings
- Do **not** collect email addresses. Do not require sign-in.
- Do not limit to one response.
- Never ask for a name, phone number, or anything else that identifies the person. Participants are only a code like P07.

## Section 1: Session info (facilitator)

| Question title | Type | Required | Notes |
|---|---|---|---|
| `Participant ID` | Short answer | Yes | Response validation: Regular expression, "Matches", `^P\d{2}$`. Examples: P01, P12, P90 |
| `Facilitator` | Dropdown | Yes | Person A, Person B |

## Section 2: Task results (facilitator, from the note sheet)

Add these two questions for **each of T1 to T7** (14 questions). All required.

| Question title | Type | Options |
|---|---|---|
| `T1 success` | Multiple choice | Yes, No. Description: "Yes = correct answer within 3 minutes with no help." |
| `T1 difficulty (1-5)` | Linear scale 1 to 5 | Label 1 = "Very easy", 5 = "Very hard" |
| `T2 success` | Multiple choice | Yes, No |
| `T2 difficulty (1-5)` | Linear scale 1 to 5 | same labels |
| ... | | ... through `T7 success` and `T7 difficulty (1-5)` |

## Section 3: Questionnaire (participant)

Section description: *"Please think about the whole website you just used. 'System' means the website. Choose the option that matches how you feel. There are no right or wrong answers."*

These 10 questions are the standard System Usability Scale. Each is a **Linear scale 1 to 5**, label 1 = "Strongly disagree", 5 = "Strongly agree", required. Question titles (copy exactly, including the number at the start):

1. `SUS1 - I think that I would like to use this system frequently.`
2. `SUS2 - I found the system unnecessarily complex.`
3. `SUS3 - I thought the system was easy to use.`
4. `SUS4 - I think that I would need the support of a technical person to be able to use this system.`
5. `SUS5 - I found the various functions in this system were well integrated.`
6. `SUS6 - I thought there was too much inconsistency in this system.`
7. `SUS7 - I would imagine that most people would learn to use this system very quickly.`
8. `SUS8 - I found the system very cumbersome to use.`
9. `SUS9 - I felt very confident using the system.`
10. `SUS10 - I needed to learn a lot of things before I could get going with this system.`

Then two optional open questions (Paragraph, not required):
- `Most frustrating part`: "What was the most frustrating part of using the website?"
- `What would you improve first`: "If you could fix one thing, what would it be?"

## Getting the data out
1. In the Form, open the **Responses** tab.
2. Click the three dots, then **Download responses (.csv)**.
3. Save the file as `data/raw/form_responses.csv` in the `uxsense` repo (it is gitignored).
4. Run `python -m ml.forms_to_labels data/raw/form_responses.csv`. This writes `study_labels.csv` and `sus_scores.csv` (and drops the pilot participants P90 and P91).

## Test the Form first
Submit one fake response (ID `P90`) and run the script, so you know the column titles match before real sessions begin.
