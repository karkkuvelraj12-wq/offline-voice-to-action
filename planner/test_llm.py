from planner.llm import ask_llm, analyze_screen

print("\n===== TEST 1: COMMAND PLANNER =====")

command = "Open my Documents folder"

plan = ask_llm(command)
print(plan)


print("\n===== TEST 2: SCREEN ANALYSIS =====")

sample_text = """
PHYSICS LAB REPORT
Experiment: Newton's Second Law
Mass: 2 kg
Acceleration: 5 m/s^2
Force: 10 N
"""

result = analyze_screen(sample_text)
print(result)