import json
import urllib.request
import re

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen2.5:3b"


def call_ollama(prompt, temperature=0):
    """Send a prompt to the locally running Ollama model."""

    payload = {
        "model": MODEL,
        "stream": False,
        "format": "json",
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "options": {
            "temperature": temperature,
            "num_predict": 600
        }
    }

    data = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(
        OLLAMA_URL,
        data=data,
        headers={"Content-Type": "application/json"}
    )

    with urllib.request.urlopen(request, timeout=120) as response:
        result = json.loads(response.read().decode("utf-8"))

    content = result["message"]["content"]
    return json.loads(content)


def ask_llm(user_command):
    """Convert a spoken command into a structured action plan."""

    command = user_command.lower().strip()
    command = re.sub(r"\s+", " ", user_command.lower().strip())
    command = re.sub(r"[.!?,;:]+$", "", command).strip()

    # Deterministic folder classification
    folder_patterns = [
        r"\bfolder\b",
        r"\bdirectory\b",
        r"\bgo to\b",
        r"\bnavigate to\b"
    ]

    if any(re.search(pattern, command) for pattern in folder_patterns):

        cleaned_target = re.sub(
            r"^(go to|navigate to|open|find|locate|search for)\s+",
            "",
            user_command.strip(),
            flags=re.IGNORECASE
        )

        cleaned_target = re.sub(
            r"\b(folder|directory)\b",
            "",
            cleaned_target,
            flags=re.IGNORECASE
        ).strip().rstrip(".!?")

        return {
            "intent": "open_folder",
            "target": cleaned_target,
            "explanation": "Deterministic folder classification."
        }
        
        # APPLICATION LAUNCH CLASSIFICATION
    app_match = re.match(
        r"^(open|launch|start)\s+(.+?)\s*$",
        command.lower().strip()
    )

    if app_match:

        app_name = app_match.group(2).strip()

        app_aliases = {
            "notepad": "notepad",
            "calculator": "calculator",
            "calc": "calculator",
            "paint": "paint",
            "file explorer": "file explorer",
            "explorer": "file explorer",
            "command prompt": "command prompt",
            "cmd": "command prompt",
            "powershell": "powershell",
            "task manager": "task manager",
            "snipping tool": "snipping tool",
            "settings": "settings",
            "chrome": "chrome",
            "google chrome": "chrome",
            "edge": "edge",
            "microsoft edge": "edge",
            "vscode": "vscode",
            "vs code": "vscode",
            "visual studio code": "vscode",
        }

        if app_name in app_aliases:
            return {
                "intent": "launch_app",
                "target": app_aliases[app_name],
                "explanation": "Approved application launch."
            }
        # Deterministic typing classification
    type_patterns = [
        r"^type\s+(.+)$",
        r"^write\s+(.+)$",
        r"^enter\s+(.+)$"
    ]

    for pattern in type_patterns:
        match = re.match(pattern, command, re.IGNORECASE)
        if match:
            return {
                "intent": "type_text",
                "target": match.group(1).strip(),
                "explanation": "Deterministic typing classification."
            }            
                # Deterministic keyboard classification
    keyboard_actions = {
        "enter": ["press enter", "hit enter", "enter key"],
        "escape": ["press escape", "press esc", "hit escape", "hit esc"],
        "tab": ["press tab", "hit tab"],
        "backspace": ["press backspace", "hit backspace"],
        "delete": ["press delete", "hit delete"],
        "undo": ["undo", "undo that"],
        "save": ["save", "save file"],
        "select_all": ["select all"],
    }

    normalized_command = command.lower().strip().rstrip(".!?")

    for action, phrases in keyboard_actions.items():
        if normalized_command in phrases:
            return {
                "intent": "keyboard_action",
                "target": action,
                "explanation": "Deterministic keyboard classification."
            }
        # DETERMINISTIC UI INTERACTION CLASSIFICATION

    click_match = re.match(
        r"^(?:click|press|select)\s+(?:the\s+)?(.+?)(?:\s+button)?[.!?]*$",
        command,
        re.IGNORECASE
    )

    if click_match:

        control_name = click_match.group(1).strip()

        return {
            "intent": "click_control",
            "target": control_name,
            "explanation": "Deterministic UI control classification."
        }        
        # ACTIVE SCREEN CONTEXT CLASSIFICATION

        # ACTIVE SCREEN CONTEXT CLASSIFICATION

    screen_context_phrases = [
        "what buttons are available",
        "what buttons can i click",
        "show available controls",
        "what controls are available",
        "which application am i using",
        "what application is open",
        "what can i do on this screen",
        "is there a save button",
        "what text is written",
        "what is written on the screen",
        "what is written in this document",
        "what text is in the document",
        "is the document modified",
        "is this document modified",
        "which formatting options are available",
        "what formatting options are available",
        "what is the current line",
        "what line am i on",
        "what is the current column",
        "what line and column",
    ]

    if any(phrase in command for phrase in screen_context_phrases):
        return {
            "intent": "answer_question",
            "target": command,
            "explanation": "Screen-related question."
        }
    # Deterministic file classification
    file_patterns = [
        r"\bfind\b",
        r"\blocate\b",
        r"\bsearch for\b",
        r"\bopen\b"
    ]

    if any(re.search(pattern, command) for pattern in file_patterns):

        cleaned_target = re.sub(
            r"^(find|locate|search for|open)\s+",
            "",
            user_command.strip(),
            flags=re.IGNORECASE
        ).rstrip(".!?")

        return {
            "intent": "find_file",
            "target": cleaned_target,
            "explanation": "Deterministic file classification."
        }

    prompt = f"""
You are the intent-classification engine of an offline desktop voice assistant.

Your task is to classify the user's command into EXACTLY ONE intent.

INTENTS:

1. open_folder
Use when the user wants to open, navigate to, or access a folder.
Examples:
- Open my Downloads folder.
- Open Documents.
- Go to my Desktop.
- Navigate to the Pictures folder.

2. find_file
Use when the user wants to search for, locate, find, or retrieve a file.
Examples:
- Find requirements.txt.
- Search for my Python project.
- Locate my physics notes.
- Find the PDF about mechanics.

3. analyze_screen
Use when the user wants the assistant to inspect, read, describe, explain, or analyze
the currently visible screen or window itself.
Examples:
- Analyze this screen.
- What is displayed here?
- Read what's on my screen.
- Explain this window.
- Scan the screen.

4. answer_question
Use when the user asks a general question, asks about previously opened documents,
asks about previously analyzed content, requests explanations, summaries, or follow-ups.
Examples:
- What is acceleration?
- Explain this experiment.
- Summarize this document.
- What does the second paragraph mean?
- What was the answer you gave earlier?
- Explain that again.
- What is the mass?

5. unknown
Use only when the command cannot reasonably be classified.

CLASSIFICATION PRIORITY:

1. Explicit folder navigation:
If the user explicitly mentions a folder or directory, or clearly asks
to navigate to a folder, classify as open_folder.

2. File search:
Requests to locate, search for, find, retrieve, or identify the location
of a file -> find_file.
Questions like "where did I save", "where is my file", or "locate my
file" -> find_file.

3. Open requests:
When the user asks to open a named target without explicitly
mentioning a folder or directory, classify it as find_file.
This includes notes, assignments, reports, projects, documents,
presentations, books, images, and other named content.
Words such as "notes", "assignment", "report", or "project" do not
automatically mean a folder.
Only classify as open_folder when the user explicitly identifies
a folder or directory, or clearly requests folder navigation.
Never assume an ambiguous target is a folder.

4. Screen analysis:
Requests to inspect, read, describe, analyze, or explain what is
currently displayed on the screen -> analyze_screen.

5. Questions:
General questions, explanations, summaries, and contextual follow-ups
unrelated to inspecting the current screen -> answer_question.

6. Uncertainty:
If the request cannot reasonably be classified -> unknown.

IMPORTANT RULES:

1. Never generate shell commands.
2. Never invent file paths.
3. Only use the five allowed intents.
4. Do not execute anything.
5. Do not treat a question about a file as a file-search command unless the user
   explicitly wants to locate or search for that file.
6. Do not treat a question about the current screen as analyze_screen unless
   the user is explicitly asking you to inspect the screen.
7. Follow-up questions referring to previous conversation or analyzed content
   should normally use answer_question.
8. Return valid JSON only.

OUTPUT FORMAT:

{{
    "intent": "unknown",
    "target": "",
    "explanation": ""
}}

USER COMMAND:
{user_command}
"""

    try:
        plan = call_ollama(prompt)

        allowed_intents = {
    "open_folder",
    "launch_app",
    "type_text",
    "keyboard_action",
    "click_control",
    "screen_context",
    "find_file",
    "analyze_screen",
    "answer_question",
    "unknown"
}

        if plan.get("intent") not in allowed_intents:
            return {
                "intent": "unknown",
                "target": "",
                "explanation": "Invalid intent returned by AI."
            }

        return {
            "intent": plan.get("intent", "unknown"),
            "target": str(plan.get("target", "")),
            "explanation": str(plan.get("explanation", ""))
        }

    except Exception as error:
        return {
            "intent": "unknown",
            "target": "",
            "explanation": f"Planning failed: {error}"
        }


