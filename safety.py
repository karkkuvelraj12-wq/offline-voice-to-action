"""Safety rules to implement before enabling computer control.

- Never execute arbitrary shell commands from model output.
- Use an allow-list of typed actions.
- Require explicit confirmation for sending, deleting, purchasing, or sharing.
- Add an emergency stop hotkey and a maximum step count.
- Verify each action before continuing.
"""
