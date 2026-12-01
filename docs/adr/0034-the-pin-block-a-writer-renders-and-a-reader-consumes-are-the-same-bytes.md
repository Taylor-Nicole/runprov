# 34. The pin block a writer renders and a reader consumes are the same bytes

- **Status:** Accepted — built 2026-12-01, the same day it was written, because its three
  requirements each needed a citing test and writing them is what proves the rule holds. Found
  while specifying `ADR-0032`'s artifact identity, and deliberately NOT recorded there: the subject
  is the pin FORMAT's extent, which outlives identity, the bundle and the seal. Depends on
  ADR-0006 for why the pin lives inside the artifact and ADR-0004 for what it declares.
- **Applies to:** `runprov/run.py`, `runprov/verify.py`
- **Note:** the rule was already written as a comment in `runprov/run.py`, beside the one field
  that obeys it — *"BEFORE THE INPUTS BLOCK, and that is not cosmetic"*. A comment beside one
  instance is not a rule about the class, and nothing could fire when the next field arrived.

## Context

`header()` renders the pin; `read_pins` reads it back and reports `body_at`, the byte offset the
artifact's data begins at. **Artifact identity is the digest of everything from that offset**, so
`body_at` is not a convenience — it decides what identity means.

The reader ends a pin block when a line does not carry the comment marker **or when it has seen
the declared number of entries**, whichever comes first:

```python
if pin["declared"] is not None and len(pin["entries"]) >= pin["declared"]:
    break
```

### Why that terminator cannot simply be loosened

**`header(comment="")` is a legal call.** With an empty marker every line of the data section
"starts with" the marker, so the marker test alone cannot end the block and the reader would walk
the whole file looking for entries it had already found. The entry count is the only terminator
available, and it is load-bearing for a real hazard rather than an accident of implementation.

### The failure this exists to prevent

A later author adds a pin field — a seal, a signature, a schema version — and appends it where the
rendering code ends, which is **after** the inputs block. The reader has already stopped. The
field reaches no reader, and worse, those bytes are now inside the body: **the artifact's identity
changes, and an artifact nobody touched reports ALTERED.** Measured 2026-12-01 by planting exactly
that: `body_at` 278 against a rendered header of 312 bytes with two inputs, and 295 against 329
with none. A pin field's position is permanent in every artifact written from the release that
introduces it.

## Decision

**R-1.** **For every pin `header()` renders, `read_pins`' `body_at` equals the rendered header's
length in bytes.** This is the property, and the two sides are derived from the two real
implementations rather than from any list of field names — so a line the writer emits and the
reader does not consume is red whatever that line is: a field, a second count, a blank, a trailing
note nobody classified. Measured across every combination of `body_digest` present or absent,
`allow_late_inputs` on or off, and inputs present or absent: equal in all of them, 244 to 461 bytes.

**R-2.** **Every field line precedes the inputs block.** This is the only implementation of R-1
available, for the reason the Context gives: the reader's terminator is the entry count, and that
terminator cannot be removed while `header(comment="")` is legal. The requirement is stated as well
as the property because R-1 says *what must hold* and gives a future author no hint of *where to
put the next field*.

**R-3.** **The reader stops at the declared entries, and that is a guarantee rather than an
oversight.** A marker-prefixed field line after the entries is not read, and `body_at` does not
move to include it. Anyone tempted to make the reader tolerant instead of keeping R-2 must change
this requirement first and answer the empty-marker hazard.

## Consequences

**The deadline this rule was written under dissolves.** It was flagged as *must land before a seal
is written into a pin*; with R-1 asserted, any future pin field is caught on arrival and nothing
depends on a person remembering. That is the difference between a rule and a mechanism, and it is
checkable today with no seal in existence.

**What R-1 does not cover, stated because silence reads as a pass.** It is about COMPLETENESS of
consumption, not correctness of parse: a field the reader consumes but misreads leaves `body_at`
correct. It says nothing about an artifact written by another tool, or a pin pushed past
`PIN_STARTS_WITHIN` and therefore not found at all.

## Alternatives

**A positional rule alone — "render new fields before the inputs block".** Rejected as
insufficient rather than wrong: it is R-2 without R-1, so nothing fires when it is broken. It
existed already, as a comment beside the single field that obeys it, and the next field would have
broken it silently.

**Making `read_pins` consume past the declared entries.** Rejected by R-3 and the empty-marker
hazard. It would also move `body_at` for artifacts already on disk, which moves their identity —
the defect this record exists to prevent, arriving through the repair.

**An explicit terminator line closing the pin block.** Rejected: it changes the header of every
artifact, and therefore every `body_at` and every identity in the existing corpus. A format change
that invalidates every artifact ever written is not available to fix a prospective hazard.

**Asserting the field SET round-trips rather than the byte extent.** Rejected deliberately. It
would need the reader's `_ENTRY`/`_COUNT`/`_NONE`/`_FIELD` precedence re-implemented in the test,
which is a second definition of one rule — and the byte extent already subsumes it for the property
R-1 states.
