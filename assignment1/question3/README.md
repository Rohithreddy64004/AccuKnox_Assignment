# Assignment 1 – Question 3: Import CSV Data into SQLite

This program reads student names and email addresses from a CSV file and saves them in a SQLite database.

## What the program does

- Reads student details from `sample_students.csv`.
- Checks whether the required name and email fields are present.
- Validates email addresses.
- Removes extra spaces and converts email addresses to lowercase.
- Skips records with missing or invalid details.
- Prevents duplicate email addresses.
- Saves valid records in the SQLite database.
- Displays the number of inserted and skipped records.

## CSV File Format

The CSV file must contain `name` and `email` columns.

Example:

```csv
name,email
Rohith,rohith@example.com
Varun,varun@example.com
Uday,uday@example.com
Shakar,shakar@example.com
```

The program also supports additional columns, but duplicate column headers are not accepted.

## Database

The program creates a SQLite database named `students.db` inside the Question 3 folder.

The `students` table contains:

- `id` – unique ID for each student
- `name` – student's name
- `email` – student's email address (must be unique)

Parameterized SQL queries are used when inserting records.

## How to Run

Open the terminal from the project root and run:

```powershell
python .\assignment1\question3\csv_import.py
```

The program automatically reads `sample_students.csv` from the same folder as the Python script.

## Verification

The program was run successfully with the updated sample CSV data.

The latest run reported:

- Successfully inserted: 4
- Skipped: 0
- Total saved students: 4

The database was also updated to remove the four earlier sample student records.

## Tests

The separate test file was removed during project cleanup. The program was verified by running it and checking the saved records in SQLite.