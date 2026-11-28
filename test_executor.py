
from workflow.orchestrator import create_workflow
from workflow.executor import WorkflowExecutor


command = (
    "Find my Physics lab report, "
    "read it, and summarize the experiment."
)

plan = create_workflow(command)

executor = WorkflowExecutor(plan)

print("\n========== EXECUTOR TEST ==========")

if not executor.validate_plan():
    print("Invalid workflow plan.")
    exit()

print("Plan valid:", True)

step = executor.get_next_step()

if step and step["action"] == "find_file":

    print("\nExecuting file search...")
    print("Target:", step["target"])

    result = executor.execute_find_file(step["target"])

    print("\n========== SEARCH RESULT ==========")

    print(result)

else:
    print("First step was not file search.")
print("\n========== SCREEN ANALYSIS TEST ==========")

screen_result = executor.execute_analyze_screen("Current screen")

print("\nAnalysis method completed.")