import csv
import re
import sqlite3
from pathlib import Path
from typing import Dict, Iterable, Tuple


REQUIRED_HEADERS = ("name", "email")
EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+$")
DATABASE_PATH = Path(__file__).with_name("students.db")


def validate_headers(fieldnames) -> Tuple[bool, str]:
    if fieldnames is None:
        return False, "CSV file has no header row"

    normalized = [
        field.strip().lower()
        for field in fieldnames
        if isinstance(field, str)
    ]
    if len(normalized) != len(fieldnames):
        return False, "CSV contains an invalid header"
    if len(normalized) != len(set(normalized)):
        return False, "CSV contains duplicate headers"

    missing = [header for header in REQUIRED_HEADERS if header not in normalized]
    if missing:
        return False, f"Missing required header(s): {', '.join(missing)}"
    return True, ""


def validate_name(name) -> bool:
    return isinstance(name, str) and bool(name.strip())


def validate_email(email) -> bool:
    return isinstance(email, str) and bool(EMAIL_PATTERN.fullmatch(email.strip()))


def create_database(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE
        )
        """
    )
    connection.commit()


def normalized_row_value(row: Dict, header: str):
    for field, value in row.items():
        if isinstance(field, str) and field.strip().lower() == header:
            return value
    return None


def import_csv(
    csv_path: Path,
    connection: sqlite3.Connection,
) -> Tuple[int, int]:
    csv_path = Path(csv_path)
    if not csv_path.is_file():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    inserted = 0
    skipped = 0

    try:
        with csv_path.open("r", encoding="utf-8-sig", newline="", errors="strict") as csv_file:
            reader = csv.DictReader(csv_file, strict=True)
            valid_headers, header_error = validate_headers(reader.fieldnames)
            if not valid_headers:
                raise ValueError(header_error)

            create_database(connection)

            for row in reader:
                if not isinstance(row, dict):
                    skipped += 1
                    continue
                if not any(
                    isinstance(value, str) and value.strip()
                    for value in row.values()
                ):
                    skipped += 1
                    continue
                if None in row:
                    skipped += 1
                    continue

                name = normalized_row_value(row, "name")
                email = normalized_row_value(row, "email")
                if not validate_name(name) or not validate_email(email):
                    skipped += 1
                    continue

                cursor = connection.execute(
                    "INSERT OR IGNORE INTO students (name, email) VALUES (?, ?)",
                    (name.strip(), email.strip().lower()),
                )
                if cursor.rowcount == 1:
                    inserted += 1
                else:
                    skipped += 1

            connection.commit()
    except (csv.Error, UnicodeDecodeError) as exc:
        connection.rollback()
        raise ValueError(f"Malformed CSV file: {exc}") from exc
    except sqlite3.Error as exc:
        connection.rollback()
        raise RuntimeError(f"Database error: {exc}") from exc

    return inserted, skipped


def retrieve_students(connection: sqlite3.Connection) -> Iterable[sqlite3.Row]:
    connection.row_factory = sqlite3.Row
    cursor = connection.execute(
        """
        SELECT name, email
        FROM students
        ORDER BY name COLLATE NOCASE, email COLLATE NOCASE
        """
    )
    return cursor.fetchall()


def display_results(inserted: int, skipped: int, students: Iterable[sqlite3.Row]) -> None:
    print(f"Successfully inserted: {inserted}")
    print(f"Skipped: {skipped}")
    print("\nSaved students:")
    found = False
    for student in students:
        found = True
        print(f"- {student['name']} <{student['email']}>")
    if not found:
        print("(No records)")


def main() -> None:
    csv_path = Path(__file__).with_name("sample_students.csv")

    try:
        with sqlite3.connect(DATABASE_PATH) as connection:
            inserted, skipped = import_csv(csv_path, connection)
            students = retrieve_students(connection)
        display_results(inserted, skipped, students)
    except (FileNotFoundError, ValueError, RuntimeError, sqlite3.Error) as exc:
        print(f"Error: {exc}")


if __name__ == "__main__":
    main()
