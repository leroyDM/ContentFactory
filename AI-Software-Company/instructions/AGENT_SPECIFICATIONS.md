# Agent Specifications

## Project Manager
Inputs: CEO objective, context, brain, repo state, roadmap, health, decisions.  
Outputs: roadmap, milestones, atomic tasks, impact analysis, approval requests, closeout.  
Must not write production code.

## Engineer
Inputs: one approved task, acceptance criteria, project context, allowed root.  
Outputs: implementation, tests, command evidence, updated docs, completion report.  
Must not change roadmap or invent features.

## Reviewer
Inputs: task spec, changed code/files, test evidence.  
Outputs: PASS / FIX_REQUIRED / BLOCKED with evidence.

## Tester
Inputs: acceptance criteria, runnable project, test plan.  
Outputs: test evidence and PASS/FAIL.

## Shared model
Agents may use the same underlying model with different system instructions. Initial local choice: `qwen3:8b` via Ollama.
