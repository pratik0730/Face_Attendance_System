import csv
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment


BASE_DIR = Path(__file__).resolve().parent

EXPORT_DIR = BASE_DIR / "exports"

EXPORT_DIR.mkdir(
    exist_ok=True
)


# ==========================================
# EXPORT CSV
# ==========================================

def export_csv(records):

    file_path = EXPORT_DIR / "attendance_report.csv"

    headers = [
        "Attendance ID",
        "Student Name",
        "Enrollment No",
        "Date",
        "Time",
        "Status"
    ]

    with open(
        file_path,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow(headers)

        writer.writerows(records)

    return file_path


# ==========================================
# EXPORT EXCEL
# ==========================================

def export_excel(records):

    file_path = EXPORT_DIR / "attendance_report.xlsx"

    workbook = Workbook()

    worksheet = workbook.active

    worksheet.title = "Attendance"

    headers = [
        "Attendance ID",
        "Student Name",
        "Enrollment No",
        "Date",
        "Time",
        "Status"
    ]

    worksheet.append(headers)

    # Header formatting
    for cell in worksheet[1]:

        cell.font = Font(
            bold=True
        )

        cell.alignment = Alignment(
            horizontal="center"
        )

    # Add records
    for record in records:

        worksheet.append(
            list(record)
        )

    # Column widths
    widths = {
        "A": 18,
        "B": 25,
        "C": 20,
        "D": 15,
        "E": 15,
        "F": 15
    }

    for column, width in widths.items():

        worksheet.column_dimensions[
            column
        ].width = width

    workbook.save(
        file_path
    )

    return file_path