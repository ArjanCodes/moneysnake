---
name: file-issue
description: Write and file GitHub issues, either one issue or a parent split into tracer-bullet sub-issues with blockers linked. Use when the user asks to file, open, create, or plan an issue, or to break a plan, spec, or feature into issues.
---

# File an issue

A small change is one issue. A big feature is a parent issue plus one sub-issue per tracer bullet.

## 1. Read first

Read the source: the conversation, or the full body and comments of a linked issue or spec. Look at the code it touches, and use the project's own domain words in titles. Look for a prefactor that makes the change easy ("make the change easy, then make the easy change").

## 2. Slice

- A tracer bullet cuts a narrow but complete path through every layer (schema, API, UI, tests). Never one horizontal layer on its own.
- Each slice is demoable or verifiable on its own and fits one fresh context.
- A prefactor goes first, as its own sub-issue.
- Give each slice only the blockers that truly gate it, so independent slices can run in parallel.

A wide refactor (one mechanical change that breaks many call sites, so no slice can land green) uses expand-contract instead:
1. Expand: add the new form beside the old, so nothing breaks.
2. Migrate in batches sized by blast radius (per package or folder), each blocked by the expand and green on its own.
3. Contract: remove the old form, blocked by every batch.

## 3. Check the breakdown

Show a numbered list (title, blocked by, what it delivers) and ask: is the size right, are the blockers real, should any slice merge or split? Change it until the user gives a go. Create nothing before that.

## 4. File

- Write each body with [issue-template.md](issue-template.md): behavior from the user's view, not a list of changes per layer. Then `gh issue create --title <title> --body-file body.md`.
- Create in dependency order, blockers first, and link: `gh issue create --parent <n> --blocked-by <n>`. Fix links with `gh issue edit --parent / --add-blocked-by / --add-sub-issue`. When the source was an existing issue, file the slices as its sub-issues and leave its body as it is.
- Reuse labels from `gh label list`: one type plus one `area:<part>` per moving part.
- No file paths or code snippets. They go stale. The exception is a snippet from a prototype that states a decision better than prose (a schema, a type, a state machine). Trim it to the decision and say it came from a prototype.
