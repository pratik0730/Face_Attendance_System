import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from database import (
    initialize_database,
    add_student,
    get_students,
    get_student_count,
    get_today_attendance_count,
    get_attendance,
    mark_attendance,
    get_students_with_faces,
)
from face_recognition_utils import (
    capture_face_encoding,
    encoding_to_bytes,
    recognize_face,
)
from export import export_csv, export_excel


# Modern palette
BG = "#F5F7FB"
SURFACE = "#FFFFFF"
SIDEBAR = "#111827"
SIDEBAR_HOVER = "#1F2937"
SIDEBAR_ACTIVE = "#2563EB"
TEXT = "#111827"
MUTED = "#6B7280"
BORDER = "#E5E7EB"
PRIMARY = "#2563EB"
PRIMARY_HOVER = "#1D4ED8"
SUCCESS = "#16A34A"
SUCCESS_BG = "#DCFCE7"
DANGER = "#DC2626"
DANGER_BG = "#FEE2E2"
INFO_BG = "#DBEAFE"


class FaceAttendanceApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AttendAI • Student Attendance")
        self.root.geometry("1320x780")
        self.root.minsize(1050, 650)
        self.root.configure(bg=BG)

        self.current_face_encoding = None
        self.nav_buttons = {}
        self.page_title = None
        self.page_subtitle = None
        self.content = None
        self.clock_label = None

        self.setup_style()
        self.create_shell()
        self.show_dashboard()
        self.update_clock()

    # ---------------------------
    # Theme / shell
    # ---------------------------
    def setup_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Modern.Treeview",
            background=SURFACE,
            fieldbackground=SURFACE,
            foreground=TEXT,
            rowheight=42,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Modern.Treeview.Heading",
            background="#F8FAFC",
            foreground=MUTED,
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padding=(10, 10),
        )
        style.map(
            "Modern.Treeview",
            background=[("selected", "#DBEAFE")],
            foreground=[("selected", TEXT)],
        )

    def create_shell(self):
        self.sidebar = tk.Frame(self.root, bg=SIDEBAR, width=245)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Brand
        brand = tk.Frame(self.sidebar, bg=SIDEBAR)
        brand.pack(fill="x", padx=22, pady=(24, 28))

        logo = tk.Label(
            brand, text="A", bg=PRIMARY, fg="white",
            font=("Segoe UI", 18, "bold"), width=2, height=1
        )
        logo.pack(side="left", padx=(0, 10))

        brand_text = tk.Frame(brand, bg=SIDEBAR)
        brand_text.pack(side="left")
        tk.Label(
            brand_text, text="AttendAI", bg=SIDEBAR, fg="white",
            font=("Segoe UI", 16, "bold")
        ).pack(anchor="w")
        tk.Label(
            brand_text, text="SMART ATTENDANCE", bg=SIDEBAR, fg="#9CA3AF",
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w", pady=(2, 0))

        tk.Label(
            self.sidebar, text="WORKSPACE", bg=SIDEBAR, fg="#6B7280",
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w", padx=25, pady=(0, 8))

        self.add_nav("Dashboard", "⌂", self.show_dashboard)
        self.add_nav("Register Student", "+", self.show_register)
        self.add_nav("Students", "S", self.show_students)
        self.add_nav("Attendance", "✓", self.show_attendance)
        self.add_nav("Take Attendance", "◉", self.show_take_attendance)

        spacer = tk.Frame(self.sidebar, bg=SIDEBAR)
        spacer.pack(fill="both", expand=True)

        # Camera status
        status = tk.Frame(self.sidebar, bg="#172033", highlightthickness=1, highlightbackground="#25324A")
        status.pack(fill="x", padx=18, pady=(10, 18))
        tk.Label(status, text="SYSTEM STATUS", bg="#172033", fg="#9CA3AF",
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=14, pady=(12, 5))
        row = tk.Frame(status, bg="#172033")
        row.pack(fill="x", padx=14, pady=(0, 12))
        tk.Label(row, text="●", bg="#172033", fg="#22C55E", font=("Segoe UI", 10)).pack(side="left")
        tk.Label(row, text="Ready", bg="#172033", fg="white", font=("Segoe UI", 9, "bold")).pack(side="left", padx=6)

        self.main = tk.Frame(self.root, bg=BG)
        self.main.pack(side="left", fill="both", expand=True)

    def add_nav(self, text, icon, command):
        button = tk.Button(
            self.sidebar, text=f"  {icon}    {text}", command=command,
            bg=SIDEBAR, fg="#D1D5DB", activebackground=SIDEBAR_HOVER,
            activeforeground="white", relief="flat", borderwidth=0,
            anchor="w", padx=18, pady=12, font=("Segoe UI", 10, "bold"), cursor="hand2"
        )
        button.pack(fill="x", padx=12, pady=2)
        self.nav_buttons[text] = button

    def set_active(self, name):
        for label, button in self.nav_buttons.items():
            if label == name:
                button.configure(bg=SIDEBAR_ACTIVE, fg="white")
            else:
                button.configure(bg=SIDEBAR, fg="#D1D5DB")

    def clear_main(self):
        for widget in self.main.winfo_children():
            widget.destroy()

    def create_header(self, title, subtitle, active=None, action_text=None, action_command=None):
        header = tk.Frame(self.main, bg=SURFACE, height=92, highlightthickness=1, highlightbackground=BORDER)
        header.pack(fill="x")
        header.pack_propagate(False)

        left = tk.Frame(header, bg=SURFACE)
        left.pack(side="left", fill="y", padx=30)
        self.page_title = tk.Label(left, text=title, bg=SURFACE, fg=TEXT,
                                   font=("Segoe UI", 21, "bold"))
        self.page_title.pack(anchor="w", pady=(18, 0))
        self.page_subtitle = tk.Label(left, text=subtitle, bg=SURFACE, fg=MUTED,
                                      font=("Segoe UI", 9))
        self.page_subtitle.pack(anchor="w", pady=(2, 0))

        right = tk.Frame(header, bg=SURFACE)
        right.pack(side="right", fill="y", padx=28)
        if action_text:
            self.primary_button(right, action_text, action_command).pack(side="right", pady=25)
        self.clock_label = tk.Label(right, text="", bg=SURFACE, fg=MUTED, font=("Segoe UI", 9))
        self.clock_label.pack(side="right", padx=(0, 18))
        if active:
            self.set_active(active)

    def update_clock(self):
        if self.clock_label and self.clock_label.winfo_exists():
            self.clock_label.configure(text=datetime.now().strftime("%d %b %Y  •  %I:%M %p"))
        self.root.after(1000, self.update_clock)

    # ---------------------------
    # Reusable UI
    # ---------------------------
    def primary_button(self, parent, text, command):
        return tk.Button(parent, text=text, command=command, bg=PRIMARY, fg="white",
                         activebackground=PRIMARY_HOVER, activeforeground="white",
                         relief="flat", bd=0, padx=17, pady=9,
                         font=("Segoe UI", 9, "bold"), cursor="hand2")

    def secondary_button(self, parent, text, command):
        return tk.Button(parent, text=text, command=command, bg=SURFACE, fg=TEXT,
                         activebackground="#F3F4F6", activeforeground=TEXT,
                         relief="solid", bd=1, highlightthickness=0, padx=15, pady=8,
                         font=("Segoe UI", 9, "bold"), cursor="hand2")

    def card(self, parent):
        return tk.Frame(parent, bg=SURFACE, highlightthickness=1, highlightbackground=BORDER)

    def stat_card(self, parent, title, value, note, accent):
        card = self.card(parent)
        card.pack(side="left", fill="both", expand=True, padx=(0, 14))
        stripe = tk.Frame(card, bg=accent, width=4)
        stripe.pack(side="left", fill="y")
        body = tk.Frame(card, bg=SURFACE)
        body.pack(fill="both", expand=True, padx=18, pady=16)
        tk.Label(body, text=title.upper(), bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(body, text=value, bg=SURFACE, fg=TEXT,
                 font=("Segoe UI", 22, "bold")).pack(anchor="w", pady=(6, 1))
        tk.Label(body, text=note, bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 8)).pack(anchor="w")
        return card

    def section_title(self, parent, title, subtitle=""):
        wrap = tk.Frame(parent, bg=BG)
        wrap.pack(fill="x", pady=(0, 12))
        tk.Label(wrap, text=title, bg=BG, fg=TEXT,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w")
        if subtitle:
            tk.Label(wrap, text=subtitle, bg=BG, fg=MUTED,
                     font=("Segoe UI", 9)).pack(anchor="w", pady=(2, 0))

    def make_entry(self, parent, label, width=None):
        frame = tk.Frame(parent, bg=SURFACE)
        frame.pack(fill="x", pady=7)
        tk.Label(frame, text=label, bg=SURFACE, fg="#374151",
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0, 5))
        entry = tk.Entry(frame, bg="#F9FAFB", fg=TEXT, insertbackground=TEXT,
                         relief="solid", bd=1, highlightthickness=0,
                         font=("Segoe UI", 10))
        if width:
            entry.configure(width=width)
        entry.pack(fill="x", ipady=8)
        return entry

    def style_tree(self, tree, columns):
        tree.configure(style="Modern.Treeview", show="headings")
        for col, width in columns:
            tree.heading(col, text=col)
            tree.column(col, width=width, anchor="w", stretch=True)

    # ---------------------------
    # Dashboard
    # ---------------------------
    def show_dashboard(self):
        self.clear_main()
        self.create_header("Dashboard", "A clean overview of your student attendance", "Dashboard")

        body = tk.Frame(self.main, bg=BG)
        body.pack(fill="both", expand=True, padx=30, pady=26)

        today = datetime.now().strftime("%Y-%m-%d")
        total_students = get_student_count()
        present_today = get_today_attendance_count(today)
        attendance_records = get_attendance()
        attendance_rate = f"{(present_today / total_students * 100):.0f}%" if total_students else "0%"

        stats = tk.Frame(body, bg=BG)
        stats.pack(fill="x", pady=(0, 26))
        self.stat_card(stats, "Total Students", str(total_students), "Registered in system", PRIMARY)
        self.stat_card(stats, "Present Today", str(present_today), "Marked present", SUCCESS)
        self.stat_card(stats, "Attendance Rate", attendance_rate, "Of registered students", "#7C3AED")
        self.stat_card(stats, "Today", datetime.now().strftime("%d %b"), datetime.now().strftime("%A"), "#F59E0B")

        lower = tk.Frame(body, bg=BG)
        lower.pack(fill="both", expand=True)

        recent_card = self.card(lower)
        recent_card.pack(side="left", fill="both", expand=True, padx=(0, 12))
        tk.Label(recent_card, text="Recent Attendance", bg=SURFACE, fg=TEXT,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=20, pady=(18, 2))
        tk.Label(recent_card, text="Latest attendance activity", bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 8)).pack(anchor="w", padx=20, pady=(0, 12))

        tree_wrap = tk.Frame(recent_card, bg=SURFACE)
        tree_wrap.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        tree = ttk.Treeview(tree_wrap, columns=("Student", "Date", "Time", "Status"), style="Modern.Treeview")
        self.style_tree(tree, [("Student", 180), ("Date", 100), ("Time", 100), ("Status", 100)])
        for record in attendance_records[:8]:
            tree.insert("", "end", values=(record[1], record[3], record[4], record[5]))
        tree.pack(fill="both", expand=True)

        quick = self.card(lower)
        quick.configure(width=290)
        quick.pack(side="right", fill="y")
        tk.Label(quick, text="Quick Actions", bg=SURFACE, fg=TEXT,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=20, pady=(18, 5))
        tk.Label(quick, text="Common tasks", bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 8)).pack(anchor="w", padx=20, pady=(0, 18))
        self.primary_button(quick, "+  Register Student", self.show_register).pack(fill="x", padx=20, pady=5)
        self.secondary_button(quick, "◉  Take Attendance", self.show_take_attendance).pack(fill="x", padx=20, pady=5)
        self.secondary_button(quick, "✓  View Attendance", self.show_attendance).pack(fill="x", padx=20, pady=5)

        note = tk.Frame(quick, bg=INFO_BG)
        note.pack(fill="x", padx=20, pady=(25, 20))
        tk.Label(note, text="TIP", bg=INFO_BG, fg=PRIMARY,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=12, pady=(10, 3))
        tk.Label(note, text="Use Take Attendance to identify a registered student using the webcam.",
                 bg=INFO_BG, fg="#1E3A8A", wraplength=230, justify="left",
                 font=("Segoe UI", 8)).pack(anchor="w", padx=12, pady=(0, 10))

    # ---------------------------
    # Register
    # ---------------------------
    def show_register(self):
        self.clear_main()
        self.create_header("Register Student", "Create a student profile and capture a face", "Register Student")
        self.current_face_encoding = None

        body = tk.Frame(self.main, bg=BG)
        body.pack(fill="both", expand=True, padx=30, pady=26)

        form_card = self.card(body)
        form_card.pack(side="left", fill="both", expand=True, padx=(0, 12))
        tk.Label(form_card, text="Student Information", bg=SURFACE, fg=TEXT,
                 font=("Segoe UI", 13, "bold")).pack(anchor="w", padx=24, pady=(22, 4))
        tk.Label(form_card, text="Enter the student's academic details.", bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", padx=24, pady=(0, 15))

        grid = tk.Frame(form_card, bg=SURFACE)
        grid.pack(fill="x", padx=24)
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)

        def field(col, label):
            f = tk.Frame(grid, bg=SURFACE)
            f.grid(row=0, column=col, sticky="ew", padx=(0 if col == 0 else 10, 10 if col == 0 else 0))
            tk.Label(f, text=label, bg=SURFACE, fg="#374151", font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0, 5))
            e = tk.Entry(f, bg="#F9FAFB", fg=TEXT, insertbackground=TEXT, relief="solid", bd=1,
                         font=("Segoe UI", 10))
            e.pack(fill="x", ipady=8)
            return e

        self.name_entry = field(0, "Student Name")
        self.enrollment_entry = field(1, "Enrollment Number")
        self.course_entry = field(0, "Course")
        self.course_entry.master.grid(row=1, column=0, sticky="ew", pady=(15, 0), padx=(0, 10))
        self.semester_entry = field(1, "Semester")
        self.semester_entry.master.grid(row=1, column=1, sticky="ew", pady=(15, 0), padx=(10, 0))

        actions = tk.Frame(form_card, bg=SURFACE)
        actions.pack(fill="x", padx=24, pady=(28, 20))
        self.primary_button(actions, "Capture Face", self.capture_face).pack(side="left")
        self.secondary_button(actions, "Register Student", self.register_student).pack(side="left", padx=10)

        self.face_status = tk.Label(form_card, text="●  Face not captured", bg=SURFACE, fg=DANGER,
                                    font=("Segoe UI", 9, "bold"))
        self.face_status.pack(anchor="w", padx=24, pady=(0, 22))

        guide = self.card(body)
        guide.configure(width=300)
        guide.pack(side="right", fill="y")
        tk.Label(guide, text="Face Capture", bg=SURFACE, fg=TEXT,
                 font=("Segoe UI", 13, "bold")).pack(anchor="w", padx=20, pady=(22, 5))
        tk.Label(guide, text="For accurate recognition", bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", padx=20)
        steps = ["Use good lighting", "Look directly at the camera", "Keep only one face visible", "Press ENTER to capture"]
        for i, step in enumerate(steps, 1):
            row = tk.Frame(guide, bg=SURFACE)
            row.pack(fill="x", padx=20, pady=9)
            tk.Label(row, text=str(i), bg=INFO_BG, fg=PRIMARY, width=3,
                     font=("Segoe UI", 8, "bold")).pack(side="left")
            tk.Label(row, text=step, bg=SURFACE, fg="#374151",
                     font=("Segoe UI", 9)).pack(side="left", padx=10)

    def capture_face(self):
        encoding, message = capture_face_encoding()
        if encoding is not None:
            self.current_face_encoding = encoding_to_bytes(encoding)
            self.face_status.config(text="●  Face captured successfully", fg=SUCCESS)
        else:
            self.current_face_encoding = None
            self.face_status.config(text=f"●  {message}", fg=DANGER)

    def register_student(self):
        name = self.name_entry.get().strip()
        enrollment = self.enrollment_entry.get().strip()
        course = self.course_entry.get().strip()
        semester = self.semester_entry.get().strip()

        if not all((name, enrollment, course, semester)):
            messagebox.showwarning("Missing Information", "Please fill all student fields.")
            return
        if self.current_face_encoding is None:
            messagebox.showwarning("Face Required", "Capture the student's face before registering.")
            return

        success, message = add_student(name, enrollment, course, semester, self.current_face_encoding)
        if success:
            messagebox.showinfo("Registration Successful", message)
            self.show_students()
        else:
            messagebox.showerror("Registration Error", message)

    # ---------------------------
    # Students
    # ---------------------------
    def show_students(self):
        self.clear_main()
        self.create_header("Students", "Browse all registered students", "Students", "+  Add Student", self.show_register)

        body = tk.Frame(self.main, bg=BG)
        body.pack(fill="both", expand=True, padx=30, pady=26)
        card = self.card(body)
        card.pack(fill="both", expand=True)

        toolbar = tk.Frame(card, bg=SURFACE)
        toolbar.pack(fill="x", padx=18, pady=16)
        tk.Label(toolbar, text="Student Directory", bg=SURFACE, fg=TEXT,
                 font=("Segoe UI", 12, "bold")).pack(side="left")
        count = get_student_count()
        tk.Label(toolbar, text=f"  {count} registered", bg=INFO_BG, fg=PRIMARY,
                 font=("Segoe UI", 8, "bold"), padx=8, pady=4).pack(side="left", padx=10)
        search = tk.Entry(toolbar, bg="#F9FAFB", fg=TEXT, relief="solid", bd=1,
                          font=("Segoe UI", 9), width=28)
        search.pack(side="right", ipady=6)
        tk.Label(toolbar, text="Search", bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 9)).pack(side="right", padx=8)

        tree_frame = tk.Frame(card, bg=SURFACE)
        tree_frame.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        tree = ttk.Treeview(tree_frame, columns=("ID", "Name", "Enrollment", "Course", "Semester"), style="Modern.Treeview")
        self.style_tree(tree, [("ID", 70), ("Name", 220), ("Enrollment", 180), ("Course", 170), ("Semester", 120)])
        tree.pack(fill="both", expand=True)

        students = get_students()
        for student in students:
            tree.insert("", "end", values=student)

        def filter_students(*_):
            query = search.get().strip().lower()
            for item in tree.get_children():
                tree.delete(item)
            for student in students:
                text = " ".join(str(x) for x in student).lower()
                if query in text:
                    tree.insert("", "end", values=student)

        search.bind("<KeyRelease>", filter_students)

    # ---------------------------
    # Attendance
    # ---------------------------
    def show_attendance(self):
        self.clear_main()
        self.create_header("Attendance", "Review, search and export attendance records", "Attendance")

        body = tk.Frame(self.main, bg=BG)
        body.pack(fill="both", expand=True, padx=30, pady=26)
        card = self.card(body)
        card.pack(fill="both", expand=True)

        toolbar = tk.Frame(card, bg=SURFACE)
        toolbar.pack(fill="x", padx=18, pady=16)
        tk.Label(toolbar, text="Attendance Records", bg=SURFACE, fg=TEXT,
                 font=("Segoe UI", 12, "bold")).pack(side="left")
        self.secondary_button(toolbar, "Export CSV", self.export_csv_file).pack(side="right")
        self.primary_button(toolbar, "Export Excel", self.export_excel_file).pack(side="right", padx=8)

        search = tk.Entry(toolbar, bg="#F9FAFB", fg=TEXT, relief="solid", bd=1,
                          font=("Segoe UI", 9), width=25)
        search.pack(side="right", padx=(0, 12), ipady=6)
        tk.Label(toolbar, text="Search", bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 9)).pack(side="right", padx=8)

        records = get_attendance()
        tree_frame = tk.Frame(card, bg=SURFACE)
        tree_frame.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        tree = ttk.Treeview(tree_frame, columns=("ID", "Student", "Enrollment", "Date", "Time", "Status"), style="Modern.Treeview")
        self.style_tree(tree, [("ID", 70), ("Student", 190), ("Enrollment", 170), ("Date", 110), ("Time", 110), ("Status", 100)])
        tree.pack(fill="both", expand=True)

        for record in records:
            tree.insert("", "end", values=record)

        def filter_records(*_):
            query = search.get().strip().lower()
            for item in tree.get_children():
                tree.delete(item)
            for record in records:
                if query in " ".join(str(x) for x in record).lower():
                    tree.insert("", "end", values=record)

        search.bind("<KeyRelease>", filter_records)

    def export_csv_file(self):
        records = get_attendance()
        if not records:
            messagebox.showwarning("No Data", "There are no attendance records to export.")
            return
        file_path = export_csv(records)
        messagebox.showinfo("Export Complete", f"CSV saved successfully:\n\n{file_path}")

    def export_excel_file(self):
        records = get_attendance()
        if not records:
            messagebox.showwarning("No Data", "There are no attendance records to export.")
            return
        file_path = export_excel(records)
        messagebox.showinfo("Export Complete", f"Excel saved successfully:\n\n{file_path}")

    # ---------------------------
    # Take attendance
    # ---------------------------
    def show_take_attendance(self):
        self.clear_main()
        self.create_header("Take Attendance", "Use face recognition to mark today's attendance", "Take Attendance")

        body = tk.Frame(self.main, bg=BG)
        body.pack(fill="both", expand=True, padx=30, pady=26)

        hero = self.card(body)
        hero.pack(fill="both", expand=True)

        icon = tk.Label(hero, text="◉", bg=INFO_BG, fg=PRIMARY,
                        font=("Segoe UI", 38, "bold"), width=4, height=2)
        icon.pack(pady=(65, 15))
        tk.Label(hero, text="Ready for face recognition", bg=SURFACE, fg=TEXT,
                 font=("Segoe UI", 20, "bold")).pack()
        tk.Label(hero, text="The webcam will open and compare the detected face with registered students.",
                 bg=SURFACE, fg=MUTED, font=("Segoe UI", 10)).pack(pady=(7, 22))
        self.primary_button(hero, "◉  Start Camera", self.start_camera).pack()

        info = tk.Frame(hero, bg="#F8FAFC", highlightthickness=1, highlightbackground=BORDER)
        info.pack(fill="x", padx=120, pady=35)
        for title, text in [
            ("1", "Look at the camera"),
            ("2", "Wait for recognition"),
            ("3", "Press ENTER to confirm"),
        ]:
            block = tk.Frame(info, bg="#F8FAFC")
            block.pack(side="left", expand=True, fill="x", pady=14)
            tk.Label(block, text=title, bg=INFO_BG, fg=PRIMARY, width=3,
                     font=("Segoe UI", 9, "bold")).pack()
            tk.Label(block, text=text, bg="#F8FAFC", fg="#374151",
                     font=("Segoe UI", 9)).pack(pady=(7, 0))

    def start_camera(self):
        students = get_students_with_faces()
        if not students:
            messagebox.showwarning("No Students", "No students with registered faces were found.")
            return

        student, message = recognize_face(students)
        if student is None:
            messagebox.showwarning("Recognition Failed", message)
            return

        now = datetime.now()
        date = now.strftime("%Y-%m-%d")
        time = now.strftime("%H:%M:%S")
        success, attendance_message = mark_attendance(student["student_id"], date, time)

        if success:
            messagebox.showinfo(
                "Attendance Marked",
                f"Student: {student['name']}\nEnrollment: {student['enrollment_no']}\n\n"
                f"Date: {date}\nTime: {time}\nStatus: PRESENT",
            )
            self.show_dashboard()
        else:
            messagebox.showwarning("Attendance", f"{student['name']}\n\n{attendance_message}")


if __name__ == "__main__":
    initialize_database()
    root = tk.Tk()
    app = FaceAttendanceApp(root)
    root.mainloop()
