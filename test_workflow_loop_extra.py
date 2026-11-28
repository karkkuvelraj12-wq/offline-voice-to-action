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

result = executor.run_workflow()

print("\n===== FINAL WORKFLOW RESULTS =====")
print(result)