def classify_document(screen_text):
    """Classify common document types using deterministic rules."""

    text = screen_text.lower()

    if "physics lab report" in text:
        return "Physics Lab Report"

    if "resume" in text or "curriculum vitae" in text:
        return "Resume"

    if "invoice" in text:
        return "Invoice"

    if "research paper" in text or "abstract" in text:
        return "Research Paper"

    if "experiment:" in text and (
        "mass:" in text or "acceleration:" in text
    ):
        return "Lab Report"

    return "Unknown"


def analyze_screen(screen_text, application=None, window_title=None):
    """Analyze a screen using deterministic extraction and local AI."""

    if not screen_text or not screen_text.strip():
        return {
            "success": False,
            "error": "No readable text detected."
        }

    lines = [
        line.strip()
        for line in screen_text.splitlines()
        if line.strip()
    ]

    # -----------------------------------------
    # 1. DETERMINISTIC VISIBLE ELEMENT EXTRACTION
    # -----------------------------------------

    visible_elements = []

    control_types = (
        "Button",
        "MenuItem",
        "Menu",
        "TabItem",
        "TextBox",
        "Edit",
        "ComboBox",
        "CheckBox",
        "RadioButton",
        "ListItem",
        "Hyperlink",
        "GroupBox",
        "Static",
        "Dialog",
        "Pane"
    )

    for line in lines:

        for control_type in control_types:

            prefix = control_type + ":"

            if line.startswith(prefix):

                label = line[len(prefix):].strip()

                if label:

                    visible_elements.append({
                        "type": control_type,
                        "label": label
                    })

                break

    # -----------------------------------------
    # 2. DETERMINISTIC DATA EXTRACTION
    # -----------------------------------------

    extracted_data = {}

    for line in lines:

        if ":" not in line:
            continue

        control_type, content = line.split(":", 1)

        control_type = control_type.strip()
        content = content.strip()

        if control_type not in ("Static", "TabItem"):
            continue

        if not content:
            continue

        # Calculator display
        if content.startswith("Display is"):
            extracted_data["display"] = content.replace(
                "Display is", "", 1
            ).strip()

        # Calculator expression
        elif content.startswith("Expression is"):
            extracted_data["expression"] = content.replace(
                "Expression is", "", 1
            ).strip()

        # Line and column
        elif re.search(r"Ln\s+\d+,\s*Col\s+\d+", content):
            extracted_data["cursor_position"] = content

        # Character count
        elif "characters" in content.lower():
            extracted_data["character_count"] = content

        # Document format
        elif content in ("Plain text", "Rich Text"):
            extracted_data["document_format"] = content

        # Zoom
        elif "%" in content and content.strip().endswith("%"):
            extracted_data["zoom"] = content

        # Line endings
        elif "CRLF" in content or "LF" == content:
            extracted_data["line_endings"] = content

        # Encoding
        elif content.upper() in ("UTF-8", "UTF-16"):
            extracted_data["encoding"] = content

        # Document modification status
        elif "Modified" in content:
            extracted_data["document_status"] = "Modified"

    # Detect modified documents from tab names
    for line in lines:

        if line.startswith("TabItem:") and "Modified" in line:
            extracted_data["document_status"] = "Modified"

    # -----------------------------------------
    # 3. LOCAL AI ANALYSIS
    # -----------------------------------------

    prompt = f"""
Analyze the screen using ONLY the supplied information.

Application: {application}
Window: {window_title}

Screen content:
{screen_text[:5000]}

Return ONLY valid JSON:

{{
    "summary": "",
    "screen_purpose": "",
    "uncertain_text": []
}}

Rules:
- Do not invent information.
- Keep the summary short.
- Describe the purpose of the screen.
- Mention uncertainty when appropriate.
- Return valid JSON only.
"""

    try:

        raw_result = call_ollama(prompt)

        if isinstance(raw_result, dict):

            analysis = raw_result

        else:

            raw_text = str(raw_result).strip()

            raw_text = re.sub(
                r"^```(?:json)?\s*|\s*```$",
                "",
                raw_text,
                flags=re.IGNORECASE
            ).strip()

            try:

                analysis = json.loads(raw_text)

            except json.JSONDecodeError:

                start = raw_text.find("{")
                end = raw_text.rfind("}")

                if start != -1 and end > start:

                    analysis = json.loads(
                        raw_text[start:end + 1]
                    )

                else:

                    raise ValueError(
                        "Invalid JSON from local model."
                    )

        if not isinstance(analysis, dict):
            raise ValueError("Expected JSON object.")

        # -----------------------------------------
        # 4. COMBINE DETERMINISTIC + AI RESULTS
        # -----------------------------------------

        analysis.setdefault("summary", "")
        analysis.setdefault("screen_purpose", "")
        analysis.setdefault("uncertain_text", [])

        # Python extraction takes priority
        analysis["visible_elements"] = visible_elements
        analysis["extracted_data"] = extracted_data

        analysis["document_title"] = (
            lines[0] if lines else None
        )

        analysis["document_type"] = classify_document(
            screen_text
        )

        analysis["application"] = application
        analysis["window_title"] = window_title

        return {
            "success": True,
            "analysis": analysis
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }



