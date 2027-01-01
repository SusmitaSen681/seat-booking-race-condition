# Experiment: 1 seat, 100 log, ek hi time pe Book dabaya.
# Run: python3 seat_booking_demo.py   (kuch install nahi karna)

import os
import random
import sqlite3
import tempfile
import threading
import time

USERS = 100
HOLD = 2  # itne second tak seat ruki rahegi (asli app mein kuch minute)
DB = os.path.join(tempfile.gettempdir(), "seat_demo.db")


def connect():
    return sqlite3.connect(DB, timeout=30)


def seat_khali(db):
    return db.execute("SELECT owner FROM seats WHERE id='A7'").fetchone()[0] is None


def payment():
    time.sleep(random.uniform(0.3, 1.0))  # nakli payment


def network():
    time.sleep(0.02)  # app se database tak jaane ka time


def test_1(db, user):
    """Seat khali hai? Payment lo, book karo."""
    if not seat_khali(db):
        return False
    payment()
    db.execute("UPDATE seats SET owner=? WHERE id='A7'", (user,))
    db.commit()
    return True


def test_2(db, user):
    """Payment ke baad ek baar aur check karo."""
    if not seat_khali(db):
        return False
    payment()
    if not seat_khali(db):
        return False
    network()
    db.execute("UPDATE seats SET owner=? WHERE id='A7'", (user,))
    db.commit()
    return True


def seat_lock(db, user):
    """Seat rok lo. True matlab seat mili."""
    now = time.time()
    # Jisne time pe paise nahi diye, uski seat wapas khol do
    db.execute(
        "UPDATE seats SET owner=NULL WHERE id='A7' AND paid=0 AND hold_till < ?",
        (now,),
    )
    # YAHI WO EK LINE HAI: check + book ek saath
    result = db.execute(
        "UPDATE seats SET owner=?, hold_till=? WHERE id='A7' AND owner IS NULL",
        (user, now + HOLD),
    )
    db.commit()
    return result.rowcount == 1


def seat_pakki(db, user):
    """Paise aa gaye. Seat abhi bhi isi user ki hai toh pakki karo."""
    result = db.execute(
        "UPDATE seats SET paid=1 WHERE id='A7' AND owner=? AND paid=0", (user,)
    )
    db.commit()
    return result.rowcount == 1


def test_3(db, user):
    """Pehle seat lock karo (check + book ek saath), phir payment."""
    if not seat_lock(db, user):
        return False
    payment()
    return seat_pakki(db, user)


def reset():
    db = connect()
    db.execute("DROP TABLE IF EXISTS seats")
    db.execute(
        "CREATE TABLE seats (id TEXT PRIMARY KEY, owner TEXT, hold_till REAL, paid INTEGER)"
    )
    db.execute("INSERT INTO seats VALUES ('A7', NULL, 0, 0)")
    db.commit()
    db.close()


def run(naam, booking):
    reset()

    booked = []
    start = threading.Barrier(USERS)  # sab ek saath daudenge

    def user_aaya(n):
        db = connect()
        start.wait()
        if booking(db, f"User {n}"):
            booked.append(n)
        db.close()

    log = [threading.Thread(target=user_aaya, args=(n,)) for n in range(1, USERS + 1)]
    for t in log:
        t.start()
    for t in log:
        t.join()
    print(f"{naam:<32} {len(booked):>3} logon ko BOOKED mila")


print(f"\n1 seat, {USERS} log\n")
run("TEST 1: check, phir book", test_1)
run("TEST 2: do baar check", test_2)
run("TEST 3: check + book ek saath", test_3)


def test_4():
    """Payment fail ho jaaye toh seat wapas khulni chahiye."""
    reset()
    db = connect()
    jawab = {True: "seat mil gayi", False: "seat nahi mili"}
    print("\nTEST 4: payment fail ho gayi")
    print("  User 1 ne seat roki:       ", jawab[seat_lock(db, "User 1")])
    print("  User 2 ne turant try kiya: ", jawab[seat_lock(db, "User 2")])
    time.sleep(HOLD + 0.1)  # User 1 ne paise nahi diye
    print(f"  {HOLD} second baad User 2:      ", jawab[seat_lock(db, "User 2")])
    print("  User 1 ab paise de toh:    ", "pakki" if seat_pakki(db, "User 1") else "nahi chalega, refund")
    print("  User 2 ne paise diye:      ", "pakki" if seat_pakki(db, "User 2") else "nahi chalega, refund")
    db.close()


test_4()
print()
