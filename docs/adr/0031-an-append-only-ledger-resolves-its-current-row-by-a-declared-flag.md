# 31. An append-only ledger resolves its current row by a declared flag

- **Status:** Proposed — the first of three records absorbing the artifact-provenance features
  evaluated as a separate `provkit` package and declined. That evaluation ran the five-check
  package test and failed two of them: the surface co-evolves with runprov, which makes it a
  distributed monolith rather than an independent package, and the surface is thin. runprov
  already records *runs*; these three records extend provenance to the *artifact*. Specifies the
  ledger primitive alone. Identity and sealing are ADR-0032; acceptance is ADR-0033, which writes
  its rows through this one.
- **Applies to:** `runprov/sinks.py`, `runprov/chain.py`
- **Note:** both files are read and built upon by this record and neither is changed by it.
  `runprov/register.py` does not exist yet, and the commit that accepts this record names it
  above. Declared while still proposed on the ADR-0020 and ADR-0023 precedent, so that the
  two-way agreement between a module's docstring and this field forces the status flip on the
  day the module lands rather than a release later.
- **Renumbered:** from 0028 on 2026-12-01, before anything cited it. `ADR-028` is a DIFFERENT,
  legacy record from the monorepo this package was extracted from, carried in `runprov/*.py`;
  this index's own README names it among the numbers whose files are not in this repository.
  The four-digit guard regex cannot see a three-digit citation, so the two series pass each
  other silently. Taylor ruled the renumbering rather than documenting the collision.

## Context

A consumer pipeline acquires artifacts from outside itself — a download, a tool run, a manual
deposit — and needs to answer *where did these bytes come from* months later. runprov records
what a run read and wrote; it records nothing about an artifact that arrived before any run.

The consumer that motivated this built the ledger locally and paid for three mistakes in it. Each
is a requirement below, and each is stated as a rule rather than as a fix.

### The failure this exists to prevent

A row supersedes an earlier row for the same artifact. The reader resolves *current* by taking the
last row in the file. That is correct exactly as long as nothing ever appends out of order — and
the first time something does, the reader returns the superseded row, silently, with no error and
no sign that the answer moved. A ledger that is wrong only under a condition nobody checks is
worse than no ledger, because its answer is believed.

## Decision

**R-1.** **The ledger is append-only.** A row is never rewritten and never removed. The writer is
`sinks.JsonlSink`, so ADR-0005's whole-or-nothing guarantee applies to a ledger row exactly as it
applies to a run record, and no second append implementation exists to drift from it.

**R-2.** **`current` is resolved by a flag declared on the row, never by position in the file.**
Last-row-wins is correct only by luck of append order. The flag is the consumer's to set; this
record forbids inferring it.

**R-3.** **Exactly one row per key may be current, and more than one raises.** Two current rows
are a contradiction in the data, not a choice between them, and a resolver that picks one is a
resolver that hides the defect it found.

**R-4.** **The absence of a declared row for a key is an error, never a blank.** A lookup miss
raises; it does not return `None`, an empty string, or a row with empty fields. An unrecorded
provenance that reads as a recorded empty one is the shape this whole package exists against.

**R-5.** **A small set of field names is reserved, and the rule is about aliases rather than
vocabulary.** `key`, `current` and `origin` are reserved because this module resolves on them.
A row carrying a declared *alias* of a reserved name is refused, and the alias table is data with
one entry: `url` is an alias of `origin`. The brief that asked for this stated the rule as a
preference — *the source column is `origin`, never `url`* — and a preference cannot be enforced
without putting a domain opinion in a mechanism package. Stated as alias collision it is
mechanism, and a second near-synonym is a row in the table rather than a new rule.

**R-6.** **runprov never decides which bytes are current.** It resolves the consumer's flag and
holds no opinion about what the flag means.

**R-7.** **Every field that is not reserved belongs to the consumer and is stored unexamined.**
No domain column is known to this package, validated by it, or required by it.

**R-8.** **The ledger is a JSONL file, so `chain` covers it unchanged.** Tamper evidence over a
ledger is not a second mechanism; ADR-0016's chain reads any append-only JSONL this package
writes, and a ledger that needed its own would be the same decision taken twice.

**R-9.** **The surface is reached as `runprov.register` and nothing is added to
`runprov.__all__`.** The package promise is 18 names and has shrunk twice, from 27 and then from
22, each withdrawal with a written reason. `chain`, `verify`, `policy`, `pkgset` and `env` are all
reached by module path and none of them is promised at top level. Measured: a module surface adds
zero lines to `docs/public-surface.txt`, which tracks promised top-level names only.

## Consequences

A consumer migrating to this imports `runprov.register` and keeps its own columns. Nothing it
holds today needs renaming except a `url` column, which R-5 refuses by name rather than letting it
pass and mean something slightly different from what the reader of a second consumer assumes.

The one-current invariant is enforced at *read* time, not at append time. Appending a second
current row is permitted and resolving it raises, because the alternative is to read the whole
ledger on every append — which makes an append O(ledger) and is the kind of cost that gets a
provenance call deleted from a loop.

## Alternatives

**Last-row-wins, with the order guaranteed by the writer.** Rejected: the guarantee cannot be
checked by a reader, so every reader must trust a property it cannot verify, which is the shape
ADR-0016 exists to refuse one level up.

**A `superseded_by` pointer instead of a current flag.** Rejected for now rather than on its
merits: it answers the same question and costs a second traversal, and the consumer that will
adopt this already writes a flag. Worth revisiting if a second consumer arrives wanting history
walks more than current lookups.

**Resolving current from the chain's position.** Rejected: it couples two independent mechanisms,
and a re-chained ledger would change its own answers.
