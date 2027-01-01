# 1 seat, 100 log 🎟️

Maine 100 fake users se ek hi seat book karwayi, same time pe. **100 ke 100 ko "BOOKED" mil gaya.** Seat sirf ek thi.

Is chhote se Python project mein dekho ye bug kaise aata hai aur kaise fix hota hai. Is bug ka naam hai **race condition**.

## Chalao

Sirf Python 3 chahiye. Kuch install nahi karna.

```bash
git clone https://github.com/SusmitaSen681/seat-booking-race-condition.git
cd seat-booking-race-condition
python3 seat_booking_demo.py
```

Windows pe `python3` ki jagah `python` likhna.

Aisa output aayega:

```text
1 seat, 100 log

TEST 1: check, phir book         100 logon ko BOOKED mila
TEST 2: do baar check              3 logon ko BOOKED mila
TEST 3: check + book ek saath      1 logon ko BOOKED mila

TEST 4: payment fail ho gayi
  User 1 ne seat roki:        seat mil gayi
  User 2 ne turant try kiya:  seat nahi mili
  2 second baad User 2:       seat mil gayi
  User 1 ab paise de toh:     nahi chalega, refund
  User 2 ne paise diye:       pakki
```

> TEST 2 ka number har baar badlega, kabhi 1 bhi aa sakta hai. Yahi race condition ki dikkat hai: bug kabhi dikhta hai, kabhi chhup jaata hai.

## Galti kahan thi?

Ek ticket counter socho. Do log ek saath poochte hain, "A7 khali hai?" Dono ko jawab milta hai "haan". Dono paise nikaalne lagte hain. Kisi ne seat rokne ko bola hi nahi.

```mermaid
sequenceDiagram
    participant R as Ribhu
    participant DB as Database
    participant S as Susmita
    R->>DB: A7 khali hai?
    DB-->>R: Haan
    S->>DB: A7 khali hai?
    DB-->>S: Haan
    Note over R,S: Dono payment kar rahe hain
    R->>DB: A7 book karo
    DB-->>R: BOOKED
    S->>DB: A7 book karo
    DB-->>S: BOOKED (ye bug hai)
```

Problem check karne mein nahi hai, aur book karne mein bhi nahi. Problem **dono ke beech ke gap** mein hai.

## Fix: ek line

```sql
UPDATE seats SET owner = 'User 1'
WHERE id = 'A7' AND owner IS NULL
```

Matlab: seat mere naam karo, **lekin tabhi jab wo abhi bhi khali ho**. Check aur book ek hi step mein ho gaya, toh gap bacha hi nahi.

Phir dekho kitni rows badli:

- **1 row:** seat aapki
- **0 row:** koi aur pehle le gaya

## Chaaron tests ka matlab

| Test | Kya karta hai | Result |
|---|---|---|
| 1 | Check, payment, phir book | Sabko seat mil jaati hai ❌ |
| 2 | Payment ke baad dobara check | Gap chhota hua, khatam nahi ❌ |
| 3 | Pehle seat roko, phir payment | Sirf ek ko seat ✅ |
| 4 | Payment fail ho jaaye toh? | Seat thodi der mein wapas khul jaati hai ✅ |

## Isme kya hai, kya nahi

**Hai**
- Race condition ka chalta hua example
- Database se seat lock karna
- Time pe payment na ho toh seat wapas kholna
- Late payment ko pakadna, taaki refund ho sake

**Nahi hai**
- Asli payment. Code bas thoda wait karta hai.
- Asli network. TEST 2 mein 0.02 second ka delay maine khud daala hai.
- Website, login ya API
- Bade scale ka setup, jaise kai servers ya queue

Ye seekhne ke liye hai. Isko seedha asli booking app mein mat lagana.

## Interview mein kaam aayega

"BookMyShow design karo" pe ye sawaal aa sakte hain:

1. **Do log ek hi seat pe aa gaye toh?** Check aur book ek hi step mein karo.
2. **Seat rok li par payment nahi kiya?** Hold pe time limit lagao.
3. **Time khatam hone ke baad payment aaya?** Dekho seat abhi bhi usi ki hai ya nahi. Nahi hai toh refund.
4. **Aur kaunse tareeke hain?** `SELECT ... FOR UPDATE`, version number wali optimistic locking, ya Redis lock expiry ke saath.

## Khud try karo

- `USERS` ko 100 se 10 karo. TEST 2 mein kya badla?
- `network()` ka delay 0.02 se 0.2 karo. Ab kitne logon ko seat mili?
- Ek ki jagah 5 seats rakh ke dekho.

---

Banaya hai [Susmita Sen](https://github.com/SusmitaSen681) ne. Aise aur topics Instagram pe: [@ribhu_susmita](https://www.instagram.com/ribhu_susmita/)
