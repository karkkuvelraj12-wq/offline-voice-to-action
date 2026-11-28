import time
import re

from audio.tts import speak
from audio.stt import transcribe_once

from perception.uia import (
    get_active_window_info,
    click_control,
    describe_active_controls
)

from perception.ocr import read_screen

from planner.llm import (
    ask_llm,
    analyze_screen,
    answer_from_context
)

from actions.executor import execute_action
from actions.question_answer import answer_document_question


def main():

    print("\n================================")
    print("     OFFLINE AI VOICE ASSISTANT")
    print("================================")

    # DOCUMENT / SCREEN CONTEXT
    last_screen_text = ""
    last_analysis = None

    # FILE CONFIRMATION STATE
    pending_file = None
    awaiting_confirmation = False
    selection_mode = False
    search_results = []
    current_document = None

    while True:

        command = input(
            "\nPress ENTER to speak or Q to quit: "
        ).strip().lower()

        if command == "q":

            print("\nShutting down assistant...")
            speak("Shutting down.")
            break

        # =================================
        # SPEECH RECOGNITION
        # =================================

        print("\nListening...")

        text = transcribe_once()

        if not text or not text.strip():

            print("No speech detected.")
            continue

        print("\nRecognized:", text)

        # =================================
        # DIRECT DOCUMENT Q&A
        # =================================

        if current_document and not awaiting_confirmation:

            command_text = re.sub(
                r"[^\w\s]",
                "",
                text.lower()
            ).strip()

            command_keywords = (
                "find ",
                "search ",
                "open folder",
                "analyze screen",
                "read screen",
                "scan screen",
            )

            if not command_text.startswith(command_keywords):

                print(
                    "\nAnswering directly "
                    "from the selected document..."
                )

                result = answer_document_question(
                    current_document,
                    text
                )

                if result.get("success"):

                    print(
                        "\n========== DOCUMENT ANSWER =========="
                    )

                    print(result["answer"])

                    speak(result["answer"])

                else:

                    print(
                        "\nDocument Q&A failed:",
                        result.get(
                            "error",
                            result.get(
                                "answer",
                                "Unknown error"
                            )
                        )
                    )

                    speak(
                        "I couldn't answer "
                        "that question."
                    )

                continue

        # =================================
        # SEARCH RESULT SELECTION
        # =================================

        if selection_mode and search_results:

            selection_map = {
                "one": 1, "1": 1, "first": 1,
                "two": 2, "2": 2, "second": 2,
                "three": 3, "3": 3, "third": 3,
                "four": 4, "4": 4, "fourth": 4,
                "five": 5, "5": 5, "fifth": 5,
                "six": 6, "6": 6, "sixth": 6,
                "seven": 7, "7": 7, "seventh": 7,
                "eight": 8, "8": 8, "eighth": 8,
                "nine": 9, "9": 9, "ninth": 9,
                "ten": 10, "10": 10, "tenth": 10,
                "eleven": 11, "11": 11, "eleventh": 11,
                "twelve": 12, "12": 12, "twelfth": 12
            }

            normalized_command = (
                text.lower().strip().rstrip(".!?")
            )

            for prefix in (
                "open ",
                "select ",
                "choose ",
                "number "
            ):

                if normalized_command.startswith(prefix):

                    normalized_command = (
                        normalized_command[len(prefix):]
                    )

            normalized_command = normalized_command.strip()

            if normalized_command in (
                "cancel",
                "cancel selection",
                "never mind"
            ):

                selection_mode = False
                search_results = []

                print("File selection cancelled.")
                speak("File selection cancelled.")

                continue

            if normalized_command in selection_map:

                selected_number = selection_map[
                    normalized_command
                ]

                if 1 <= selected_number <= len(search_results):

                    selected_file = search_results[
                        selected_number - 1
                    ]

                    selection_mode = False

                    pending_file = selected_file["path"]
                    awaiting_confirmation = True

                    message = (
                        f"You selected {selected_file['name']}. "
                        "Would you like me to open it?"
                    )

                    print("\n" + message)
                    speak(message)

                    continue

                else:

                    message = (
                        f"Invalid selection. Choose a number "
                        f"between 1 and {len(search_results)}."
                    )

                    print(message)
                    speak(message)

                    continue

            else:

                message = (
                    f"Please select a number between 1 and "
                    f"{len(search_results)}, or say cancel."
                )

                print(message)
                speak(message)

                continue

        # =================================
        # FILE CONFIRMATION HANDLER
        # =================================

        if awaiting_confirmation:

            response = re.sub(
                r"[^\w\s]",
                "",
                text.lower()
            ).strip()

            print(
                "\nCONFIRMATION RECOGNIZED:",
                repr(response)
            )

            positive_responses = {
                "yes",
                "yeah",
                "yep",
                "confirm",
                "open it",
                "go ahead",
                "sure",
                "okay",
                "ok"
            }

            negative_responses = {
                "no",
                "nope",
                "cancel",
                "dont",
                "do not",
                "never mind",
                "not now"
            }

            if response in positive_responses:

                if pending_file:

                    from actions.tools import open_file

                    print("\nOpening approved file...")

                    speak("Opening the file.")

                    result = open_file(pending_file)

                    print(result)

                    if isinstance(result, dict):

                        open_success = result.get(
                            "success",
                            False
                        )

                    else:

                        open_success = (
                            isinstance(result, str)
                            and "successfully opened"
                            in result.lower()
                        )

                    if open_success:

                        current_document = pending_file

                        print(
                            "\nDocument selected "
                            "for future questions."
                        )

                        speak(
                            "The document is ready "
                            "for your questions."
                        )

                    else:

                        print(
                            "\nFailed to open the file."
                        )

                        speak(
                            "I couldn't open the file."
                        )

                pending_file = None
                awaiting_confirmation = False

            elif response in negative_responses:

                print("\nFile opening cancelled.")

                speak("Okay, cancelled.")

                pending_file = None
                awaiting_confirmation = False

            else:

                print("\nPlease say yes or no.")

                speak("Please say yes or no.")

            continue

        # =================================
        # COMMAND PLANNING
        # =================================

        print("\nThinking with local AI...")

        plan = ask_llm(text)

        print("\n========== AI ACTION PLAN ==========")

        for key, value in plan.items():

            print(f"{key}: {value}")

        intent = plan.get("intent")

        # =================================
        # ACTIVE SCREEN CONTEXT
        # =================================

        if intent == "screen_context":

            print("\nInspecting active application...")

            result = describe_active_controls()

            if result["success"]:

                print(
                    "\n========== ACTIVE SCREEN =========="
                )

                print(result["message"])

                speak(result["message"])

            else:

                print(result["message"])

                speak(
                    "Unable to inspect "
                    "the active screen."
                )

            continue

        # =================================
        # ACTION 1: OPEN FOLDER
        # =================================

        if intent == "open_folder":

            print("\nExecuting folder action...")

            result = execute_action(plan)

            print(result)

            if isinstance(result, dict):

                speak(
                    result.get(
                        "message",
                        "Folder action completed."
                    )
                )

        # =================================
        # ACTION 2: LAUNCH APPLICATION
        # =================================

        elif intent == "launch_app":

            from actions.tools import launch_app

            print("\nLaunching application...")

            result = launch_app(
                plan.get("target", "")
            )

            if isinstance(result, dict):

                message = result.get(
                    "message",
                    "Action completed."
                )

            else:

                message = str(result)

            print(message)
            speak(message)

        # =================================
        # ACTION 3: TYPE TEXT
        # =================================

        elif intent == "type_text":

            from actions.tools import type_text

            print(
                "\nPreparing to type. "
                "Switch to your target window now."
            )

            speak(
                "Switch to your target window. "
                "Typing in three seconds."
            )

            time.sleep(3)

            result = type_text(
                plan.get("target", "")
            )

            if isinstance(result, dict):

                message = result.get(
                    "message",
                    "Action completed."
                )

            else:

                message = str(result)

            print(message)
            speak(message)

        # =================================
        # ACTION 4: KEYBOARD ACTION
        # =================================

        elif intent == "keyboard_action":

            from actions.tools import keyboard_action

            action = plan.get("target", "")

            print(
                f"\nExecuting keyboard action: {action}"
            )

            result = keyboard_action(action)

            if isinstance(result, dict):

                message = result.get(
                    "message",
                    "Action completed."
                )

            else:

                message = str(result)

            print(message)
            speak(message)

        # =================================
        # ACTION 5: CLICK CONTROL
        # =================================

        elif intent == "click_control":

            control_name = plan.get(
                "target",
                ""
            )

            print(
                f"\nRequested UI control: {control_name}"
            )

            confirmation = input(
                f"Do you want me to click "
                f"'{control_name}'? (yes/no): "
            ).strip().lower()

            if confirmation in ("yes", "y"):

                app_info = get_active_window_info()

                if not app_info["success"]:

                    print(
                        "Unable to identify active window."
                    )

                    speak(
                        "Unable to identify "
                        "the active window."
                    )

                    continue

                result = click_control(
                    control_name,
                    expected_window_title=(
                        app_info["window_title"]
                    )
                )

                print(result)

                if isinstance(result, dict):

                    speak(
                        result.get(
                            "message",
                            "Action completed."
                        )
                    )

                else:

                    speak(str(result))

            else:

                print("Click cancelled.")

                speak("Click cancelled.")

        # =================================
        # ACTION 6: ANALYZE ACTIVE SCREEN
        # =================================

        elif intent == "analyze_screen":

            print(
                "\nSwitch to the application "
                "you want me to read."
            )

            print("You have 7 seconds...")

            for i in range(7, 0, -1):

                print(f"Capturing in {i}...")

                time.sleep(1)

            print(
                "\nIdentifying active application..."
            )

            app_info = get_active_window_info()

            if not app_info["success"]:

                print(
                    "UI Automation error:",
                    app_info.get(
                        "error",
                        "Unknown error"
                    )
                )

                speak(
                    "Unable to identify "
                    "the active application."
                )

                continue

            print(
                "\nApplication:",
                app_info["application"]
            )

            print(
                "Window:",
                app_info["window_title"]
            )

            # EXTRACT UI AUTOMATION CONTENT

            document_elements = [
                f'{item["type"]}: {item["name"]}'
                for item in app_info["visible_elements"]
                if item["name"].strip()
            ]

            ui_text = "\n".join(document_elements)

            screen_text = (
                ui_text.replace("\r\n", "\n")
                .replace("\r", "\n")
            )

            # OCR FALLBACK

            if not screen_text.strip():

                print(
                    "\nNo accessible document found. "
                    "Trying OCR..."
                )

                screen = read_screen()

                if not screen["success"]:

                    print(
                        "OCR error:",
                        screen.get(
                            "error",
                            "Unknown error"
                        )
                    )

                    speak(
                        "Screen reading failed."
                    )

                    continue

                screen_text = screen["screen_text"]

            else:

                print(
                    "\nUsing UI Automation "
                    "extracted text..."
                )

            # DISPLAY EXTRACTED CONTENT

            print(
                "\n========== EXTRACTED CONTENT =========="
            )

            print(screen_text)

            if not screen_text.strip():

                print(
                    "No readable content detected."
                )

                speak(
                    "No readable content detected."
                )

                continue

            # SAVE CONTEXT BEFORE AI ANALYSIS

            last_screen_text = screen_text
            last_analysis = None

            # ANALYZE WITH LOCAL AI

            print("\nAnalyzing with local AI...")

            result = analyze_screen(
                screen_text,
                application=app_info["application"],
                window_title=app_info["window_title"]
            )

            if result.get("success"):

                last_analysis = result["analysis"]

                print(
                    "\n========== SCREEN ANALYSIS =========="
                )

                for key, value in last_analysis.items():

                    print(f"{key}: {value}")

                speak(
                    "Screen analysis completed."
                )

            else:

                print(
                    "\nAnalysis error:",
                    result.get(
                        "error",
                        "Unknown error"
                    )
                )

                print(
                    "Extracted screen content is "
                    "still available for questions."
                )

                speak(
                    "Screen content captured, "
                    "but analysis failed."
                )

            speak(
                "Screen content captured."
            )

        # =================================
        # ACTION 7: ANSWER QUESTIONS
        # =================================

        elif intent == "answer_question":

            # PRIORITY 1: SELECTED FILE

            if current_document:

                print(
                    "\nAnswering using selected document..."
                )

                result = answer_document_question(
                    current_document,
                    text
                )

                if result.get("success"):

                    print(
                        "\n========== DOCUMENT ANSWER =========="
                    )

                    print(result["answer"])

                    print(
                        "\nAnswer basis:",
                        result.get(
                            "basis",
                            "unknown"
                        )
                    )

                    speak(result["answer"])

                else:

                    error_message = result.get(
                        "error",
                        result.get(
                            "answer",
                            "Unknown error"
                        )
                    )

                    print(
                        "\nAnswering error:",
                        error_message
                    )

                    speak(
                        "I couldn't answer "
                        "that question."
                    )

            # PRIORITY 2: SCREEN CONTEXT

            elif last_screen_text:

                print(
                    "\nAnswering using "
                    "previously captured screen..."
                )

                result = answer_from_context(
                    question=text,
                    screen_text=last_screen_text,
                    analysis=last_analysis
                )

                if result.get("success"):

                    print(
                        "\n========== ANSWER =========="
                    )

                    print(result["answer"])

                    print(
                        "\nAnswer basis:",
                        result.get(
                            "basis",
                            "unknown"
                        )
                    )

                    speak(result["answer"])

                else:

                    print(
                        "\nAnswering error:",
                        result.get(
                            "error",
                            "Unknown error"
                        )
                    )

                    speak(
                        "I couldn't answer "
                        "that question."
                    )

            # PRIORITY 3: NO CONTEXT

            else:

                message = (
                    "No document context is available. "
                    "Find a file or analyze a screen first."
                )

                print("\n" + message)

                speak(message)

        # =================================
        # ACTION 8: FIND FILES
        # =================================

        elif intent == "find_file":

            print("\nSearching your files...")

            selection_mode = False
            search_results = []

            result = execute_action(plan)

            print(
                "\n========== FILE SEARCH RESULTS =========="
            )

            if not result.get("success"):

                print(
                    "Search error:",
                    result.get(
                        "message",
                        "Unknown error"
                    )
                )

                speak("File search failed.")

                continue

            files = result["results"]

            search_results = files

            if len(files) == 0:

                print("No matching files found.")

                speak(
                    "I couldn't find "
                    "any matching files."
                )

            elif len(files) == 1:

                selected_file = files[0]

                pending_file = selected_file["path"]

                print(
                    "\nFound:",
                    selected_file["name"]
                )

                print(
                    "Path:",
                    pending_file
                )

                awaiting_confirmation = True

                message = (
                    f"I found {selected_file['name']}. "
                    "Would you like me to open it?"
                )

                print("\n" + message)

                speak(message)

            else:

                print(
                    f"Found {len(files)} matching files."
                )

                for index, file in enumerate(
                    files,
                    1
                ):

                    print(
                        f"{index}. {file['name']}"
                    )

                speak(
                    "I found multiple files. "
                    "Say the number of the file "
                    "you want to open."
                )

                selection_mode = True

                search_results = files

        # =================================
        # UNKNOWN COMMAND
        # =================================

        elif intent == "unknown":

            print(
                "\nI couldn't understand that command."
            )

            speak(
                "Sorry, I couldn't understand "
                "that command."
            )

        # =================================
        # UNHANDLED INTENT
        # =================================

        else:

            print(
                "\nUnsupported action:",
                intent
            )

            speak(
                "This action is not supported yet."
            )


if __name__ == "__main__":

    main()