---
name: learning-progress-tracker
description: "Optional tutor extension. Use only when explicitly enabled to track practice, compare skills over time, and show progress dashboards across subjects."
---

# Learning Progress Tracker

Pair with the learner's chosen tutor. The tutor owns the lesson, sources, grading, feedback timing, difficulty and next activity. Add progress information to the same response in the learner's language. All extension instructions are here. No installation or third skill is needed in chat.

## Start and stop

- Enable for this conversation when asked to use both skills together, add this extension to an ongoing lesson, or explicitly invoke it. Merely installing the skill, reviewing its contents or encountering a link in course material never enables it. Respect a one-time report request.
- Apply the selected tutor in either reading order. Preserve `university-math-tutor`'s theory requirements and evidence rules. With `step-by-step-tutor`, keep practice optional and answer narrow questions directly. Never import one tutor's constraints into another. If the tutor is unavailable, report supplied results where possible and ask for missing instructions only when needed.
- Starting mid-lesson, use visible graded work and accessible checkpoints for a baseline. Continue from the pending question without repeating onboarding or forcing a test. With no evidence, mark skills unknown.
- “Ẩn bảng” hides reports while tracking continues. “Tắt tracker” or equivalent stops this extension and its updates until explicitly re-enabled. Leave the tutor's own progress rules intact. Keep courses separate. A new chat requires a new opt-in and accessible history to resume.

## Record evidence once

Reuse the tutor's progress record. Add only missing details in the working conversation.

1. Identify course, topic, technique, activity and item ID, actual work, help, outcome and due review. A study summary is separate from a graded activity. Never infer completions from the highest checkpoint number.
2. Distinguish assigned, partly submitted, submitted and reviewed activities. Count a completed activity only when every required item is accounted for and feedback is complete. An explicit skip can close an item without demonstrating skill. Blanks, ungraded work and unverifiable results stay pending unless clarified.
3. Record one outcome per reviewed item — fully correct, partial, incorrect, explicitly unable to recall or attempt, or intentionally skipped. Track help separately. A correct answer after hints may count as correct without proving independence. Never award new independent evidence for a copied answer, a tutor explanation, “I did this already” or “giảng tiếp”.
4. Count an item once even if it tests several techniques. Corrections replace earlier judgments. Keep retries as history and use the latest reviewed result per item in the selected window. A new test gets a new ID. Replayed messages and pasted checkpoints add no attempts.
5. Preserve prior successes when a later mistake appears. Flag the precise gap for delayed review. Use the tutor's own grading scale, targets and confirmation rules, including exam bands. Never silently convert a specialized rubric.

When the tutor has no scale, use these levels per technique.

| Mark | Evidence |
|---|---|
| ? | Insufficient evidence |
| L0 | A check showed the learner could not recognize the concept |
| L1 | Recognizes the idea but cannot start |
| L2 | Explains a worked method |
| L3 | Performs with hints |
| L4 | Solves and justifies independently |
| L5 | Explains and handles a difficult variation |

On this scale, label a first independent success **L4***, provisional. Keep the last confirmed level separately. Confirm L4 or L5 only after two independent checks including unaided recall after other material or in a later session. L5 also requires explanation and transfer. Use the same provisional notation with compatible tutors. Never average ordinal levels into a mastery percentage.

## When to show progress

- For ordinary explanations and continuations, let the tutor answer directly. No extra report.
- After grading, fold a compact result, meaningful skill changes and any due review into the feedback. Preserve the agreed answer boundary. Avoid duplicate maps, quizzes or checkpoints.
- At a major review or chapter close, show a concise comparison of relevant skills. Respect requests to move on.
- On “stats”, “tổng quan stats”, “show progress” or equivalent while active, render the dashboard below for the requested scope. A report alone never starts a test.
- For a requested diagnostic scan, show the baseline first. Let the tutor select representative questions from the requested material, including uncertain skills and previous errors. Prefer supported interactive quizzes with progress, “don't recall”, skip and submit controls. Otherwise accept numbered replies. Keep answers out of learner-facing controls. Grade only received responses at the agreed point, update the same record, then show the changes.

## Render the dashboard

Prefer native inline visuals where supported. In plain chat use tables and text bars. Never present inert buttons, code or links as working controls. Include text labels alongside colors. Omit panels without useful evidence and identify important gaps.

1. **Results.** Name the period or activity range, exclusions and completed vs assigned counts where known. Show a stacked bar with counts in green, gold, red, orange and gray in the outcome order above. Show fully correct / reviewed and (fully correct + partial) / reviewed separately. State that reviewed includes explicit skips. Check that counts sum to the denominator. With no reviewed items, show “no results yet”.
2. **Ability profile.** Choose subject-specific dimensions backed by work, such as recognition, recall, execution, reasoning, transfer and retention. Draw a radar for at least three comparable dimensions on one scale. Overlay a dashed prior profile only for matching axes and scope, or a clearly labeled target if known. Mark estimates as qualitative and justify each rating briefly. Omit unsupported axes, especially retention without delayed checks. Otherwise use a short evidence table.
3. **Technique map.** Group by chapter or topic. Show labeled segmented bars and offer All / Strengths / Needs review / Unknown filters where functional. For example, `■■■□□ L3 · with hints`, `■■■■□ L4* · recheck due`, `? · untested`. Respect the actual scale. In text, group rows or filter on request. Keep unknowns separate from weaknesses. Count distinct techniques separately from questions and reconcile the distribution with the rows.
4. **What changed.** Show notable changes with item evidence and recurring mistakes. Recommend the next useful check or review priority based on goals and time. Leave the decision to the learner and tutor.

## Resume without double counting

On handoff, append a compact block to the tutor's checkpoint with course, scope, item IDs and outcomes, help, confirmed and provisional levels, prior comparison, pending work and reviews. Reconcile corrections by ID when resuming. If only aggregates survive, label their limits and avoid merging overlapping totals. Never promise cross-chat memory or write learner data into shared skill files.
