# The moat: human authorization as an enforced, immutable contract

## The problem

"A human approved this" is one of the most-claimed and least-evidenced statements in software. Approvals get buried in chat, rationales are reconstructed after an incident, the same person who acts also "reviews," and the record — if any — can be edited. When a regulator, auditor, or post-incident review asks "who authorized this, in their own words, and who checked it?", most systems cannot answer.

## The structural advantage

`signoff-ledger` makes human authorization a **typed, validated, append-only contract** at the point of action:

- **Verbatim, not paraphrase.** The authorizer's exact words are captured in `verbatim_response`, and `validate_entry(enforce_quality=True)` rejects the non-answers (`""`, `"ok"`, a row of dashes) that make an "approval" worthless.
- **Maker ≠ checker.** Every entry names who produced it and leaves a `checker` slot that `mark_validated()` fills later — separation of duties as data.
- **Append-only by construction.** The ledger writer only appends; there is no overwrite/delete path, so the trail can't be quietly rewritten.
- **Policy as data.** `SignoffPolicy` declares *which* transitions are gated, so "what needs a human" is explicit, reviewable, and versionable — not scattered through `if` statements.

## Why it is hard to retrofit

Authorization that wasn't captured verbatim can't be recovered, and a mutable log can't be made trustworthy after the fact. Teams that bolt this on post-incident end up with partial coverage and a credibility gap. Adopting it as a primitive means every gated action is born with a defensible, immutable authorization record — and the cost is a ~250-line, zero-dependency library.

## Where it pays off most

Anywhere a machine proposes and a human must dispose: production deploys, money movement, data release/erasure, model promotion, irreversible state transitions. It is the natural partner of a "never-auto-act" guard (which *blocks* the action until a sign-off exists) — this library is what the sign-off *is*.
