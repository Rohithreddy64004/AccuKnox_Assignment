# Assignment 1 – Question 2: Student Scores and Average Chart

This program gets student test scores from a public API, calculates their average scores and creates a bar chart using Matplotlib.

## What the program does

- Fetches student details and test scores from the API.
- Reads each student's first name, last name and grades.
- Calculates the average score for each student.
- Calculates the overall average using all valid grades.
- Ignores invalid scores outside the range of 0 to 100.
- Creates a bar chart showing each student's average score.
- Saves the chart as a PNG image.

## API Details

**API endpoint:**  
https://api.hatchways.io/assessment/students

The API returns student information in a `students` array. Each student record contains:

- `firstName` – student's first name
- `lastName` – student's last name
- `grades` – list of test scores

## Setup

Open the terminal from the project root and install the required package:

```powershell
python -m pip install -r requirements.txt
```

Matplotlib is the only external Python package needed for this question. The remaining functionality uses Python's built-in modules.

## How to Run

Run the following command from the project root:

```powershell
python .\assignment1\question2\student_scores.py
```

## Output

The program generates a bar chart named `student_scores.png` in the Question 2 folder.

## Verification

The program was run successfully and returned the following results:

- Valid students processed: 25
- Overall average test score: 86.17
- Chart generated successfully as `student_scores.png`

The chart can be opened to view the average score of each student.

## Tests

The separate test file was removed during project cleanup. The program was verified by running it and checking the calculated average and generated chart.