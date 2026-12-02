
import json
import re
import socket
import sqlite3
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Dict, List, Optional


API_URL = "https://openlibrary.org/search.json"
DATABASE_PATH = Path(__file__).with_name("books.db")
DEFAULT_QUERY = "python"
DEFAULT_LIMIT = 10


def fetch_books(query: str = DEFAULT_QUERY, limit: int = DEFAULT_LIMIT) -> List[Dict]:
    """Fetch books from the Open Library API."""
    if not isinstance(query, str):
        raise ValueError("Search query must be text")

    query = query.strip() or DEFAULT_QUERY

    if isinstance(limit, bool) or not isinstance(limit, int):
        raise ValueError("API limit must be an integer")

    if not 1 <= limit <= 100:
        raise ValueError("API limit must be between 1 and 100")

    params = urllib.parse.urlencode({
        "q": query,
        "limit": limit
    })

    url = f"{API_URL}?{params}"

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "AccuKnox-Assignment-1/1.0"}
    )

    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            payload = json.loads(response.read().decode("utf-8"))

    except (socket.timeout, TimeoutError):
        raise RuntimeError("API request timed out")

    except urllib.error.HTTPError as exc:
        if exc.code == 429:
            raise RuntimeError("API rate limit exceeded. Please try again later.")
        raise RuntimeError(f"API error: HTTP {exc.code}")

    except urllib.error.URLError as exc:
        raise RuntimeError(f"Could not connect to API: {exc.reason}")

    except UnicodeDecodeError:
        raise RuntimeError("API response could not be decoded")

    except json.JSONDecodeError:
        raise RuntimeError("API returned invalid JSON")

    if not isinstance(payload, dict):
        raise RuntimeError("Invalid API response")

    docs = payload.get("docs")

    if not isinstance(docs, list):
        raise RuntimeError("API response does not contain a valid docs list")

    return docs


def extract_book_records(docs: List[Dict]) -> List[Dict]:
    """Extract title, author and publication year from API results."""
    records = []

    for doc in docs:
        if not isinstance(doc, dict):
            continue

        title = doc.get("title")
        if not isinstance(title, str) or not title.strip():
            title = "Unknown title"

        author_names = doc.get("author_name", [])

        if isinstance(author_names, list):
            authors = list(dict.fromkeys(
                name.strip()
                for name in author_names
                if isinstance(name, str) and name.strip()
            ))
            author = ", ".join(authors) if authors else "Unknown author"
        else:
            author = "Unknown author"

        raw_year = doc.get("first_publish_year")
        publication_year: Optional[int] = None

        if isinstance(raw_year, int) and not isinstance(raw_year, bool):
            publication_year = raw_year
        elif isinstance(raw_year, str):
            match = re.match(r"^(\d{4})(?:-\d{2}(?:-\d{2})?)?$", raw_year.strip())
            if match:
                publication_year = int(match.group(1))

        if publication_year is not None and publication_year < 1:
            publication_year = None

        records.append({
            "title": title.strip(),
            "author": author,
            "publication_year": publication_year
        })

    return records


def create_database(connection: sqlite3.Connection) -> None:
    """Create the books table if it does not exist."""
    connection.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            publication_year INTEGER,
            UNIQUE (title, author, publication_year)
        )
    """)

    # Treat NULL publication years as duplicates too.
    connection.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS books_unique_record
        ON books (title, author, COALESCE(publication_year, -1))
    """)

    connection.commit()


def store_books(connection: sqlite3.Connection, records: List[Dict]) -> int:
    """Insert new records and ignore duplicates."""
    cursor = connection.executemany("""
        INSERT OR IGNORE INTO books
        (title, author, publication_year)
        VALUES (?, ?, ?)
    """, [
        (record["title"], record["author"], record["publication_year"])
        for record in records
    ])

    connection.commit()
    return cursor.rowcount


def retrieve_books(connection: sqlite3.Connection) -> List[sqlite3.Row]:
    """Retrieve saved books from SQLite."""
    connection.row_factory = sqlite3.Row

    cursor = connection.execute("""
        SELECT title, author, publication_year
        FROM books
        ORDER BY title COLLATE NOCASE, author COLLATE NOCASE
    """)

    return cursor.fetchall()


def display_books(records: List[sqlite3.Row]) -> None:
    """Display the saved book records."""
    if not records:
        print("No saved records found.")
        return

    print("\nSaved books:")
    print("-" * 80)
    print(f"{'Title':<45} {'Author':<25} {'Year':<6}")
    print("-" * 80)

    for record in records:
        year = record["publication_year"]
        year_text = str(year) if year is not None else "Unknown"

        print(
            f"{record['title'][:44]:<45}"
            f"{record['author'][:24]:<25}"
            f"{year_text:<6}"
        )


def main() -> None:
    try:
        with sqlite3.connect(DATABASE_PATH) as connection:
            create_database(connection)

            try:
                docs = fetch_books(query=DEFAULT_QUERY, limit=DEFAULT_LIMIT)
                records = extract_book_records(docs)
                inserted = store_books(connection, records)

                print(
                    f"Fetched {len(records)} books; "
                    f"inserted {inserted} new records."
                )

            except RuntimeError as exc:
                print(f"API error: {exc}")

            saved_records = retrieve_books(connection)

        display_books(saved_records)

    except sqlite3.Error as exc:
        print(f"Database error: {exc}")


if __name__ == "__main__":
    main()
