# 1 seat, 100 users 🎟️

I sent 100 fake users to book the same seat at the same time. **All 100 of them got "BOOKED".** There was only one seat.

This small Python project shows how that bug happens and how to fix it. The bug is called a **race condition**.

## Run it

You only need Python 3. There is nothing to install.

```bash
git clone https://github.com/SusmitaSen681/seat-booking-race-condition.git
cd seat-booking-race-condition
python3 seat_booking_demo.py
```

On Windows, type `python` instead of `python3`.

The program prints its results in Hinglish. In English, one run looked like this:

| Test | Users who got "BOOKED" |
|---|---|
| 1. Check, then book | 100 |
| 2. Check twice | 3 |
| 3. Check and book together | 1 |

Test 4 then shows what happens when a payment fails.

> The number in Test 2 changes on every run, and sometimes it is 1. That is what makes race conditions hard to catch: the bug shows up on one run and hides on the next.

## What went wrong?

Think of a ticket counter. Two people ask at the same moment, "Is A7 free?" Both hear "yes". Both reach for their wallets. Nobody asked the counter to hold the seat.

```mermaid
sequenceDiagram
    participant R as Ribhu
    participant DB as Database
    participant S as Susmita
    R->>DB: Is A7 free?
    DB-->>R: Yes
    S->>DB: Is A7 free?
    DB-->>S: Yes
    Note over R,S: Both are paying
    R->>DB: Book A7
    DB-->>R: BOOKED
    S->>DB: Book A7
    DB-->>S: BOOKED (this is the bug)
```

Checking is fine. Booking is fine. The problem is the **gap between them**.

## The one-line fix

```sql
UPDATE seats SET owner = 'User 1'
WHERE id = 'A7' AND owner IS NULL
```

This says: give me the seat, **but only if it is still free**. The check and the booking are now a single step, so there is no gap left.

Then look at how many rows changed:

- **1 row:** the seat is yours
- **0 rows:** someone else got there first

## The four tests

| Test | What it does | Result |
|---|---|---|
| 1 | Check, pay, then book | Everyone gets the seat ❌ |
| 2 | Check again after paying | The gap is smaller, but still there ❌ |
| 3 | Hold the seat first, then pay | Only one person gets it ✅ |
| 4 | The payment fails | The seat opens up again after a short wait ✅ |

## What's in here, and what isn't

**Included**
- A working example of a race condition
- Holding a seat using the database
- Releasing the seat if the payment doesn't arrive in time
- Catching a late payment, so it can be refunded

**Not included**
- Real payments. The code just waits for a moment.
- A real network. I added the 0.02 second delay in Test 2 myself.
- A website, login or API
- A large-scale setup with many servers or a queue

This project is for learning. Please don't copy it straight into a real booking app.

## Useful for interviews

If you are asked to "design BookMyShow", expect questions like these:

1. **What if two people pick the same seat?** Check and book in a single step.
2. **What if someone holds a seat and never pays?** Put a time limit on the hold.
3. **What if the payment arrives after the hold expires?** Check whether the seat is still theirs. If it isn't, refund them.
4. **What other approaches are there?** `SELECT ... FOR UPDATE`, optimistic locking with a version number, or a Redis lock with an expiry.

## Try it yourself

- Change `USERS` from 100 to 10. What happens in Test 2?
- Change the delay in `network()` from 0.02 to 0.2. How many people get the seat now?
- Use 5 seats instead of 1.

---

Made by [Susmita Sen](https://github.com/SusmitaSen681). More topics like this on Instagram: [@ribhu_susmita](https://www.instagram.com/ribhu_susmita/)
