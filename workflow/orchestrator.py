
from planner.llm import call_ollama


ALLOWED_STEPS = {
    "find_file",
    "analyze_screen",
    "answer_question",
    "open_folder"
}


def validate_steps(steps):

    if not isinstance(steps, list) or not steps:
        return False

    actions = [step.get("action") for step in steps]

    # Reject unknown actions
    if any(action not in ALLOWED_STEPS for action in actions):
        return False

    # Analysis requires a prior file search in this workflow
    if "analyze_screen" in actions:
        if "find_file" not in actions:
            return False

    # Answering document questions requires prior analysis
    if "answer_question" in actions:
        if "analyze_screen" not in actions:
            return False

    # Ensure required ordering
    if "find_file" in actions and "analyze_screen" in actions:
        if actions.index("find_file") > actions.index("analyze_screen"):
            return False

    if "analyze_screen" in actions and "answer_question" in actions:
        if actions.index("analyze_screen") > actions.index("answer_question"):
            return False

    return True


def create_workflow(user_command):

    prompt = f"""
You are a workflow planner for an offline desktop assistant.

Break the user's request into a complete ordered sequence of actions.

Allowed actions:
- find_file
- analyze_screen
- answer_question
- open_folder

Rules:
- Finding a document requires find_file.
- Reading or inspecting a found document requires analyze_screen.
- Summarizing or answering questions about a document requires answer_question.
- Reading a document requires find_file before analyze_screen.
- Answering document questions requires analyze_screen first.
- Never generate code or shell commands.
- Return JSON only.

Example:
User:
Find my Physics lab report, read it, and summarize it.

JSON:
{{
    "goal": "Find and summarize the Physics lab report",
    "steps": [
        {{
            "action": "find_file",
            "target": "Physics lab report"
        }},
        {{
            "action": "analyze_screen",
            "target": "Physics lab report"
        }},
        {{
            "action": "answer_question",
            "target": "Summarize the experiment"
        }}
    ]
}}

User request:
{user_command}
"""

    try:

        result = call_ollama(prompt)

        steps = result.get("steps", [])

        validated_steps = []

        for step in steps:

            if not isinstance(step, dict):
                continue

            action = step.get("action")

            if action not in ALLOWED_STEPS:
                continue

            validated_steps.append({
                "action": action,
                "target": str(step.get("target", ""))
            })

        if not validate_steps(validated_steps):

            return {
                "success": False,
                "goal": result.get("goal", ""),
                "steps": [],
                "error": "Workflow steps failed dependency validation."
            }

        return {
            "success": True,
            "goal": result.get("goal", ""),
            "steps": validated_steps
        }

    except Exception as error:

        return {
            "success": False,
            "goal": "",
            "steps": [],
            "error": str(error)
        }
