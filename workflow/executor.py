from perception.uia import get_active_window_info
from perception.ocr import read_screen
from pathlib import Path
from workflow.orchestrator import ALLOWED_STEPS
from actions.tools import open_file
from actions.indexer import search_index
from audio.tts import speak
from actions.question_answer import answer_document_question

class WorkflowExecutor:

    def __init__(self, workflow_plan):
        self.plan = workflow_plan
        self.current_step = 0
        self.results = []
        self.current_document = None

    def validate_plan(self):

        if not self.plan.get("success"):
            return False

        steps = self.plan.get("steps", [])

        if not isinstance(steps, list) or not steps:
            return False

        for step in steps:

            if not isinstance(step, dict):
                return False

            if step.get("action") not in ALLOWED_STEPS:
                return False

            if not isinstance(step.get("target", ""), str):
                return False

        return True

    def get_next_step(self):

        steps = self.plan.get("steps", [])

        if self.current_step >= len(steps):
            return None

        step = steps[self.current_step]
        self.current_step += 1

        return step

    def record_result(self, step, result):

        self.results.append({
            "action": step["action"],
            "target": step.get("target", ""),
            "result": result
        })

    def execute_find_file(self, target):

        results = search_index(target)

        result = {
            "success": True,
            "message": f"Found {len(results)} matching files.",
            "results": results
        }

        if not results:
            result["message"] = f"No files found matching '{target}'."

        self.record_result(
            {
                "action": "find_file",
                "target": target
            },
            result
        )

        return result

    def request_file_confirmation(self, file_path):

        filename = Path(file_path).name

        message = f"I found {filename}. Would you like me to open it?"

        print("\n" + message)
        speak(message)

        response = input(
            "\nType YES to approve or NO to cancel: "
        ).strip().lower()

        return response in ["yes", "y"]

    def execute_open_file(self, file_path):

        if not self.request_file_confirmation(file_path):
            speak("Opening cancelled.")
            return "Opening cancelled by user."

        speak("Opening the file.")

        result = open_file(file_path)

        self.record_result(
            {
                "action": "open_file",
                "target": file_path
            },
            result
        )

        return result

    def execute_analyze_screen(self, target=""):

        speak("Analyzing the active window.")

        uia_result = get_active_window_info()
        ocr_result = read_screen()

        screen_context = {
            "uia": uia_result,
            "ocr": ocr_result
        }

        self.record_result(
            {
                "action": "analyze_screen",
                "target": target
            },
            screen_context
        )

        print("\n========== SCREEN ANALYSIS ==========")

        if uia_result.get("success"):
            print("Application:", uia_result.get("application"))
            print("Window:", uia_result.get("window_title"))

            print("\nVisible UI Elements:")

            for element in uia_result.get("visible_elements", []):
                print("-", element.get("name"))

        else:
            print("UI Automation failed:", uia_result.get("error"))

        if ocr_result.get("success"):
            print("\n========== OCR TEXT ==========")
            print(ocr_result.get("screen_text", ""))

        else:
            print("OCR failed:", ocr_result.get("error"))

        return screen_context
    def execute_answer_question(self, question):

        if not self.current_document:

            message = "No document has been selected."
            speak(message)

            result = {
                "success": False,
                "answer": message
            }

            self.record_result(
                {
                    "action": "answer_question",
                    "target": question
                },
                result
            )

            return result

        speak("Answering your question using the selected document.")

        result = answer_document_question(
            self.current_document,
            question
        )

        print("\n===== DOCUMENT ANSWER =====")
        print(result.get("answer", result))

        self.record_result(
            {
                "action": "answer_question",
                "target": question
            },
            result
        )

        if result.get("success"):
            speak(result.get("answer", "I have finished answering."))
        else:
            speak("I couldn't answer that question.")

        return result
    def run_workflow(self):

        if not self.validate_plan():
            print("Invalid workflow plan.")
            speak("The workflow plan is invalid.")
            return False

        speak("Starting workflow.")

        while True:

            step = self.get_next_step()

            if step is None:
                break

            action = step.get("action")
            target = step.get("target", "")

            print(f"\nExecuting action: {action}")
            print(f"Target: {target}")

            if action == "find_file":

                result = self.execute_find_file(target)

                print("\nSearch Results:")
                print(result)

                if result.get("success") and result.get("results"):

                    best_match = result["results"][0]

                    file_path = best_match["path"]
                    self.current_document = file_path

                    print("\nBest match:", best_match["name"])

                    open_result = self.execute_open_file(file_path)

                    print("\nOpen Result:")
                    print(open_result)

            elif action == "analyze_screen":

                result = self.execute_analyze_screen(target)

            elif action == "answer_question":

                result = self.execute_answer_question(target)

            elif action == "open_folder":

                print("Open folder step detected.")
                print("This action will be implemented next.")

            else:

                print("Unknown action:", action)

        speak("Workflow completed.")

        return self.results    