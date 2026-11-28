import re

from actions.document_reader import extract_text
from actions.tools import find_files


def search_files_by_content(search_term, search_locations=None):
    """Search documents using filename and content relevance."""

    if not search_term or not search_term.strip():
        return {
            "success": False,
            "results": [],
            "message": "Search query is empty."
        }

    query = search_term.lower().strip()

    query_words = list(
        dict.fromkeys(re.findall(r"[a-z0-9]+", query))
    )

    # Stage 1: Search each keyword independently
    candidates = {}

    for keyword in query_words:

        search_result = find_files(
            keyword,
            search_locations=search_locations
        )

        if not search_result.get("success"):
            continue

        for item in search_result["results"]:

            file_path = item["path"]

            if file_path not in candidates:
                candidates[file_path] = item

    # Stage 2: Analyze document contents
    results = []

    for candidate in candidates.values():

        try:
            content = extract_text(candidate["path"])
        except Exception as error:
            print(f"Could not read {candidate['name']}: {error}")
            content = ""

        normalized_content = re.sub(
            r"[^a-z0-9]+",
            " ",
            content.lower()
        )

        content_words = set(normalized_content.split())

        content_matches = [
            word for word in query_words
            if word in content_words
        ]

        # Filename relevance
        filename_score = candidate["score"]

        # Content relevance
        content_score = len(content_matches) * 15

        # Full phrase bonus
        if query in normalized_content:
            content_score += 30

        # Combined relevance
        combined_score = filename_score + content_score

        results.append({
            **candidate,
            "filename_score": filename_score,
            "content_score": content_score,
            "combined_score": combined_score,
            "content_matches": content_matches
        })

    # Stage 3: Rank candidates
    results.sort(
        key=lambda item: (
            item["combined_score"],
            len(item["content_matches"])
        ),
        reverse=True
    )

    return {
        "success": True,
        "results": results[:10],
        "message": f"Analyzed {len(results)} candidate files."
    }