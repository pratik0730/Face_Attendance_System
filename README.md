# Face Recognition Based Student Attendance Management System

## Fixed version

This package contains the corrected Python source for the project.

### Main fixes
- Fixed `get_students_with_faces()` SQL column: `student_id` instead of non-existent `id`.
- Fixed the mismatch between database records (dictionaries) and face-recognition code.
- Added validation for stored 128-value face encodings.
- Added safer webcam cleanup with `try/finally`.
- Improved webcam error messages.
- Enforced exactly one face during recognition.
- Kept SQLite database in `database/attendance.db`.
- Kept CSV/Excel export support.

## Run on Windows

Use Python 3.10 64-bit.

```powershell
cd D:\project\Face_Attendance_System
.\venv\Scripts\activate
python -m pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
python main.py
```

If `face-recognition` installation fails because `dlib` needs a C++ compiler, install Visual Studio Build Tools with Desktop development with C++ and the Windows SDK, then run the installation again.

## Camera controls
- Registration: ENTER captures the detected single face; Q cancels.
- Attendance: ENTER confirms the recognized student; Q cancels.

The included `venv` folder from the original ZIP is intentionally not included in this cleaned package. Recreate it locally so the package is smaller and does not contain machine-specific installed files.
