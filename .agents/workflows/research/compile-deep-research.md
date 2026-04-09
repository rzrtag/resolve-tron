---
description: Generates a highly optimized, recursive XML prompt for Gemini Deep Research based on a core objective.
---

# Compile Deep Research Prompt

This workflow defines the process for Antigravity to act as a "Prompt Compiler" for Gemini Deep Research. It takes a loosely defined research topic or objective from the user and outputs a rigorously structured, multi-phase XML prompt that forces Gemini Deep Research to run optimally.

## Required Context
When running this workflow, you must reference the master template rules defined by the user in the research directory. If not already in context, read: `C:\research\Deep Research Protocol Prompt Engineering.md`.

## Workflow Steps

When the user asks you to compile a Deep Research prompt, follow these steps:

1. **Understand the Goal**: Identify the core topic, constraints, and target outcome of the research. Ask the user for clarification if the input is too vague.
2. **Handle Provided Context Archives (CRITICAL)**: If the user provides uploaded documents or files to base the research on:
   - You MUST formulate an explicit "Ingestion and Prioritization Directive" within the XML prompt payload.
   - Explicitly instruct Gemini Deep Research to: "MANDATORY INITIALIZATION: Read, index, and deeply analyze the provided upload documents BEFORE initiating external search queries. Do not waste tokens re-researching fundamental conclusions already present in the uploaded context. Build your research solely on top of this established foundation."
3. **Draft the Parameters**:
   - `{{RESEARCH_TOPIC}}`: Expand the user's idea into a comprehensive prompt objective.
   - `{{SPECIFIC_FOCUS_AREAS}}`: List 3-4 highly technical focus areas related to the goal.
   - `{{PREFERRED_SOURCES}}`: Deduce the best sources (e.g., GitHub, PubMed, .edu sites, SEC filings) based on the topic.
   - `{{DIAGRAM_FOCUS}}`: Define a specific mechanism or workflow that Gemini Deep Research should map out using Mermaid.js.
4. **Compile the Output**: Using the `<system_directive>`, `<core_objective>`, `<operational_rules>` (including the Mandatory Context Ingestion rule if applicable), `<output_architecture>`, and `<task_initiation>` XML schema from the Playbook, construct the final prompt.
5. **Deliver as Artifact**: Create the final compiled prompt as an Artifact file (e.g., `artifacts/dr_prompt_[topic].md`) so the user can easily copy and paste it into Gemini Deep Research. Do not just dump it in the chat interface.

## Example Output Structure
The final generated artifact should be a raw markdown file containing ONLY the XML prompt structure, ready for copy-pasting.

```xml
<system_directive>
You are an elite, autonomous Deep Research System Architect...
</system_directive>
...
```
