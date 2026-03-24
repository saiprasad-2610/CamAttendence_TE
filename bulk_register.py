

import csv
import os
import sys
from register_student import register_student_images

CSV_FILE = "students.csv"

def bulk_register(csv_path: str):
    if not os.path.exists(csv_path):
        print(f"[ERROR] File not found: {csv_path}")
        return

    success = 0
    failed  = 0
    skipped = 0

    with open(csv_path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)

        # Validate columns
        required = {"roll_no", "name", "front", "left", "right"}
        if not required.issubset(reader.fieldnames):
            print(f"[ERROR] CSV must have columns: {required}")
            print(f"        Found: {reader.fieldnames}")
            return

        rows = list(reader)
        total = len(rows)
        print(f"\n[BULK] Found {total} students in CSV\n")
        print("-" * 60)

        for i, row in enumerate(rows, 1):
            name    = row["name"].strip()
            roll_no = row["roll_no"].strip()
            front   = row["front"].strip().strip('"')
            left    = row["left"].strip().strip('"')
            right   = row["right"].strip().strip('"')

            print(f"\n[{i}/{total}] Registering: {name} ({roll_no})")

            # Check if image files exist
            missing = [p for p in [front, left, right] if not os.path.exists(p)]
            if missing:
                print(f"  [SKIP] Missing image files:")
                for m in missing:
                    print(f"         {m}")
                skipped += 1
                continue

            result = register_student_images(name, roll_no, front, left, right)
            if result:
                success += 1
            else:
                failed += 1

    print("\n" + "=" * 60)
    print(f"  ✅ Success : {success}")
    print(f"  ❌ Failed  : {failed}")
    print(f"  ⏭️  Skipped : {skipped}")
    print(f"  Total     : {total}")
    print("=" * 60)


if __name__ == "__main__":
    # Allow passing CSV path as argument: python bulk_register.py my_students.csv
    path = sys.argv[1] if len(sys.argv) > 1 else CSV_FILE
    bulk_register(path)

