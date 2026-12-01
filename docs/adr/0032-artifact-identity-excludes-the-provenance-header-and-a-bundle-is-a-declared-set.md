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
only through `verify_artifact`. `hashing._tree_stream` — which R-6 considered and does NOT use —
hashes `name\0digest\0` per member in the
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

**A BUNDLE IS A FIXITY CLAIM AND NEVER A COMPLETENESS CLAIM**, and that sentence is what keeps
this requirement from reading as a contradiction of the one beside it.
`SPEC-SEAL-AND-SIGNATURE-2026-10-20.md` R-D1 forbids declaring a file list — *"never a file
list"* — where this requires one. Both are right, because they answer opposite questions and
guard opposite failures: **discovery needs a walk** and omission is its failure, so R-D1
quantifies over the filesystem; **fixity needs an enumeration** and silent accretion is its
failure, so a bundle is a list. R-D1's own side 1 is `git ls-files`, which is a list produced by
a walk, so what it forbids is a HAND-WRITTEN one.

**The boundary is the deleted member, and the two rules dispose of it oppositely.** R-D3 reports
a declared-but-absent file and retires the declaration, *"not an error"*; R-4 above calls an
absent member a finding. That is legitimate **only because the two lists are different lists** —
one is the set a project must cover, the other is the set someone froze — and a reader who takes
either rule for the general case will apply it to the wrong question.

**R-5.** **The bundle digest is over member identities only.** The pin's own `sha256` and `bytes`
fields are ignored, because they describe the whole file including the header that R-1 excludes,
and folding them in would restore the defect R-3 forbids one level up.

**R-6.** **The bundle digest is the SHA-256 of a canonical manifest text, and it does NOT reuse
`_tree_stream`.** The text is LF-separated with a trailing newline:

```
runprov.seal.bundle.v1
<name><TAB><identity><TAB><body-offset>   # one line per member, sorted by the LINE's bytes in C order
```

**The first line is a domain separator, which is ADR-0025 R-1's rule and the reason this cannot be
`_tree_stream`.** That function emits `name\0digest\0` repeated, with no room for a separator, and
its output is committed across the released corpus as `sha256_tree` — so adding one inside it moves
a value the cross-version corpus pins, and that corpus is the only check that sees a record-format
regression. An earlier version of this requirement promised to reuse the function *and* introduce no
second canonical form; those cannot both hold, and the promise was withdrawn on 2026-12-01 rather
than weakened.

**The ordering is plain C byte order over the whole line, NOT `_tree_stream`'s part-wise key.** That
key exists so two machines agree on an order neither of them publishes; a manifest publishes its
order, so there is nothing left to disagree about — and part-wise ordering is not reproducible with
`sort`, which R-11 requires. Measured: under C byte order `b.csv` precedes `b/c.csv`, because `.` is
`0x2E` and `/` is `0x2F`; under the part-wise key it does not. Both are correct answers to different
questions, which is why this requirement names the question.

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

**R-11.** **The bundle publishes the manifest it hashed, including each member's body offset, and a
reviewer who never installed this package can recompute every value in it.** This is R-A6 of
`SPEC-SEAL-AND-SIGNATURE-2026-10-20.md` applied to a bundle — *a seal whose body cannot be
reproduced by hand is a number, not a commitment* — and it is what satisfies that specification's
§3 filter, inherited from ADR-0016 R-12. **The offset is published rather than derived because a
reviewer cannot reliably derive it:** `read_pins` ends a pin block at the first line that does not
carry the comment marker, or — once the declared entries are complete — at the first marker line it
cannot classify, and an empty marker makes the question undecidable. Three recipes, each measured
on 2026-12-01 over a three-member bundle:

```
sha256sum bundle-manifest.txt                      # the bundle digest
tail -n +2 bundle-manifest.txt | LC_ALL=C sort -c  # the order was not rigged
tail -c +$((OFFSET+1)) <name> | sha256sum          # one member's identity
```

The first reproduced the Python value exactly, the second exited 0, the third agreed for all three
members including one in a subdirectory, an idempotent re-write left the bundle digest unmoved, and
one member's changed body moved it. A recipe that cannot fail would be worse than none.

**R-12.** **The identity in the manifest is the full 64 hex characters of the SHA-256, never the
pin's sixteen.** `PIN_DIGEST_CHARS` is a display compromise inside an artifact header, where the
digest competes for line width; a bundle digest is published to be cited and must carry full
collision resistance. The two are a different quantity that happens to be derived from the same
hash, which is the distinction `pkgset.py` already records about this constant in its own words. A
bundle digest published at the short width could not be widened later without every published value
changing, so this is settled here rather than at build time.

## Consequences

Promoting `_body_verdict` makes a private three-valued answer a public one, and R-2 is what keeps
it three-valued. A bool-returning public function would be the same defect this record exists to
prevent, wearing a simpler signature.

`content_digest` stays what it is and is not the answer here. It asks *is this the same data* and
deliberately ignores a line-ending change; identity asks *has anyone touched this file*, where a
line-ending change is a touch. Both remain, and `hashing.py` already states why.

**AND THE STANDARDS DECISION REACHES THIS RECORD, which it had not.** Taylor closed D-6 of
`SPEC-SEAL-AND-SIGNATURE-2026-10-20.md` — *emit the standards*, RO-Crate for the deposit bundle and
BagIt (RFC 8493) for the manifest — and that ruling was sent to the hand-off INVARIANTS and never
written there, so this record was drafted without it. **The manifest R-6 defines is deliberately NOT
BagIt-shaped, and the reason is the whole point of R-1.** A BagIt `manifest-sha256.txt` carries
WHOLE-FILE digests and is verified with `sha256sum -c`; identity is a BODY digest. A file that
looked like BagIt and carried body digests would make `sha256sum -c` report FAILED on every
unmodified artifact — a false alarm, which is worse than an unfamiliar format, and it is this
project's own measured lesson that a check which cries wolf teaches its audience to ignore it.

**So a deposit emits both, and they answer different questions.** `manifest-sha256.txt` answers
*did these exact bytes arrive*, is valid at the moment of deposit, and needs no explanation to
anyone. The bundle manifest answers *is this the same data, whatever the provenance headers now
say*, and survives a re-stamp that moves every whole-file digest. That is ADR-0024's rule a third
time: two questions, two digests, and collapsing them produces a value that answers neither.

## Alternatives

**`sha256sum` over the whole artifact.** Rejected: it is a different quantity by construction, and
the difference is exactly the provenance this package writes.

**A bundle over a directory.** Rejected by R-4. It is cheaper and it answers a different question,
and the consumer that will adopt this needs the declared set.

**Deriving the bundle digest at read time and storing nothing.** This is what the record said
before 2026-12-01 — the member identities were *"deferred rather than rejected"* — and R-11 now
requires the manifest to be published, which reverses it. The reason is R-A3 of the seal
specification, stated there about the seal and true here unchanged: **a value recomputed later is
not a commitment to anything.** The cost that deferral was protecting against is real — a published
manifest can disagree with the files it describes — but that disagreement is the finding, not a
defect in the design: it is precisely what R-11's third recipe detects.

**A BagIt-shaped manifest carrying body digests.** Rejected, and this is the sharpest of the three
because it is the one that looks right: `sha256sum -c` over it reports FAILED for every artifact
whose provenance was re-stamped and whose data never moved. Format compatibility without tool
compatibility is a trap, not interoperability.
