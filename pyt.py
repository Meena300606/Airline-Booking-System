import sqlite3

con = sqlite3.connect('hrdb.db')

# ── Setup database ────────────────────────────────────────────────────────────
def setup_db():
    cur = con.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS economic2 (
        boarding TEXT, destination TEXT, adno TEXT, day TEXT, time TEXT)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS common2 (
        boarding TEXT, destination TEXT, adno TEXT, day TEXT, time TEXT)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS eco (
        boarding TEXT, destination TEXT, day TEXT, time TEXT, class TEXT, fare REAL)""")

    cur.execute("SELECT COUNT(*) FROM eco")
    if cur.fetchone()[0] == 0:
        flights = [
            ('New York',  'Chicago',       'Sunday',    '1:00 AM', 'Economic',     2500),
            ('New York',  'Dallas',        'Monday',    '1:00 AM', 'BusinessClass',4000),
            ('New York',  'San Francisco', 'Tuesday',   '1:00 AM', 'Economic',     5500),
            ('Chicago',   'New York',      'Wednesday', '1:00 AM', 'Economic',     3500),
            ('Chicago',   'New York',      'Wednesday', '7:00 AM', 'BusinessClass',2500),
            ('Dallas',    'Washington',    'Monday',    '7:00 AM', 'Economic',     3000),
            ('Dallas',    'New York',      'Friday',    '7:00 AM', 'BusinessClass',4500),
            ('Washington','Dallas',        'Monday',    '7:00 AM', 'Economic',     3000),
        ]
        cur.executemany("INSERT INTO eco VALUES (?,?,?,?,?,?)", flights)
    con.commit()

# ── Helper: pick from a list ──────────────────────────────────────────────────
def pick(prompt, options):
    print(f"\n{prompt}")
    for i, opt in enumerate(options, 1):
        print(f"  {i}. {opt}")
    while True:
        choice = input("Enter number: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(options):
            return options[int(choice) - 1]
        print("  Invalid choice, try again.")

# ── 1. Book a Flight ──────────────────────────────────────────────────────────
def book_flight():
    print("\n===== BOOK A FLIGHT =====")

    cities  = ["New York", "Chicago", "Dallas", "San Francisco", "Washington"]
    days    = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
    times   = ["1:00 AM", "7:00 AM", "1:00 PM", "4:00 PM", "9:00 PM"]
    classes = ["Economic", "BusinessClass"]

    boarding    = pick("Select boarding city:", cities)
    destination = pick("Select destination city:", cities)

    if boarding == destination:
        print("\n  ERROR: Boarding and destination can't be the same city!")
        return

    adno  = input("\nEnter last 4 digits of your Citizenship Number: ").strip()
    if not adno:
        print("\n  ERROR: Citizenship number can't be empty!")
        return

    seat_class = pick("Choose class:", classes)
    day        = pick("Choose day of travel:", days)
    time       = pick("Choose time of flight:", times)

    cur = con.cursor()
    record = (boarding, destination, adno, day, time)

    if seat_class == "Economic":
        cur.execute("INSERT INTO economic2 VALUES (?,?,?,?,?)", record)
    else:
        cur.execute("INSERT INTO common2 VALUES (?,?,?,?,?)", record)

    con.commit()
    print("\n  ✔ Your seat has been reserved successfully!")

    # Show booking
    if seat_class == "Economic":
        cur.execute("SELECT * FROM economic2 WHERE adno=?", (adno,))
    else:
        cur.execute("SELECT * FROM common2 WHERE adno=?", (adno,))

    rows = cur.fetchall()
    print("\n  Your booking details:")
    print(f"  {'Boarding':<15} {'Destination':<15} {'ID':<8} {'Day':<12} {'Time'}")
    print("  " + "-"*60)
    for row in rows:
        print(f"  {row[0]:<15} {row[1]:<15} {row[2]:<8} {row[3]:<12} {row[4]}")

# ── 2. Search Flights ─────────────────────────────────────────────────────────
def search_flights():
    print("\n===== SEARCH FLIGHTS =====")

    cities = ["New York", "Chicago", "Dallas", "San Francisco", "Washington"]
    days   = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]

    boarding    = pick("Select boarding city:", cities)
    destination = pick("Select destination city:", cities)

    if boarding == destination:
        print("\n  ERROR: Boarding and destination can't be the same!")
        return

    day = pick("Choose day of travel:", days)

    cur = con.cursor()
    cur.execute("SELECT * FROM eco WHERE boarding=? AND destination=? AND day=?", (boarding, destination, day))
    results = cur.fetchall()

    if results:
        print(f"\n  Flights found ({len(results)}):")
        print(f"  {'Boarding':<15} {'Destination':<15} {'Day':<12} {'Time':<10} {'Class':<15} {'Fare'}")
        print("  " + "-"*70)
        for r in results:
            print(f"  {r[0]:<15} {r[1]:<15} {r[2]:<12} {r[3]:<10} {r[4]:<15} ${r[5]}")
    else:
        print("\n  No flights found for this route and day.")

# ── 3. Cancel Booking ─────────────────────────────────────────────────────────
def cancel_booking():
    print("\n===== CANCEL BOOKING =====")

    adno = input("Enter last 4 digits of your Citizenship Number: ").strip()
    if not adno:
        print("\n  ERROR: Citizenship number can't be empty!")
        return

    classes = ["Economic", "BusinessClass"]
    cities  = ["New York", "Chicago", "Dallas", "San Francisco", "Washington"]

    seat_class = pick("Choose your class:", classes)
    boarding   = pick("Select your boarding city:", cities)

    cur = con.cursor()

    if seat_class == "Economic":
        cur.execute("SELECT * FROM economic2 WHERE adno=? AND boarding=?", (adno, boarding))
        rows = cur.fetchall()
        if not rows:
            print("\n  No booking found with those details.")
            return
        cur.execute("DELETE FROM economic2 WHERE adno=? AND boarding=?", (adno, boarding))
    else:
        cur.execute("SELECT * FROM common2 WHERE adno=? AND boarding=?", (adno, boarding))
        rows = cur.fetchall()
        if not rows:
            print("\n  No booking found with those details.")
            return
        cur.execute("DELETE FROM common2 WHERE adno=? AND boarding=?", (adno, boarding))

    con.commit()
    print("\n  ✔ Your reservation has been cancelled successfully!")

# ── Main Menu ─────────────────────────────────────────────────────────────────
def main():
    setup_db()
    while True:
        print("\n╔══════════════════════════════════╗")
        print("║   Simple Airline Booking System  ║")
        print("╠══════════════════════════════════╣")
        print("║  1. Book a Flight                ║")
        print("║  2. Search Flights               ║")
        print("║  3. Cancel Booking               ║")
        print("║  4. Exit                         ║")
        print("╚══════════════════════════════════╝")

        choice = input("Choose an option (1-4): ").strip()

        if choice == '1':
            book_flight()
        elif choice == '2':
            search_flights()
        elif choice == '3':
            cancel_booking()
        elif choice == '4':
            print("\n  Goodbye! Safe travels! ✈")
            break
        else:
            print("\n  Invalid option, please enter 1-4.")

    con.close()

main()