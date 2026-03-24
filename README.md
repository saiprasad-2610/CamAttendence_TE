# 📸 Face Attendance Management System

A Python-based attendance system using facial recognition.
Students are registered with **3 angle photos** (front, left, right) for higher accuracy.

---

## 📁 Project Structure

```
attendance_system/
├── main.py               ← Menu-driven entry point (run this)
├── database.py           ← SQLite DB: students + attendance tables
├── register_student.py   ← Register students (webcam or image files)
├── attendance.py         ← Live camera detection + mark attendance
├── requirements.txt      ← Python dependencies
└── attendance.db         ← Auto-created SQLite database
```

---

## ⚙️ Installation

### Step 1 — Install system dependencies (Ubuntu/Debian)
```bash
sudo apt-get update
sudo apt-get install -y build-essential cmake libopenblas-dev liblapack-dev \
                         libx11-dev libgtk-3-dev python3-dev
```

### Step 2 — Install Python packages
```bash
pip install -r requirements.txt
```
> **Note:** `face_recognition` requires `dlib` which compiles from source — takes 5–10 min.

### Step 3 — Run the system
```bash
python main.py
```

---

## 🚀 Usage

### Register a Student (Webcam)
1. Select option **[1]** from the menu
2. Enter student name and roll number
3. The webcam opens — follow the prompts:
   - Press **SPACE** to capture **Front** angle
   - Press **SPACE** to capture **Left** angle
   - Press **SPACE** to capture **Right** angle
4. Press **Q** to abort at any time

### Register a Student (From Image Files)
- Select option **[2]** and provide paths to 3 photos

### Take Attendance
- Select option **[3]** — webcam opens
- Point camera at the class; system auto-marks once a face is confirmed
- Each student is marked **once per day**
- Press **Q** to end the session

### View Reports
- Option **[5]** — today's attendance
- Option **[6]** — any date (YYYY-MM-DD format)

---

## ⚙️ Tuning Parameters (attendance.py)

| Parameter        | Default | Effect                                    |
|-----------------|---------|-------------------------------------------|
| `TOLERANCE`      | 0.45    | Lower = stricter matching (0.4–0.6 range) |
| `FRAME_SKIP`     | 3       | Higher = faster but less responsive       |
| `CONFIRM_FRAMES` | 5       | More = fewer false positives              |

---

## 🗄️ Database Schema

### `students` table
| Column           | Type | Description                        |
|-----------------|------|------------------------------------|
| id              | INT  | Primary key                        |
| name            | TEXT | Student full name                  |
| roll_no         | TEXT | Unique roll number                 |
| encoding_front  | BLOB | 128-d face encoding (front angle)  |
| encoding_left   | BLOB | 128-d face encoding (left angle)   |
| encoding_right  | BLOB | 128-d face encoding (right angle)  |
| registered_at   | TS   | Registration timestamp             |

### `attendance` table
| Column     | Type | Description                         |
|-----------|------|-------------------------------------|
| id        | INT  | Primary key                         |
| student_id| INT  | FK → students.id                    |
| date      | DATE | Attendance date (YYYY-MM-DD)        |
| time      | TIME | Time of detection (HH:MM:SS)        |
| status    | TEXT | "Present" (Absent = no record)      |

---

## 📌 Tips
- **Good lighting** dramatically improves recognition accuracy
- Capture photos in the **same environment** the camera will be used
- The confirmation bar in the live view must fill completely before marking
- Green box = high confidence, Yellow = borderline, Red = unknown
