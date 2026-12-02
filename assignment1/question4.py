import json
import socket
import urllib.error
import urllib.request
from pathlib import Path
from typing import Dict, List, Optional

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


API_URL = "https://api.hatchways.io/assessment/students"
CHART_PATH = Path(__file__).with_name("student_scores.png")


def fetch_students(timeout: int = 20) -> List[Dict]:
    request = urllib.request.Request(
        API_URL,
        headers={"User-Agent": "AccuKnox-Assignment-1-Question-2/1.0"},
    )

    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (socket.timeout, TimeoutError):
        raise RuntimeError("API request timed out")
    except urllib.error.HTTPError as exc:
        if exc.code == 429:
            raise RuntimeError("API rate limit exceeded (HTTP 429). No retry was attempted.") from exc
        raise RuntimeError(f"API returned HTTP {exc.code}: {exc.reason}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Could not reach the API: {exc.reason}") from exc
    except UnicodeDecodeError as exc:
        raise RuntimeError("API returned text that could not be decoded") from exc
    except json.JSONDecodeError as exc:
        raise RuntimeError("API returned invalid JSON") from exc

    if not isinstance(payload, dict):
        raise RuntimeError("API response was not a JSON object")

    students = payload.get("students")
    if not isinstance(students, list):
        raise RuntimeError("API response did not contain a valid 'students' list")
    return students


def parse_grade(value) -> Optional[float]:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        grade = float(value)
    elif isinstance(value, str):
        try:
            grade = float(value.strip())
        except ValueError:
            return None
    else:
        return None

    if 0 <= grade <= 100:
        return grade
    return None


def parse_students(students: List[Dict]) -> List[Dict]:
    records = []
    for student in students:
        if not isinstance(student, dict):
            continue

        first_name = student.get("firstName")
        last_name = student.get("lastName")
        first_name = first_name.strip() if isinstance(first_name, str) else ""
        last_name = last_name.strip() if isinstance(last_name, str) else ""
        name = " ".join(part for part in (first_name, last_name) if part)
        if not name:
            name = "Unknown student"

        grades_value = student.get("grades")
        if not isinstance(grades_value, list):
            continue

        grades = []
        for grade_value in grades_value:
            grade = parse_grade(grade_value)
            if grade is not None:
                grades.append(grade)

        if grades:
            records.append(
                {
                    "name": name,
                    "average": sum(grades) / len(grades),
                    "grades": grades,
                }
            )

    return records


def calculate_average_score(grades: List) -> Optional[float]:
    valid_grades = [
        grade
        for grade in (parse_grade(value) for value in grades)
        if grade is not None
    ]
    if not valid_grades:
        return None
    return sum(valid_grades) / len(valid_grades)


def calculate_overall_average(records: List[Dict]) -> Optional[float]:
    all_grades = []
    for record in records:
        all_grades.extend(record["grades"])
    return calculate_average_score(all_grades)


def create_bar_chart(records: List[Dict], output_path: Path = CHART_PATH) -> Path:
    if not records:
        raise ValueError("No valid student records to chart")

    names = [record["name"] for record in records]
    averages = [record["average"] for record in records]

    figure_width = max(12, len(records) * 0.55)
    figure, axis = plt.subplots(figsize=(figure_width, 7))
    bars = axis.bar(names, averages, color="#4C78A8")
    axis.set_xlabel("Student")
    axis.set_ylabel("Average test score")
    axis.set_title("Student Test Score Averages")
    axis.set_ylim(0, 100)
    axis.tick_params(axis="x", labelrotation=70)
    axis.grid(axis="y", linestyle="--", alpha=0.35)

    for bar, average in zip(bars, averages):
        axis.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 1,
            f"{average:.1f}",
            ha="center",
            va="bottom",
            fontsize=8,
        )

    figure.tight_layout()
    figure.savefig(output_path, dpi=150)
    plt.close(figure)
    return output_path


def main() -> None:
    try:
        students = fetch_students()
        records = parse_students(students)
        if not records:
            print("No valid student scores were returned.")
            return

        overall_average = calculate_overall_average(records)
        print(f"Valid students: {len(records)}")
        print(f"Overall average test score: {overall_average:.2f}")

        chart_path = create_bar_chart(records)
        print(f"Chart saved to: {chart_path}")
    except (RuntimeError, ValueError, OSError) as exc:
        print(f"Error: {exc}")


if __name__ == "__main__":
    main()
