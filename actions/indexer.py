import os
import sqlite3
from pathlib import Path

from actions.document_reader import extract_text


DB_PATH = Path(__file__).parent / "document_index.db"

ALLOWED_LOCATIONS = {
    "documents": Path.home() / "Documents",
    "downloads": Path.home() / "Downloads",
    "desktop": Path.home() / "Desktop",
    "onedrive": Path.home() / "OneDrive",
}

ALLOWED_EXTENSIONS = {
    ".pdf", ".docx", ".doc", ".txt",
    ".pptx", ".xlsx", ".xls", ".csv"
}

SKIP_DIRS = {
    "node_modules", ".git", ".venv", "venv",
    "__pycache__", "site-packages", "dist", "build",
    ".idea", ".vscode", "cache", "caches"
}


def initialize_database():
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                path TEXT PRIMARY KEY,
                name TEXT,
                modified_time REAL,
                file_size INTEGER,
                content TEXT
            )
        """)


def index_documents(search_locations=None, custom_folders=None):

    if search_locations is None:
        search_locations = ["documents", "downloads", "desktop", "onedrive"]

    initialize_database()

    indexed_count = 0
    skipped_count = 0
    error_count = 0

    folders_to_scan = []

    if custom_folders:
        folders_to_scan = [Path(folder) for folder in custom_folders]
    else:
        for location_name in search_locations:
            folder = ALLOWED_LOCATIONS.get(location_name.lower())

            if folder and folder.exists():
                folders_to_scan.append(folder)

    with sqlite3.connect(DB_PATH) as connection:

        for folder in folders_to_scan:

            if not folder.exists():
                continue

            for root, dirs, files in os.walk(folder):

                dirs[:] = [
                    directory for directory in dirs
                    if directory.lower() not in SKIP_DIRS
                    and not directory.startswith(".")
                ]

                for filename in files:

                    file_path = Path(root) / filename

                    if file_path.suffix.lower() not in ALLOWED_EXTENSIONS:
                        continue

                    try:
                        modified_time = file_path.stat().st_mtime
                        file_size = file_path.stat().st_size
                        absolute_path = str(file_path.resolve())

                        existing = connection.execute(
                            "SELECT modified_time, file_size FROM documents WHERE path = ?",
                            (absolute_path,)
                        ).fetchone()

                        if existing and existing[0] == modified_time and existing[1] == file_size:
                            skipped_count += 1
                            continue

                        print(f"Indexing: {filename}")

                        content = ""

                        try:
                            content = extract_text(absolute_path)
                        except Exception as error:
                            print(f"Extraction failed for {filename}: {error}")
                            error_count += 1

                        connection.execute("""
                            INSERT OR REPLACE INTO documents
                            (path, name, modified_time, file_size, content)
                            VALUES (?, ?, ?, ?, ?)
                        """, (
                            absolute_path,
                            filename,
                            modified_time,
                            file_size,
                            content
                        ))

                        indexed_count += 1

                    except Exception as error:
                        print(f"Error indexing {filename}: {error}")
                        error_count += 1

    return {
        "indexed": indexed_count,
        "skipped": skipped_count,
        "errors": error_count
    }


def search_index(query):

    if not query or not query.strip():
        return []

    initialize_database()

    import re

    query_words = list(dict.fromkeys(
        re.findall(r"[a-z0-9]+", query.lower())
    ))

    stop_words = {
        "my", "the", "a", "an", "for", "to",
        "in", "on", "of", "find", "search",
        "locate", "open", "file", "folder"
    }

    query_words = [
        word for word in query_words
        if word not in stop_words
    ]

    if not query_words:
        return []

    results = []
    seen_paths = set()

    def calculate_score(name, content=""):

        name_lower = name.lower()
        name_words = set(re.findall(r"[a-z0-9]+", name_lower))
        content_words = set(re.findall(r"[a-z0-9]+", (content or "").lower()))

        matched_filename = [
            word for word in query_words
            if word in name_words
        ]

        matched_content = [
            word for word in query_words
            if word in content_words
        ]

        score = 0

        # Exact phrase match
        if " ".join(query_words) in name_lower:
            score += 100

        # Filename matches
        score += len(matched_filename) * 30

        # Content matches are weaker
        score += len(matched_content) * 3

        # All query words in filename
        if all(word in name_words for word in query_words):
            score += 50

        # Penalize incomplete filename matches
        if matched_filename and len(matched_filename) < len(query_words):
            score -= 10

        return score, matched_filename, matched_content

    # Search indexed documents
    with sqlite3.connect(DB_PATH) as connection:

        rows = connection.execute(
            "SELECT path, name, content FROM documents"
        ).fetchall()

        for path, name, content in rows:

            score, matched_filename, matched_content = calculate_score(
                name, content
            )

            if score > 0:

                results.append({
                    "path": path,
                    "name": name,
                    "score": score,
                    "matched_filename": matched_filename,
                    "matched_content": matched_content,
                    "is_folder": False
                })

                seen_paths.add(str(Path(path).resolve()))

    # Search actual folders and filenames
    for location in ALLOWED_LOCATIONS.values():

        if not location.exists():
            continue

        for root, dirs, files in os.walk(location):

            dirs[:] = [
                directory for directory in dirs
                if directory.lower() not in SKIP_DIRS
                and not directory.startswith(".")
            ]

            for name in dirs + files:

                path = Path(root) / name
                absolute_path = str(path.resolve())

                if absolute_path in seen_paths:
                    continue

                score, matched_filename, _ = calculate_score(name)

                if score > 0:

                    results.append({
                        "path": absolute_path,
                        "name": name,
                        "score": score,
                        "matched_filename": matched_filename,
                        "matched_content": [],
                        "is_folder": path.is_dir()
                    })

                    seen_paths.add(absolute_path)

    # Prioritize files over folders when scores are equal
    results.sort(
        key=lambda item: (
            item["score"],
            not item.get("is_folder", False)
        ),
        reverse=True
    )

    return results[:10]