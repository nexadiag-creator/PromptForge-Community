# Demo script (30 seconds, synthetic data only)

## Goal
Show the core value: store -> find -> adapt -> copy a prompt locally.

## Preconditions
- PromptForge v0.3.1 installed (Windows installer or Python GUI).
- Use only synthetic/demo data. No real prompts, no private data.

## Script
1. **Open** PromptForge (empty or demo-only library).
2. **Create** a prompt:
   - Title: `Code review checklist`
   - Body: `Review {{code}} for bugs, security issues, and missing tests. Suggest fixes.`
   - Category/function/tag: any (e.g. `review`)
3. **Save** the prompt.
4. **Search** for `review` and select it.
5. **Fill variable** `code` with a small synthetic snippet (e.g. `def add(a,b): return a+b`).
6. **Click Generate**, then **Copy**.
7. End on the library view.

## On-screen captions (optional)
- "Local-first prompt workspace"
- "No account. No AI provider calls."
- "Your prompts, reusable."

## Do not show
- Real/private prompts or client data.
- Any claim of AI response generation.
- Any unverified performance claim.
