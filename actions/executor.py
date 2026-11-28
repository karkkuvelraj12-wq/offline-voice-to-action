from actions.tools import open_file, open_folder
from actions.indexer import search_index


def execute_action(plan):

    intent = plan.get("intent")
    target = plan.get("target", "")

    if intent == "open_folder":
        return open_folder(target)

    elif intent == "find_file":

        results = search_index(target)

        if not results:
            return {
                "success": True,
                "message": f"No files found matching '{target}'.",
                "results": []
            }

        return {
            "success": True,
            "message": f"Found {len(results)} matching files.",
            "results": results
        }

    elif intent == "open_file":
        return open_file(target)

    return {
        "success": False,
        "message": "Action not supported."
    }