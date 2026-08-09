# Interactive Q&A Mode

**Purpose**: Defines the default interaction pattern for all AI-DLC question files — Requirements Analysis, User Stories (planning), Application Design, Units Generation, NFR Requirements, and any other stage that generates a `*-questions.md` / `*-plan.md` file with `[Answer]:` tags per `question-format-guide.md`.

## Default: Interactive, One Question at a Time

**MANDATORY default**: Present each question from the question file interactively, one at a time, using the AI assistant's structured-choice tool (e.g. AskUserQuestion). Do not wait for the user to hand-edit `[Answer]:` tags in the file themselves.

Sequence per question:
1. Ask the single question via the interactive tool, using the file's lettered options as the tool's choice options (preserve their exact wording and order), plus the tool's own "Other"/custom-response affordance for the mandatory custom option.
2. On receiving the answer, immediately write it back into the question file's corresponding `[Answer]:` tag (the letter, or the free-text "Other" response) via a file edit — the question file remains the durable, resumable record of both the questions and the answers, unchanged from `question-format-guide.md`.
3. Move to the next unanswered question in the file, one at a time — do not batch multiple unrelated questions into a single interactive prompt unless the tool itself supports multiple questions in one call and they are closely related.
4. After the last question, proceed exactly as the current stage's rule file already directs (ambiguity detection, follow-up questions, approval gates, etc.) — this rule only changes how an answer is collected, not what happens with it afterward.

## Fallback

If no interactive structured-choice tool is available in the current environment, fall back to the file-based flow described in `question-format-guide.md`: present the question file, tell the user to fill in `[Answer]:` tags directly, and wait for their confirmation.

## Rationale

Filling in `[Answer]:` tags by hand in a markdown file is slower and more error-prone (typos in the letter, skipped questions, losing track of which file is "live") than answering through a structured one-at-a-time prompt. The question file itself still exists and still serves as the audit trail — this rule only changes *how* an answer gets into it, not whether the file exists or what it contains once complete.

## Scope

Applies to every AI-DLC stage that creates a question file with `[Answer]:` tags, at any depth level, in any phase (INCEPTION or CONSTRUCTION).
