# 33. A baseline records a decision, and a rise is itself an acceptance

- **Status:** Proposed — the third of three records absorbing the artifact-provenance features
  evaluated as a separate `provkit` package and declined; ADR-0031 states that evaluation. This is
  the one with no prior art in this package: nothing here records a human decision today. Writes
  its rows through ADR-0031 and compares quantities ADR-0032 may supply.
- **Note:** this record declares no `Applies to:` field, because every file it would govern is one
  the accepting commit creates. ADR-0021 is the precedent for a proposed record that declares
  nothing. The cost is stated rather than hidden: the two-way agreement that forces a status flip
  on the day the code lands cannot reach a record with no field, so this one is the likeliest of
  the three to be left proposed through the release that ships it, which is the hole ADR-0017 fell
  through. Accepting it must therefore name its targets in the same commit.
- **Renumbered:** from 0030 on 2026-12-01, for contiguity with its two siblings rather than for
  a collision of its own; no legacy `ADR-030` is cited anywhere in either repository.

## Context

A project sets itself a bar and then drifts across it. The measured quantity rises, the check
reddens, and the pressure in the moment is to absorb the new number — which converts a bar into a
record of wherever the project last happened to be.

`policy.py` checks rules a project set for itself against the history it already wrote, and that is
a different question: it asks whether the runs that happened met the rules, not whether a person
agreed to a new state. Nothing in this package records a decision a human made.

### The failure this exists to prevent

A baseline is raised to match a rise, by whoever was holding the red check, with no name and no
reason attached. Six months later the number is the baseline and nothing anywhere says a decision
was taken, so the only reading available to a later reader is that the bar was always there.

## Decision

**R-1.** **A baseline carries `by` and `why`, and one that carries neither is refused.** A
baseline without them is a number, and a number cannot say whether it was chosen or inherited.

**R-2.** **A rise is reported and never absorbed.** Accepting a rise writes a new acceptance that
names the one it replaces, so the sequence of decisions is readable. Absorbing a rise silently is
the failure above, and it is the default behaviour of every ratchet that stores only its current
value.

**R-3.** **An exclusion is asserted by membership, never by count and never by non-emptiness.**
A check reading *three things are excluded* passes when the three are the wrong three, and one
reading *the exclusion set is not empty* passes when it holds anything at all. Both have shipped
here, which is why this is a requirement and not advice.

**R-4.** **An acceptance is a row in the register.** It is therefore append-only by ADR-0031 R-1
and tamper-evident by ADR-0031 R-8, with no storage mechanism of its own.

**R-5.** **runprov holds no opinion about what the quantity is.** The consumer supplies the
subject of the comparison and its direction. A package that knew which quantities may rise would
be holding a domain opinion, which ADR-0031 R-7 forbids one module over.

**R-6.** **A baseline that cannot be read is unresolved, and never a pass.** A missing, truncated
or unparseable baseline reports that it could not be read. Silence reads as a pass to every later
reader, and a ratchet whose unreadable state is green is a ratchet that disappears on the first
corrupt file.

**R-7.** **The surface is reached as `runprov.accept` and nothing is added to `runprov.__all__`**,
for the reason ADR-0031 R-9 states and measures.

**R-8.** **An exclusion names its subject, and an exclusion whose subject no longer resolves is
reported and RETIRED.** Retirement appends a row; it never deletes history and it never leaves the
exclusion carried silently. This is the rule this project already holds about guards — *an
exemption whose subject is never asserted silently starts covering nothing, or everything* — and
`SPEC-SEAL-AND-SIGNATURE-2026-10-20.md` R-D3 is its other instance: a declaration whose file is
deleted is reported and retired from the far end, *"not an error"*.

**THE HISTORY GROWS AND THE LIVE SET DOES NOT, and conflating the two is what makes a growing
exemption list look like a design choice.** The sequence of decisions is append-only under
ADR-0031 R-1 and must grow — who raised a bar and why is the whole point. The LIVE exclusion set
is not that sequence: it is what the sequence resolves to under ADR-0031 R-2's current flag, so a
retirement is a new current row and costs one append. An earlier version of this record's
Consequences said the register *"grows without bound, by design"* without drawing that line, which
reads as licence for an exclusion nobody can ever remove.

**THE CONTROL THIS REQUIREMENT OWES, AND IT CANNOT BE WRITTEN YET.** Acceptance of this record
must land a check demonstrated RED against a register holding an exclusion whose subject is gone.
There is no `runprov/accept.py`, so that control has nothing to run against today, and a test
skipped until the module exists is a test that executes nowhere — this project has measured that
a skip guard firing everywhere is worse than an absent one. **So the control is a condition of
ACCEPTANCE, named here rather than deferred to memory.**

## Consequences

The acceptance HISTORY grows without bound, by design: the point is the sequence of decisions, and
a store that keeps only the current baseline cannot answer who raised it or why. `prune` removes
in-flight markers and does not touch records, so nothing existing will reclaim them. **The live
exclusion set does NOT grow without bound** — R-8 retires an exclusion whose subject is gone, by
appending a row rather than by deleting one. This paragraph said *"the acceptance record grows
without bound"* until 2026-12-01, which did not distinguish the two and read as licence for an
exclusion nobody could remove.

R-2 makes the ordinary case cost a write. A project that accepts a rise does so deliberately and
once, so the cost falls where the decision is taken rather than on every check.

## Alternatives

**A baseline file the project edits by hand.** Rejected: it is what this replaces. The edit is
invisible in anything but a diff, carries no reason, and the person who made it is recoverable
only from version control, which is not where a reader of the provenance looks.

**Deriving the acceptance from the commit that changed the baseline.** Rejected: it makes the
decision's record a property of the version-control history, which `export`, the sdist and an
installed artifact do not carry. ADR-0006's argument — an artifact answers for itself — applies to
a decision too.

**Refusing a rise outright, with no acceptance path.** Rejected: a check that cannot be accepted
is a check that gets deleted, and this project has measured that outcome in its own instruments.
