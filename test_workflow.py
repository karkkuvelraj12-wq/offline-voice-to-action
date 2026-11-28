from workflow.orchestrator import create_workflow


command = (
    "Find my Physics lab report, "
    "read it, and summarize the experiment."
)

result = create_workflow(command)

print("\n========== WORKFLOW PLAN ==========")

print("Success:", result["success"])
print("Goal:", result["goal"])

for index, step in enumerate(result["steps"], 1):

    print(f"\nStep {index}")
    print("Action:", step["action"])
    print("Target:", step["target"])