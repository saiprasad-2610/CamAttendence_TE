import cv2
import numpy as np
from deepface import DeepFace
from database import save_student

WINDOW  = "Register Student"
ANGLES  = ["FRONT", "LEFT", "RIGHT"]
PROMPTS = [
    "Look straight at the camera",
    "Turn your head slightly to the LEFT",
    "Turn your head slightly to the RIGHT",
]

def _get_encoding(frame):
    """Get 128-d face embedding from frame using DeepFace."""
    try:
        result = DeepFace.represent(
            img_path=frame,
            model_name="Facenet",
            enforce_detection=True,
            detector_backend="opencv"
        )
        return np.array(result[0]["embedding"])
    except Exception as e:
        print(f"  [DEBUG] {e}")
        return None
def _overlay_text(frame, line1, line2=""):
    h, w = frame.shape[:2]
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, h - 80), (w, h), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)
    cv2.putText(frame, line1, (10, h - 50),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
    if line2:
        cv2.putText(frame, line2, (10, h - 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 200, 200), 1)

def capture_encodings_from_camera(name):
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("[ERROR] Cannot open webcam.")
        return [None, None, None]

    encodings  = []
    angle_idx  = 0

    print(f"\n[REGISTER] Starting capture for: {name}")
    print("  Press SPACE to capture | Press Q to abort\n")

    while angle_idx < len(ANGLES):
        ret, frame = cap.read()
        if not ret:
            break

        display = frame.copy()
        enc = _get_encoding(frame)
        status = "Face detected — press SPACE" if enc is not None else "No face detected"
        _overlay_text(display,
                      f"Angle {angle_idx+1}/3 [{ANGLES[angle_idx]}]: {PROMPTS[angle_idx]}",
                      status)
        cv2.putText(display, f"Student: {name}", (10, 25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 0), 2)
        cv2.imshow(WINDOW, display)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            encodings = [None] * len(ANGLES)
            break
        if key == ord(' '):
            if enc is None:
                print(f"  [!] No face detected. Try again.")
                continue
            encodings.append(enc)
            print(f"  [✓] Captured {ANGLES[angle_idx]} angle.")
            angle_idx += 1

    cap.release()
    cv2.destroyAllWindows()
    while len(encodings) < 3:
        encodings.append(None)
    return encodings

def register_student_camera(name, roll_no):
    encodings = capture_encodings_from_camera(name)
    valid = [e for e in encodings if e is not None]
    if not valid:
        print("[REGISTER] No valid encodings. Registration cancelled.")
        return False
    student_id = save_student(name, roll_no, encodings[0], encodings[1], encodings[2])
    if student_id:
        print(f"[REGISTER] ✅  '{name}' registered (ID={student_id}).")
        return True
    return False

def register_student_images(name, roll_no, front, left, right):
    encodings = []
    for path in [front, left, right]:
        enc = _get_encoding(path)
        encodings.append(enc)
        print(f"  [{'✓' if enc is not None else '!'}] {path}")
    valid = [e for e in encodings if e is not None]
    if not valid:
        print("[REGISTER] No valid encodings. Registration cancelled.")
        return False
    student_id = save_student(name, roll_no, encodings[0], encodings[1], encodings[2])
    if student_id:
        print(f"[REGISTER] ✅  '{name}' registered (ID={student_id}).")
        return True
    return False