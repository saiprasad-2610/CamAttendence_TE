import cv2
import numpy as np
from deepface import DeepFace
from datetime import datetime
from database import load_all_students, mark_attendance

THRESHOLD      = 10.0   # Facenet euclidean distance threshold
FRAME_SKIP     = 5
CONFIRM_FRAMES = 5
WINDOW         = "Attendance System  [Q = quit]"

def _get_encoding(frame):
    try:
        result = DeepFace.represent(
            img_path=frame,
            model_name="Facenet",
            enforce_detection=True,
            detector_backend="opencv"
        )
        return np.array(result[0]["embedding"])
    except:
        return None

def _best_match(enc, students):
    best_dist = float("inf")
    best_student = None
    for s in students:
        for known_enc in s["encodings"]:
            dist = np.linalg.norm(enc - known_enc)
            if dist < best_dist:
                best_dist = dist
                best_student = s
    if best_dist < THRESHOLD:
        return best_student, best_dist
    return None, best_dist

def _draw_hud(frame, marked_today, total):
    ts  = datetime.now().strftime("%Y-%m-%d  %H:%M:%S")
    pct = (len(marked_today) / total * 100) if total else 0
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (300, 55), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.55, frame, 0.45, 0, frame)
    cv2.putText(frame, ts, (8, 18),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
    cv2.putText(frame,
                f"Present: {len(marked_today)}/{total} ({pct:.0f}%)",
                (8, 42), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 120), 1)

def run_attendance():
    students = load_all_students()
    total    = len(students)
    if not students:
        print("[ATTEND] No students registered.")
        return

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("[ERROR] Cannot open webcam.")
        return

    marked_today   = set()
    confirm_buffer = {}
    frame_count    = 0

    print(f"[ATTEND] Watching for {total} students... Press Q to quit.\n")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_count += 1
        if frame_count % FRAME_SKIP == 0:
            enc = _get_encoding(frame)
            if enc is not None:
                match, dist = _best_match(enc, students)
                if match:
                    sid  = match["id"]
                    name = match["name"]
                    roll = match["roll_no"]
                    confirm_buffer[sid] = confirm_buffer.get(sid, 0) + 1
                    conf  = confirm_buffer[sid]
                    color = (0, 220, 0) if sid in marked_today else (0, 200, 200)
                    label = f"{name} ({roll})" + (" ✓" if sid in marked_today else f" [{conf}/{CONFIRM_FRAMES}]")
                    cv2.putText(frame, label, (20, 80),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
                    if conf >= CONFIRM_FRAMES and sid not in marked_today:
                        mark_attendance(sid, name)
                        marked_today.add(sid)
                else:
                    cv2.putText(frame, "Unknown", (20, 80),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 220), 2)

        _draw_hud(frame, marked_today, total)
        cv2.imshow(WINDOW, frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    print(f"\n[ATTEND] Session ended. {len(marked_today)} student(s) marked present.")

def mark_from_image(image_path):
    students = load_all_students()
    if not students:
        print("[ATTEND] No students registered.")
        return
    frame = cv2.imread(image_path)
    enc   = _get_encoding(frame)
    if enc is not None:
        match, dist = _best_match(enc, students)
        if match:
            mark_attendance(match["id"], match["name"])
        else:
            print("[ATTEND] Unknown face.")
    else:
        print("[ATTEND] No face found in image.")