def answer_from_context(
    question,
    screen_text,
    analysis=None,
    conversation_history=None
):
    """Answer questions using screen context and clearly labeled general knowledge."""

    if not screen_text or not screen_text.strip():
        return {
            "success": False,
            "error": "No context available."
        }

    conversation_history = conversation_history or []

    context = screen_text[:5000]

    compact_analysis = {}

    if isinstance(analysis, dict):
        compact_analysis = {
            "summary": analysis.get("summary", ""),
            "screen_purpose": analysis.get("screen_purpose", ""),
            "visible_elements": analysis.get("visible_elements", []),
            "extracted_data": analysis.get("extracted_data", {})
        }

    history = conversation_history[-4:]

    prompt = f"""
You are a helpful offline desktop assistant.

Answer the user's question intelligently.

SCREEN TEXT:
{context}

SCREEN ANALYSIS:
{json.dumps(compact_analysis, ensure_ascii=False)}

RECENT CONVERSATION:
{json.dumps(history, ensure_ascii=False)}

QUESTION:
{question}

RULES:
- Answer clearly and concisely.
- Use screen context when it supports the answer.
- You may use general knowledge to explain common buttons,
  interface controls, concepts, and functions.
- Do not claim that information was visible if it was inferred.
- If the question concerns screen contents, prioritize the captured screen.
- If uncertain, explicitly say so.
- Never return an empty answer.
- Return valid JSON only.

Return exactly this structure:
{{
    "answer": "Your answer",
    "basis": "screen, inference, calculation, or not_in_context"
}}
"""

    try:

        result = call_ollama(prompt)
        

        if isinstance(result, str):

            raw_text = result.strip()

            raw_text = re.sub(
                r"^```(?:json)?\\s*|\\s*```$",
                "",
                raw_text,
                flags=re.IGNORECASE
            ).strip()

            result = json.loads(raw_text)

        if not isinstance(result, dict):
            raise ValueError("Invalid Q&A response.")

        answer = str(result.get("answer", "")).strip()

        if not answer:
            answer = "I couldn't generate a reliable answer."

        return {
            "success": True,
            "answer": answer,
            "basis": result.get("basis", "unknown")
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }
