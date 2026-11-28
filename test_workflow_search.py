from workflow.executor import WorkflowExecutor

plan = {
    "success": True,
    "steps": [
        {
            "action": "find_file",
            "target": "requirements"
        }
    ]
}

executor = WorkflowExecutor(plan)

if executor.validate_plan():

    result = executor.execute_find_file("requirements")

    print("\n===== WORKFLOW SEARCH TEST =====")
    print(result)

else:
    print("Invalid workflow plan.")