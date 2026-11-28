from planner.llm import ask_llm

commands = [
    "Go to Downloads",
    "Navigate to Desktop",
    "Open my physics assignment PDF",
    "Find my resume",
    "Where is my project saved?",
    "What is gradient descent?",
    "Summarize this document",
    "Read my notes",
    "Open the Pictures directory",
    "Hello"
]

for command in commands:
    result = ask_llm(command)

    print(f"Command: {command}")
    print(f"Intent: {result.get('intent')}")
    print(f"Target: {result.get('target')}")
    print("-" * 50)