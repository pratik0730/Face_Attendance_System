import cv2
import face_recognition
import numpy as np


def capture_face_encoding():
    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        return None, "Could not open webcam. Check camera permissions and connection."

    encoding = None
    try:
        while True:
            success, frame = camera.read()
            if not success:
                return None, "Could not read a frame from the webcam."

            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            face_locations = face_recognition.face_locations(rgb_frame)
            face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

            for top, right, bottom, left in face_locations:
                cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)

            if len(face_encodings) == 1:
                cv2.putText(frame, "Face detected - Press ENTER",
                            (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
            elif len(face_encodings) == 0:
                cv2.putText(frame, "No face detected - Press Q to cancel",
                            (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
            else:
                cv2.putText(frame, "Only one face allowed - Press Q to cancel",
                            (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

            cv2.imshow("Face Registration", frame)
            key = cv2.waitKey(1) & 0xFF

            if key == 13 and len(face_encodings) == 1:
                encoding = face_encodings[0]
                break
            if key == ord("q"):
                break
    finally:
        camera.release()
        cv2.destroyAllWindows()

    if encoding is None:
        return None, "Face capture cancelled."
    return encoding, "Face captured successfully."


def encoding_to_bytes(encoding):
    return np.asarray(encoding, dtype=np.float64).tobytes()


def bytes_to_encoding(data):
    if data is None:
        return None
    encoding = np.frombuffer(data, dtype=np.float64)
    if encoding.size != 128:
        return None
    return encoding


def recognize_face(students):
    known_encodings = []
    known_students = []

    for student in students:
        if isinstance(student, dict):
            student_id = student.get("student_id")
            name = student.get("name")
            enrollment_no = student.get("enrollment_no")
            encoding_data = student.get("face_encoding")
        else:
            # Backward compatibility with tuple/list records.
            student_id, name, enrollment_no, encoding_data = student[:4]

        encoding = bytes_to_encoding(encoding_data)
        if encoding is None:
            continue

        known_encodings.append(encoding)
        known_students.append({
            "student_id": student_id,
            "name": name,
            "enrollment_no": enrollment_no,
        })

    if not known_encodings:
        return None, "No valid registered face found."

    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        return None, "Could not open webcam. Check camera permissions and connection."

    recognized_student = None
    try:
        while True:
            success, frame = camera.read()
            if not success:
                break

            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            face_locations = face_recognition.face_locations(rgb_frame)
            face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

            # Require exactly one face to avoid assigning attendance to the wrong person.
            if len(face_encodings) == 1:
                face_encoding = face_encodings[0]
                distances = face_recognition.face_distance(known_encodings, face_encoding)
                best_index = int(np.argmin(distances))
                best_distance = float(distances[best_index])

                if best_distance <= 0.50:
                    recognized_student = known_students[best_index]
                    label = recognized_student["name"]
                    color = (0, 255, 0)
                else:
                    label = "Unknown"
                    color = (0, 0, 255)

                top, right, bottom, left = face_locations[0]
                cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                cv2.putText(frame, label, (left, max(30, bottom + 30)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
            else:
                if len(face_encodings) == 0:
                    text = "No face detected"
                else:
                    text = "Only one face allowed"
                cv2.putText(frame, text, (20, 40),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
                recognized_student = None

            cv2.putText(frame, "ENTER = confirm | Q = cancel",
                        (20, 75), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.imshow("Face Attendance", frame)

            key = cv2.waitKey(1) & 0xFF
            if key == 13 and recognized_student is not None:
                break
            if key == ord("q"):
                recognized_student = None
                break
    finally:
        camera.release()
        cv2.destroyAllWindows()

    if recognized_student:
        return recognized_student, "Face recognized."
    return None, "Student not recognized."
