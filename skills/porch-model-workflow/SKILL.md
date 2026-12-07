---
name: porch-model-workflow
description: Run the Porch workflow when asked to have GPT-6.2 Sol plan, Gemini 4 Hydrogen review, and Grok 4.7 implement a project change, all at High effort.
---

# Porch Model Workflow

Use the target project's directory and give the runner the original task and any known verification commands. Use `--task-file` for longer briefs. Resolve the script path from this installed Skill.

```bash
python3 /path/to/porch-model-workflow/scripts/run_workflow.py \
  --workdir /path/to/project \
  --test 'python3 -m unittest' \
  -- 'Implement the requested change and preserve existing behavior.'
```

The runner uses the local Porch CLI and the three clients' existing sign-ins. Use `--porch /path/to/scripts/porch` if Porch is installed outside `PATH`. Add `--confirm-plan` when the user wants to approve the plan before implementation.

Check `run.json` in the printed run directory and inspect the resulting diff. A blocked or malformed review stops before Grok runs. An execution or test failure may leave local edits. Inspect the changes and logs before starting another run.
