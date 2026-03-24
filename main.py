"""
main.py
───────
Menu-driven entry point for the Face Attendance System.
"""

from database import init_db, list_students, get_attendance_report
from register_student import register_student_camera, register_student_images
from attendance import run_attendance, mark_from_image
from datetime import date


BANNER = """
╔══════════════════════════════════════════════╗
║       FACE ATTENDANCE MANAGEMENT SYSTEM      ║
║              Powered by face_recognition     ║
╚══════════════════════════════════════════════╝
"""

MENU = """
  [1]  Register student (webcam — 3 angles)
  [2]  Register student (from image files)
  [3]  Start live attendance (webcam)
  [4]  Mark attendance from image
  [5]  View today's attendance report
  [6]  View report for a specific date
  [7]  List all registered students
  [0]  Exit
"""


def _print_report(rows, target_date: str):
    print(f"\n  ── Attendance Report: {target_date} ──")
    if not rows:
        print("  No records found.")
        return
    print(f"  {'Roll No':<12} {'Name':<25} {'Time':<10} {'Status'}")
    print("  " + "-" * 55)
    for r in rows:
        # MySQL returns time as timedelta — convert to HH:MM:SS string
        t = r['time']
        if hasattr(t, 'seconds'):
            total = int(t.total_seconds())
            h, rem = divmod(total, 3600)
            m, s   = divmod(rem, 60)
            t = f"{h:02}:{m:02}:{s:02}"
        print(f"  {r['roll_no']:<12} {r['name']:<25} {str(t):<10} {r['status']}")
    print()


def main():
    print(BANNER)
    init_db()

    while True:
        print(MENU)
        choice = input("  Select option: ").strip()

        # ── Register via webcam ────────────────────────────────────────────
        if choice == "1":
            name    = input("  Student name   : ").strip()
            roll_no = input("  Roll number    : ").strip()
            if name and roll_no:
                register_student_camera(name, roll_no)
            else:
                print("  [!] Name and roll number are required.")

        # ── Register via image files ────────────────────────────────────────
        elif choice == "2":
            name    = input("  Student name   : ").strip()
            roll_no = input("  Roll number    : ").strip()
            front   = input("  Front image path  : ").strip()
            left    = input("  Left  image path  : ").strip()
            right   = input("  Right image path  : ").strip()
            if all([name, roll_no, front, left, right]):
                register_student_images(name, roll_no, front, left, right)
            else:
                print("  [!] All fields are required.")

        # ── Live attendance ────────────────────────────────────────────────
        elif choice == "3":
            run_attendance()

        # ── Attendance from image ──────────────────────────────────────────
        elif choice == "4":
            path = input("  Image file path: ").strip()
            if path:
                mark_from_image(path)
            else:
                print("  [!] Path required.")

        # ── Today's report ─────────────────────────────────────────────────
        elif choice == "5":
            today = date.today().isoformat()
            rows  = get_attendance_report(today)
            _print_report(rows, today)

        # ── Specific date report ───────────────────────────────────────────
        elif choice == "6":
            d = input("  Enter date (YYYY-MM-DD): ").strip()
            rows = get_attendance_report(d)
            _print_report(rows, d)

        # ── List students ──────────────────────────────────────────────────
        elif choice == "7":
            students = list_students()
            print(f"\n  ── Registered Students ({len(students)}) ──")
            print(f"  {'ID':<5} {'Roll No':<12} {'Name':<25} {'Registered At'}")
            print("  " + "-" * 60)
            for s in students:
                print(f"  {s['id']:<5} {s['roll_no']:<12} {s['name']:<25} {s['registered_at']}")
            print()

        # ── Exit ───────────────────────────────────────────────────────────
        elif choice == "0":
            print("  Goodbye! 👋")
            break

        else:
            print("  [!] Invalid option. Please try again.")


if __name__ == "__main__":
    main()
