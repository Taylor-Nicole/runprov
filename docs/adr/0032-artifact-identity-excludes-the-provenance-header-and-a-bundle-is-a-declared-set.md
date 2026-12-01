# 32. Artifact identity excludes the provenance header, and a bundle is a declared set

- **Status:** Proposed — the second of three records absorbing the artifact-provenance features
  evaluated as a separate `provkit` package and declined; ADR-0031 states that evaluation. This
  one is the smallest of the three in new mechanism and the largest in what it makes promised:
  most of what it specifies is already built and private. Depends on ADR-0006 for the pin's
  self-sufficiency, ADR-0022 for a declined digest, and ADR-0031 for where a re-pin is recorded.
- **Applies to:** `runprov/hashing.py`, `runprov/verify.py`
- **Note:** `runprov/hashing.py` holds the constants and the ordering primitive unchanged, but
  `runprov/verify.py` MUST change: `_body_verdict` computes the body digest and discards it,
  returning only `bool | None`, so nothing in the package returns the quantity R-5 hashes. An
  earlier version of this line claimed neither file changes in substance; that was measured false
  on 2026-12-01 and it made the build look smaller than it is. R-1's *promoted rather than
  reimplemented* holds for the ALGORITHM and not for the surface. `runprov/seal.py` does not exist
  yet, and the commit that accepts this record names it above. Declared while still proposed for the reason ADR-0031's note gives.
- **Renumbered:** from 0029 on 2026-12-01, before anything cited it, and this is the record the
  renumbering was really for. `ADR-029` is a DIFFERENT, legacy series carried eleven times in
  `runprov/*.py` — including the docstring of `_tree_stream`, which reads *ADR-029 R9* and is
  the exact function R-6 below names. A reader resolving R-6 against that docstring would
  conflate two records at the one point where they touch.

## Context

A consumer needs to freeze a declared set of artifacts so the set can be reproduced, and needs the
freeze to survive provenance being re-stamped. Both halves already exist in this package, and
neither is reachable.

`verify._body_verdict` answers *does this artifact's body still hash to what its own pin says*,
streamed from `body_at`, the byte offset at which the pin block ends. It is private and reachable
only through `verify_artifact`. `hashing._tree_stream` hashes `name\0digest\0` per member in the
order a key function puts the names, and takes the pairs as an argument — so it is already generic
over a declared list and is not tied to the directory walk that is its only caller today.

### The failure this exists to prevent

A checker reports every artifact in a set as altered because the set was re-stamped with fresh
provenance. The bytes of the data never moved. A digest over the whole file — which is what
`sha256sum` computes and what a reader reaches for first — cannot distinguish the two, by
construction, because the provenance header is inside the file it describes.

## Decision

**R-1.** **Identity is the body digest: the raw SHA-256 of the bytes after the pin block.** The
function is the one `verify` already uses, promoted rather than reimplemented. A second
implementation of this quantity is a second answer to *has this artifact been altered*.

**R-2.** **Identity has three answers, and the third is the honest one for most files on disk.**
An artifact whose pin carries no `body` field, or carries the pending placeholder, answers *cannot
say* — never *altered*. Reporting those as altered would condemn every artifact this package wrote
before the field existed, and a pending placeholder means the writing run never published the
file.

**R-3.** **Re-stamping the provenance header does not move identity.** This is R-1 restated as the
property a test can plant against: rewrite the pin, assert the digest is unchanged.

**R-4.** **A bundle's membership is declared by the consumer and is never a directory walk.**
`describe` already hashes a directory as a tree, and a directory's membership is decided by the
filesystem — a file arriving beside the others joins the set silently. A bundle is a list someone
wrote down, and a member that is absent is a finding rather than a smaller set.

**R-5.** **The bundle digest is over member identities only.** The pin's own `sha256` and `bytes`
fields are ignored, because they describe the whole file including the header that R-1 excludes,
and folding them in would restore the defect R-3 forbids one level up.

**R-6.** **The bundle digest reuses `_tree_stream` and its ordering key, and introduces no second
canonical form.** The `name\0digest\0` framing, the NUL that makes it injective, and
`os.fsencode` for locale-stable ordering were each paid for once; ADR-0025's argument for one
implementation of a canonical form applies here unchanged.

**R-7.** **An idempotent re-write does not move the bundle digest.** Writing the same data again,
with a fresh header, yields the same bundle digest. This is R-3 and R-5 composed, and it is the
property a consumer actually depends on.

**R-8.** **A re-pin is recorded, with `by` and `why`, as a row in the register.** An intended
change leaves the tree dirty and there is otherwise no clean moment to re-pin, so the operation
exists; what it must not be is a silent file edit. ADR-0031 holds the row.

**R-9.** **A member that cannot answer for itself makes the bundle digest unresolved, never a
value.** This is R-2 carried into the bundle, and it is the requirement the originating brief did
not state. A member answering *cannot say* has no identity to hash, and the two available
shortcuts — hashing the whole file instead, or omitting the member — both produce a digest that
reads as a measurement over a set it does not describe. `unresolved` is a verdict.

**R-10.** **The surface is reached as `runprov.seal` and nothing is added to `runprov.__all__`**,
for the reason ADR-0031 R-9 states and measures.

## Consequences

Promoting `_body_verdict` makes a private three-valued answer a public one, and R-2 is what keeps
it three-valued. A bool-returning public function would be the same defect this record exists to
prevent, wearing a simpler signature.

`content_digest` stays what it is and is not the answer here. It asks *is this the same data* and
deliberately ignores a line-ending change; identity asks *has anyone touched this file*, where a
line-ending change is a touch. Both remain, and `hashing.py` already states why.

## Alternatives

**`sha256sum` over the whole artifact.** Rejected: it is a different quantity by construction, and
the difference is exactly the provenance this package writes.

**A bundle over a directory.** Rejected by R-4. It is cheaper and it answers a different question,
and the consumer that will adopt this needs the declared set.

**Storing the bundle's member identities in the bundle record.** Deferred rather than rejected: it
would let a reader see *which* member moved without re-reading every file, at the cost of a record
that can disagree with the files it describes. Worth a record of its own if a consumer asks.
