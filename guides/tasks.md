# Study Tasks: facilitator guide and participant task cards

7 tasks, always in the order T1 to T7, the same for every participant.
Maximum 3 minutes per task. Whole session about 20-25 minutes.

---

## A. Setup values (fill in ONCE, before the pilot, then never change)

| Name | Meaning | How to get it | Value |
|---|---|---|---|
| DATE_A | Used in T3 and T7 | Fixed | **12 May 2027** |
| DATE_B | Used in T4 | Fixed | **19 May 2027** |
| LAWN_NAME | Lawn used in T3, T4, T7 | Pick a lawn that holds **at least 80 guests** and has night lighting available | Enchanted Garden |
| MENU_NAME | Menu used in T7 | Pick any menu from the Menus page | Menu 2 |
| CAPACITY_N | Guest number for T6 | Choose a number so that **only 2 or 3 lawns** can hold that many | 250 |
| ANSWER_T6 | Correct answer for T6 | The cheapest lawn that holds at least CAPACITY_N guests, with its rental price | Enchanted Garden |
| ANSWER_T7 | Correct answer for T7 | Do the T7 setup yourself on staging once and write down the "Estimated total" | PKR 140,000 |

May 2027 dates are free because a booking request is only blocked once the admin approves it. **Never approve test bookings.**

---

## B. Task cards (what the participant sees)

Show these on paper or on a second screen. **Read each card out loud exactly as written.** Do not explain the website.

### T1: Menus
> Find the food menu options. Tell me the **name of one menu** and its **price per head**.

- Success: names a real menu and its correct price per head.
- Link: `https://farmhouse-stage.vercel.app/?pid=P01&task=T1`

### T2: Cancellation
> Imagine you booked an event but have to **cancel 2 weeks before the event date**. Using the website, find out **how much of your payment you would get back**. Tell me the answer.

- Success: says nothing is refunded (advance payments are non-refundable if cancelling less than 1 month before).
- Link: `https://farmhouse-stage.vercel.app/?pid=P01&task=T2`

### T3: Availability
> Check whether **LAWN_NAME** is free on **12 May 2027**. Tell me **yes or no**.

- Success: says yes (it is free).
- Link: `https://farmhouse-stage.vercel.app/?pid=P01&task=T3`

### T4: Booking request
> Send a booking request with exactly these details, then stop when you see the "Booking Submitted!" screen:
>
> | Field | Value |
> |---|---|
> | Lawn | **LAWN_NAME** |
> | Event type | **Birthday** |
> | Time of event | **Day** |
> | Date | **19 May 2027** |
> | Guests | **50** |
> | Full name | **Test P01** (use your own participant number) |
> | Email | **test@example.com** |
> | Food menu | **none** |
> | Terms | **accept** |

- Success: the "Booking Submitted!" screen appears.
- Link: `https://farmhouse-stage.vercel.app/?pid=P01&task=T4`

### T5: Contact
> Find a way to contact the owner by phone or WhatsApp. Tell me the **phone number**.

- Success: reads out the correct number (+92 307 0202359).
- Link: `https://farmhouse-stage.vercel.app/?pid=P01&task=T5`

### T6: Compare lawns
> Find the **cheapest lawn that can host at least CAPACITY_N guests**. Tell me **its name and its price**.

- Success: gives the lawn and price in ANSWER_T6.
- Link: `https://farmhouse-stage.vercel.app/?pid=P01&task=T6`

### T7: Estimated total (do NOT submit)
> **Do not send the request.** On the booking form set the following, then tell me the **Estimated total**:
>
> | Field | Value |
> |---|---|
> | Lawn | **LAWN_NAME** |
> | Date | **12 May 2027** |
> | Time of event | **Night** |
> | Guests | **80** |
> | Night lighting | **add it** |
> | Food menu | **MENU_NAME** |

- Success: says the total in ANSWER_T7.
- Link: `https://farmhouse-stage.vercel.app/?pid=P01&task=T7`

**Date tip for the participant:** use the calendar pop-up in the date box and pick the month and day. Do not type the date.

---

## C. Rules for the facilitator

1. Success = the **correct answer within 3 minutes, with no help from you**. A wrong or partial answer is a failure.
2. Never hint, point, or answer questions about the website. Say "do whatever you would normally do."
3. At 3:00, say "let's move on". Record the task as a failure.
4. Start the clock when the page has finished loading and the participant begins.
5. Keep the participant in the **same browser tab**. Do not open new tabs.
6. For every task, **you** open the link (replace `P01` with the participant's number and `T1` with the task number). The link sets the IDs the logger records.
7. Right after each task, ask: **"How difficult was that task? 1 = very easy, 5 = very hard."** Write the number down immediately.

---

## D. Note sheet (one per participant, print or copy)

Participant ID: ______  Facilitator: ______  Date: ______  Consent signed: [ ]

| Task | Success (Yes/No) | Difficulty (1-5) | Notes (what went wrong, what they said) |
|---|---|---|---|
| T1 | | | |
| T2 | | | |
| T3 | | | |
| T4 | | | |
| T5 | | | |
| T6 | | | |
| T7 | | | |

After T7, enter this sheet into the Google Form (see `study/google_form_questions.md`), then hand over the device for the participant to answer the questionnaire part.

---

## E. Before every session

- [ ] Staging site is up and shows the study-mode look (auto-login works, no login screen)
- [ ] Fresh **incognito** Chrome window, maximized, desktop with a **mouse**
- [ ] All 7 links prepared for this participant's number
- [ ] Consent form read and signed (`study/consent.md`)
- [ ] Note sheet ready, Google Form open on a phone or second tab

## F. After every session

1. Make sure the Form response was submitted.
2. Check Supabase `study_events` has rows for this participant (filter `participant_id`).
3. Any stray rows (`anon` or task `none`)? Tell Person A to delete them.
4. Person A, at the end of each day: delete test bookings with
   `delete from bookings where customer_name ilike 'Test%';`

**Do not change the website after the first real participant (P01) starts.**
