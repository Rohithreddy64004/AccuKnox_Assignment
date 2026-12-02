# Assignment 1 – Question 1: Fetch Books from an API

This program fetches book details from the Open Library API and stores them in a SQLite database.

## What the program does

- Connects to the Open Library Search API.
- Fetches up to 10 books using the search term `python`.
- Extracts each book's title, author and first publication year.
- Saves the details in a SQLite database.
- Skips duplicate records when running the program again.
- Displays the saved books in the terminal.

If a title or author is missing, the program displays `Unknown title` or `Unknown author`. Missing publication years are stored as `NULL`. It also handles API errors, including HTTP 429, without automatically retrying the request.

## API Details

**API endpoint:**  
https://openlibrary.org/search.json

The program reads book information from the `docs` array in the API response.

## How to Run

Open the terminal from the project root and run:

```powershell
python .\assignment1\question1\book_api.py
```

## Database

The program automatically creates a SQLite database named `books.db` inside the Question 1 folder.

The database stores the following details:

- Book title
- Author name
- First publication year

## Dependencies

This program uses Python's built-in modules, so no additional packages are required for Question 1.

Matplotlib is included in the project's `requirements.txt` for Question 2.

## Verification

The program was run successfully and fetched 10 books from the Open Library API. The records were saved in SQLite and displayed in the terminal. Running it again skips existing records to avoid duplicates.