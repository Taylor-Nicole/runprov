# Changelog

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow
[semantic versioning](https://semver.org/), with the record-format promise in the README
taking precedence over the Python API while this is `0.x`.

Entries state what was **measured**, not what was improved. A fix with no number beside it
is a fix nobody checked.

## [Unreleased]

### Fixed — two enumerations that trailed their own code, both copied out of here into an article

`verify.py`'s module docstring enumerated **three** shapes reported `UNVERIFIABLE` where
`check_input` refuses **four**: the fourth is an input that cannot be read now, reaching the
`except (OSError, ValueError)` arm with the errno as its reason. Measured: `chmod 000` on a
digested input gives `UNVERIFIABLE ([Errno 13] Permission denied)` and exit **2**, which is none
of the three listed. **No behaviour changes** — the arm has a citing test (the FIFO case) and
`docs/public-surface.txt` is byte-identical; what was wrong was the sentence describing it.

**It is the second enumeration in that file to trail its code.** The module already records that
`ALTERED` was absent from `STATES` after being added, found by Audit B. So the test that covers
three of the four now names which three and points at the fourth, because `three` written without
`of four` is how the three were copied onward in the first place.

And ADR-0023's **R-14** grouped a **yanked** release with a deleted one as "no longer resolves".
PEP 592 exists so that a pin keeps working: a yanked file is excluded from version *selection*,
and an exact requirement still installs it. Measured twice by different routes — a local PEP 503
index carrying a yanked file beside a non-yanked sibling, where a bare name resolves past it (the
control) and `name==version` installs it with a warning; and pip's own source, where the install
path passes `allow_yanked=True` and a yanked link is rejected only when that is false. This package
renders exact versions, so nothing it produced was wrong — the rule's stated reason was, and a
manuscript inherited it as a false claim.

### Added — the pin block a writer renders and a reader consumes are the same bytes (ADR-0034)

`body_at` is where artifact identity starts, so a pin line the writer emits and the reader does
not consume does not merely go unread: those bytes join the body, and an artifact nobody edited
reports **ALTERED**. Measured by planting a field after the inputs block — `body_at` **278**
against a **312**-byte header with two inputs, **295** against **329** with none.

Three requirements, each with a citing test. The property is that `read_pins`' `body_at` equals
the rendered header's length in bytes, derived on both sides from the real renderer and the real
reader rather than from any list of field names — measured equal across all **8** shapes
`header()` can produce, **244** to **461** bytes. A field is therefore rendered before the inputs
block, and the reader's stop at the declared entry count is asserted as a guarantee: it exists
because `header(comment="")` is legal, and with an empty marker every line of the data section
starts with the marker.

**No behaviour changes and no promised name is added** — `docs/public-surface.txt` is
byte-identical. What changes is that the next pin field cannot be added in the one place that
would silently move every artifact's identity.


### Fixed — the decimal-versus-binary megabyte error is 4.9 %, not 4.8 %

`(2**20 - 10**6) / 10**6` is **4.8576**, which rounds to **4.9**; the other base,
`(2**20 - 10**6) / 2**20`, gives 4.6326. No rounding of either yields 4.8, so the figure was a
truncation and it was wrong in five live places at once: the comment in `resources.py`, ADR-0013's
two statements of it, and two sites in the test suite. Corrected in all five, and in the
manuscript that quotes ADR-0013 — the number lives in the decision record and the article cites
it, so moving one without the other would have desynchronised them.

**The `[0.4.0]` entry below still reads 4.8 % and is deliberately left alone.** Its copy ships
inside the released 0.4.0 sdist and wheel, so rewriting a released section would make this file
disagree with the artifact it describes. Disclosure here is the correction; the history stays as
published.

Found by a fresh reviewer auditing the article that quotes the figure, not by any check here —
nothing in this repository can tell a rounded number from a truncated one.

### Added — the build is verified reproducible, a property this project was selling unmeasured

`pyproject.toml` lists *reproducibility* among this project's keywords and the package's whole
subject is provenance, yet nothing checked that building the same tree twice produces the same
artifact. `ci.py build` now builds a second time into a temporary directory and refuses if any
artifact's bytes differ.

**It was already true when the check was written**, which is why it could go straight into the
default gate: both the wheel and the sdist were byte-identical across two independent builds. A
gate that is red the day it arrives is one people learn to scroll past; this one is green on
arrival and goes red only if the property is lost. It costs one rebuild — four seconds against a
gate that runs for four minutes — and that cheapness is the argument for checking every time
rather than only before a release, because a property verified only at release can rot between
releases and the rot is first met by whoever is trying to publish.

### Added — every deriving step declares what it READS, and the declaration is observed

`_TRACKED_WRITES` has declared what each step **writes** since this release. Nothing declared what
one **reads**, so nothing could answer *what must be regenerated when `docs/adr/` changes*, and
nothing noticed a step depending on a file nobody named.

`_DERIVED_INPUTS` now declares both the pure derivation and the paths it may read, and a guard
**verifies the declaration by observation rather than trusting it**: each derivation runs in a
fresh process under `sys.addaudithook` — the same primitive `runprov.watch` uses, and for the same
reason, since this package's subject is precisely the difference between what an author believed a
step read and what it actually read. **The tool is finally pointed at its own build.**

Both directions are asserted: an observed read under no declared prefix is refused by name, and a
declared prefix that nothing opens is refused as a declaration whose subject has gone. The module
is imported *before* the hook is installed, so reading its own source and imports does not count —
what is measured is what the derivation opens when it runs.

`surface` declares nothing, and that is a measurement rather than an omission: it introspects the
already-imported package in memory, so there is no file open at call time. The guard asserts that
an empty declaration means an empty observation and vice versa, so a later version that started
reading a file would go red.

## [0.10.0] — 2026-11-05

### Fixed — the audited-section rule refused the one state a release passes through

`tools/claims.py` audits only `CHANGELOG.md`'s `## [Unreleased]` section, and asserted that the
heading appears exactly once. The reason given was sound as far as it went: auditing nothing would
silently restore the whole-file exemption the section split replaced, and *"cannot determine" is
not "zero"*.

**It was half right, and the half it got wrong stops a release.** The release commit dates the
unreleased section and the fresh one is not added until the post-release commit, so between the
two there genuinely is no unreleased section — and auditing nothing is then the TRUTH rather than
an exemption. Found by cutting a release, not by reading the code.

The two cases are distinguishable without guessing: a release state has a **dated** newest
section, a renamed heading does not. Zero is accepted only when the newest section carries a
release date and refused otherwise, which keeps the original reason intact for the case it was
actually about. Validated in both directions — present once audits, absent-and-dated blanks,
absent-and-undated raises, a second heading still raises.

### Added — `ROADMAP.md`, the first document in this repository that is generated rather than written

A hand-written roadmap goes stale on the day its release ships, and this project has the evidence:
the audit repository's `ROADMAP-0.9.0.md` planned a version, that version shipped, and it stayed
on disk reading like a plan. A feature's state is already recorded in three places that are
updated as part of *doing* the work — a `Status:` line in its decision record, a dated section
here, and a tag — so a fourth copy is a fourth thing to forget rather than a summary of the other
three.

`python ci.py roadmap` rebuilds `ROADMAP.md` from exactly those three sources. There is no list to
maintain, because there is no list.

**The enforcement is a byte-for-byte comparison, which is the strongest binding in this
repository.** The claims registry binds a number in prose to a value somebody registered; this
binds every byte of the document to the derivation that produced it, and a guard refuses a
committed file that differs. That is also why `ROADMAP.md` is outside the claims population — a
figure in it cannot be unaccounted-for, because regenerating *is* what the file is, and auditing
it would ask whether somebody registered a number that a byte comparison already pins.

The file says what it cannot know, rather than implying a tidier picture than exists: it reports
what the records *claim*, it says how many records name the release that shipped them so
*accepted* is not misread as *released*, and a record it cannot parse is **named in the file**
rather than dropped — a roadmap that silently omits what it cannot read is how a roadmap comes to
look complete.

### Changed — the claims auditor now says what its population cannot see (a declared RULE move)

The population is *an audited line carrying a **digit***. A figure whose author happened to spell
it is outside that population entirely, and nothing said so — a reader of the residue count would
reasonably conclude the documents had been triaged.

Found the hard way, one repository over: a guard written specifically to refuse the sentence
*"roughly twelve narrow handlers"* keyed on `\d` and **accepted that exact sentence**, because it
contains no digit. The same rule was sitting in this auditor.

**The rule is not widened, and a measurement is the reason.** The excluded set — audited lines
carrying a spelled numeral and no digit — is of the same order as the whole population, and a hand
sample of it is overwhelmingly ordinary prose (*"two smaller limits"*, *"one definition"*, *"two
lines earlier"*). Widening would swamp the denominator with false positives and leave the residue
meaningless, which is a worse instrument than one with a stated edge.

So the edge is **reported** instead: `ci.py claims` now prints the excluded count and a sample on
every run. No figure for it is written here, deliberately — it moves whenever a document does, and
a number restated in prose is one the next edit makes false. The run prints the current one; an
instrument that shows what it excluded can be argued with, one that shows only what it found
cannot.

`CLAUDE.md` leaves the audited set in the same change, and for a reason that is not about the
number: every figure in it is a dated incident citation — *the graph lapsed for eleven days*, *the
same instruction on five consecutive turns* — true on the day written and history since, which is
the category error the audit repository's own HELD/HISTORICAL split exists to avoid. It is also
not a document a user receives, which is the line every other audited file sits on.

**The detection digest moves and no count does.** That is the two-digest design reporting
honestly: this change altered what the instrument claims to cover and made no figure look better,
so the ratchet refused to compare across it and the baseline was regenerated with the move
declared rather than slipped in beside work.

### Fixed — two promises of totality that were true of less than they said

**`chain.verify`'s promise was quoted one function down with its scope removed.** The docstring
said it never raises *for a missing or unreadable file*; `claimed_by` justified its
`except AttributeError` by citing that as *"promises it never raises"* — a promise about a FILE,
spent on a line that was read perfectly well and merely was not a JSON object. The arm is
load-bearing (deleting it makes `verify` raise on a one-line history of `[1,2,3]`, measured) and
the sentence holding it up was false, which is this project's most-repeated shape: a reason
written beside a guard is checked by nothing.

The repair is not a wider promise. *"Never raises for any input"* is a universal no corpus can
establish. `verify`'s docstring now states the two parts separately, because they are held by
different code — the file half by its own `except OSError`, the content half by the arms below
it — and a hostile corpus asserts the content half over JSON that is not an object, text that is
not JSON, binary, NULs, a line far longer than any record, and a translated terminator. The
docstring names the corpus and the corpus names its members, so a later reader sees the edge of
what was tried instead of inheriting a claim.

**Three renderers in `show` said "total" and had three different boundaries.** `_structure` named
a scope — values that arrived via `json.loads` — while `_q` and `_scalar` claimed totality
unconditionally, and all three looked like they rested on the same mechanism. They do not:
`default=str` is consulted for unserialisable VALUES and never for mapping KEYS, so
`json.dumps({(1, 2): "x"}, default=str)` raises `TypeError`, nested occurrences included; while
`_q` and `_scalar`'s final arm call `str()` first and so break instead on an object whose
`__str__` raises. One word covered two unrelated holes.

Each now names its own scope and its own boundary, and a guard asserts both halves: total over a
corpus derived from `json.loads` rather than hand-listed, and the named limits asserted to BE
limits — so a later change that makes them total goes red and asks for the docstring to be
updated, instead of leaving a pessimistic sentence standing over code that outgrew it. No
behaviour changed; the live sidecar path already normalises first and its call site already
catches `Exception`, because a view is never the reason a record is lost.

### Added — a gate's number describes the tree it ran over, and `ci.py` now refuses when that moved

Twice in one week this repository's working tree was edited while a check was running — once under
a `matrix-check` poll, once under a full gate. Neither run noticed. The second printed a coverage
figure and a pass count for a tree that no longer existed by the time they were read, which is
worse than a failure: a correct-looking number carrying a passing verdict over a subject that
changed underneath it.

`ci.py` now brackets every run with a digest of the tracked worktree — one `git ls-files` and one
batched `git hash-object --stdin-paths`, measured at a quarter of a second over 307 files, which
is why it can bracket **every** run rather than being a step somebody remembers to invoke.

**Which steps may legitimately move a tracked file was derived by reading them, not assumed, and
the answer is the opposite of the obvious one.** `surface` writes `docs/public-surface.txt` and
`claims-baseline` writes the baseline; both are tracked. `build` only clears `dist/` and `test`
only unlinks `.coverage-scale.json`, and neither of those is tracked — so the two steps that look
like writers are not, and one that does not look like a writer is. Every step carries an entry, a
step added without one is refused at import, and the guard asserts that each declared path is
still a file git tracks, because an exemption naming a vanished file covers nothing while reading
as though it covers something.

Outside a git repository the digest reports that it could not ask, rather than raising or
returning an empty mapping. `ci.py` is copied into a bare directory and run there by the
release-check tests on purpose, where `git ls-files` has nothing to answer about; raising took
those tests down, and an empty mapping would have been worse, because it compares equal to itself
and so reads as *nothing moved* for every later run in such a tree. The run says the question is
unresolved instead.

A re-run is not a mechanism. *"Do not edit the tree during a gate"* is an instruction that can be
forgotten silently, which is the shape this project has repeatedly measured as insufficient.

### Added — the connectivity gate: one walk, and every declared input accounted for

`impact.py` has stated this invariant in prose since it was written and nothing held it:

> *"CONNECTIVITY COMES FROM `_lineage`, NOT FROM A SECOND WALK. The digest rule … and the
> address rule both live there, nested. Rather than copy either, `_lineage` fills two
> out-parameters during the passes it already makes."*

**Why a second walk would be worse than a slow one.** The join is on the DIGEST, not the path.
Measured on a real 2,453-record history, the path join gave **3,271 ambiguous** edges and invented
producers; the digest join gives **0 ambiguous, by construction**. A second traversal that drifted
to the path rule would not fail — it would answer, with edges that were never there, and `impact`
is the command a reader uses to decide what is safe to overwrite.

So the first arm asserts **the call, not the callee.** The rule inside `_lineage` was already
tested; nothing held that `impact` is handed its output. The shared parameter names are derived as
the intersection of `_lineage`'s and `impact.walk`'s signatures, so a rename in either moves the
check with it. Demonstrated red by passing `dict(consumers)` instead of `consumers` — strict about
the expression on purpose, because the claim is *"rather than copy either"*.

The second arm closes a numerator that had no denominator: **`resolvable + ambiguous + orphan` must
equal the declared inputs the walk was given.** An orphan is not a failure — a corpus fetched
outside the history is legitimately one — but an input counted in NO bucket lowers `orphan` and
leaves `resolvable` alone, so the graph reads **more connected than it is**. That is the direction a
reader cannot detect: fewer unexplained artifacts than exist. Demonstrated red by removing the
orphan increment:

```
the history declares 2 input(s) and the walk accounts for 1
({'resolvable': 1, 'ambiguous': 0, 'orphan': 0})
```

`ambiguous == 0` is asserted even though it is zero by construction, because a count that can only
be zero is one nobody should trust without seeing it — and if it moves, the join key has drifted
back to the path. A per-bucket floor keeps the sum from being satisfied at zero by a walk that
classified nothing.

### Fixed — the one place every other never-raises promise discharges into could itself raise

`_report._write` decided whether to use the stream with `hasattr(stream, "write")`, outside every
handler. `hasattr` suppresses only `AttributeError`, so a stream whose `__getattr__` raises
anything else came straight back out. Measured, with both negative controls, because they are what
separate the defect from the design:

| stderr | before | after |
|---|---|---|
| normal (control) | emits | emits |
| lacking `.write` | degrades | degrades |
| `__getattr__` raises | **RAISED `RuntimeError`** | degrades |
| `None` | degrades | degrades |

So the defect is attribute **access**, not absence — a stream merely lacking `.write` was always
handled correctly, which is the state the surrounding code was written for.

**The cost of this one is not its own.** `_write` is this package's single stderr emission point,
and about twenty functions that promise never to raise send their failures through it — `_persist`,
`_persist_yaml`, `_begin_capture`, `_append_start`, `_mark_in_flight`, `Capture.start`,
`Capture.stop`, `prune.apply`. A break here converts every one of those degradations into the
abort it was written to prevent. Its two siblings already cover *cannot be written to* (ENOSPC) and
*cannot encode* (cp932); this is *cannot be asked*.

**The escaping above the guard stays outside it, deliberately.** The `UnicodeEncodeError` arm
writes `line`, so if the escaping were inside and raised, the fallback would write the UNESCAPED
string — reintroducing the `\r` and `\x1b` hole this function is the last defence for. A repair
that converts one failure into a quieter one is not a repair. It was probed for a break and none
was found.

### Fixed — marking a run in flight could be what ended it

`_mark_in_flight`'s docstring says *"NEVER RAISES, like everything else that describes a run
rather than doing the work"*, and its handler carries its own reason: `# guards-ok: provenance
must not be what ends the run`. The tuple was `except OSError`, so **the handler's stated purpose
was the property it failed to hold.**

It runs from `__enter__`, before anything else can speak for the run. `d.mkdir()` raises
`UnicodeEncodeError` for a history path the platform cannot encode and `ValueError` for a NUL in
it, neither an `OSError`. Nothing above it caught either. Measured through the public API:

```python
Project(run_log=root / "bad\ud800" / "runs.jsonl")
# -> UnicodeEncodeError from _mark_in_flight, raised through __enter__
```

**The `with` body never began, the step never ran, and no record was written at all** — the one
outcome this package exists to prevent. The history append beside it already degraded correctly,
so the record path was not the gap; the marker was, and it is the first thing a run does.

The handler is now broad. Measured after: all three cases complete **and the record is still
written**, so the degradation is confined to the marker, which is what degrading means here.

The guard asserts both halves, because a repair that swallowed the error and then lost the record
would satisfy *"does not raise"* while destroying the thing the raise was protecting.

This is the third place today where a guard's own written reason named the property it violated,
and the first where nothing above it caught the fall. Found by the census of the thirty-four
functions here that promise not to raise, which flagged this one UNTESTED and declined to call it
clean — the probe it asked for is what found the abort.

### Fixed — a promise not to raise was being spent as a premise one function down

`Capture.start`'s docstring reads *"Begin capturing. NEVER raises — a failure downgrades, then
gives up quietly."* It guarded the two statements that open the file with `except OSError`, which
left the sentence false: a path the platform cannot encode raises `UnicodeEncodeError` out of
`mkdir`, and a NUL in the name raises `ValueError` out of `open`. Measured through the public API
— `Run(terminal_log=<surrogate path>)` carried the raise out of `start()`, and one broad handler
in the caller was all that kept the run alive.

**`_start_fd`, immediately below it, had already been widened for exactly this, citing exactly
this docstring:** *"`start()` promises NEVER to raise, and a narrower tuple made that promise
false — (OSError, ValueError, AttributeError) let anything else through."* The repair was applied
to the callee and not to the caller, so the false sentence stood as the stated reason for the
neighbour's breadth. That is the recurring shape here: a rationale that cites a neighbour, where
the neighbour does not hold.

The handler is now `except Exception`, as its sibling already was, and the degradation is
unchanged — the error is recorded and a WARNING is printed, so a capture that did not happen
still says so.

What the new guard asserts is **the promise, not the exception type.** Which error a hostile name
produces is the platform's business: POSIX refuses a lone surrogate at `os.fsencode`, Windows
encodes it with `surrogatepass` and may refuse the name later as an `OSError`, and a filesystem
could accept it outright. So each case must either capture or degrade, and in neither case raise.
The NUL case is asserted to degrade specifically, because an embedded NUL is refused by the
filesystem call on every platform and is therefore the test's non-vacuity leg — without it,
*"nothing raised"* is also what a `start()` that does nothing at all would report.

Found by a census of the thirty-four functions in this package that promise not to raise. Five
raise on a type-valid input, and all five break on one of four input classes: a lone high
surrogate, a NUL byte, a non-`str` mapping key, and an object whose `__str__` raises. The other
four are not repaired here.

### Fixed — a verdict named a cause it had inferred from a predicate that conflates three

`inputs_verify` asked `target.exists()` and wrote the answer into a sentence a reader acts on.
CPython's own documentation for that method says *"`False` if the path is invalid, inaccessible or
missing. Use `Path.stat()` to distinguish between these cases."* Inferring a CAUSE from that
boolean put a false sentence into a record nobody can amend.

Measured on Python 3.12, before any future version comes into it:

| recorded path | `exists()` | `stat()` | the sentence it produced |
|---|---|---|---|
| a NUL in the name | `False` | raises `ValueError` | *"is no longer on disk"* — **false**, it never was and cannot be |
| a symlink loop | `False` | raises `OSError` ELOOP | *"is no longer on disk"* — **false**, it could not be followed |
| genuinely missing | `False` | raises `FileNotFoundError` | *"is no longer on disk"* — true |

The sentence is now a function of what the operating system said. `FileNotFoundError` and
`NotADirectoryError` keep the absence wording deliberately — a component that is not a directory
means the declared file is not where the run left it, which is what a reader goes and looks at,
and it is also what the suppressing predicate reported, so **no verdict moves**. A name the
platform cannot hold gets its own sentence. Everything else is unreadable and says so.

**And this answers the `requires-python` ceiling question rather than deferring it.** Python 3.14
makes these predicates return `False` for *any* `OSError`, where earlier versions — in the
documentation's words — *"raise some kinds of `OSError` exception, and others suppressed"*. So the
arm that happened to be correct here was correct by accident of which errors propagated. **A
ceiling was refused:** it would have frozen that accident, forfeited every later version, and made
no sentence true. `stat()` raises on every version, so the fix needs no ceiling to stay correct.

Two guards, each demonstrated red against the predicate form and green after. The first asserts
that the module which turns a filesystem state into prose contains **no suppressing predicate at
all** — the population is every such call in it, the expected count is zero, and there is no list
to extend. The second asserts only the contract this code depends on: that `stat()` raises, and
which exception for which cause. It deliberately does **not** assert the predicates' own
behaviour, because that is what a future version is allowed to change and this one did; a guard
pinning both would go red on an upgrade that broke nothing here.

### Fixed — two repairs were held by nothing, and one of them was the headline of its own commit

**`sha256_tree`'s byte key was asserted in the callee and never at the call.** `8a5a770`'s stated
property is that a tree digest is a function of the filenames' bytes. Its guard read
`_BYTE_PARTS`'s own body through `inspect.getsource` and refused a hardcoded codec — the right
check for half the claim. Nothing asserted that `describe` *passes* it. Reverting
`_tree_stream(pairs, _BYTE_PARTS)` to `_PARTS` is one token, and it left the whole suite green,
including every committed digest pin.

The pin cannot see that swap and no better fixture would help: UTF-8 is order-preserving over code
points, so a `str` key and a byte key order every valid-UTF-8 name set identically, and none of the
corpus's names is non-ASCII. A fixture that *would* discriminate needs a surrogate name, which
decides its own portability. So the instrument is not a digest — it is reading the call. The new
control resolves the key argument by **runtime identity** against `_BYTE_PARTS`, keyed on the
assignment to `rec["sha256_tree"]` because that field name is part of the frozen record format, and
separately refuses `_BYTE_PARTS` from ever becoming the case-folded ordering key, which is
deliberately left on the decoded `str` and could not do its job over bytes.

Demonstrated: with the call site reverted, the new control is red and names
`<function _PARTS>` where `_BYTE_PARTS` belongs; the existing guard **passes**.

**`941bd16` shipped no guard, and the guard for its rule could not see it.** That commit repaired a
fixture that wrote with `write_text` and then pinned a digest over the bytes — `4ccaf035` on POSIX,
`230ac746` on Windows, over four files whose *names* were what the test was about. The guard added
hours earlier for exactly this rule has a population of `runprov/*.py`, the product package, and a
primitive of `atomic_write_text`; the defect was `pathlib.Path.write_text` in `tests/`. The
project's rule says *product or fixture*. This was the fourth instance of the class.

The new control's population is the **comparison, not the function**: every `ast.Compare` with a
16- or 64-hex literal on one side is a pin, the names on the other side are its subjects, and an
offence is a text-mode write whose receiver mentions one of them. A function-scoped version was
built first and rejected by measurement — recall 4 of 4 and **red at HEAD on nine legitimate
lines**, six of them a fixture helper carrying a canned `0123456789abcdef` that pins nothing. A
shape that cannot pass is worse than one that cannot fail.

The mode is derived rather than matched against writer names — a write flag with no `b` — and an
`open` whose mode is not a literal is **reported rather than skipped**, so the check asks for a
decision instead of going quietly blind. What it cannot reach is stated at the check: a file that
is a call's result rather than a path, a write in a different function from the pin, and a library
that opens a path itself. It misses; it does not accuse. Demonstrated red on the reverted fixture,
naming all four lines, and on four independent plants deliberately unlike it; silent on three
negatives, including the same local written with `"wb"`.

Both guards are structural and execute no write, so neither depends on the platform that produced
the defect.

### Fixed — a caller could still choose which branch decided a digest

`isinstance` does not read the type slot. CPython falls back to the instance's `__class__`, so a
one-line property chose which branch `_canonical` took:

```python
class S(str):
    @property
    def __class__(self):
        return bool


_canonical(S("hello"))  # -> "b:1"
```

`"hello"`, `"goodbye"`, `{"a": 1}` and `True` all recorded `34340f0e82d75a34`, and
`unittest.mock.Mock(spec=bool)` did it with no custom dunder at all. **Eight of the nine other
branch types forge into the `bool` branch**, and the forged value reaches a written record.

**The guard built to make this impossible exempted exactly the read involved.** Its clause for the
truth test under the `bool` branch asserted that `bool` cannot be subclassed — true, and
irrelevant, because reaching that branch never required a subclass, only an `isinstance` that
honours a forged `__class__`. The clause was also never scoped to that branch: its condition was
any truth test on the parameter anywhere in the function, so every future one inherited the
exemption.

The branch is now `value is True` and `value is False`. `bool` cannot be subclassed, so those are
its only two instances and the read is unforgeable by construction. `int.__bool__(value)` would
**not** have repaired it: it is true for `7`, so the collision with `True` would have survived.

And the controls changed SHAPE rather than growing a case, because a forged `__class__` is not a
rendering — it subverts the dispatch, one level above anything a table of dunders can reach:

| before | after |
|---|---|
| a table of rendering dunders, one forge per branch | the **cross product of (actual, claimed) branch types** — a subclass of each whose `__class__` lies, required either to refuse or to render as what it actually is |
| `NoneType` entering the population via `if " is None" in source` | identity branches derived from `ast.Compare`, **both operand sides**, `Is` and `IsNot` |
| two controls walking `_canonical` by two different rules | **one derivation, three consumers**, each declaring the subset it wants and why |

The old population clause was a check about CODE whose truth value a COMMENT could set: with that
substring absent the control went green while `_canonical(None)` was covered by nothing.

Measured on the pre-repair product, with the new controls in place: the dispatch control names all
eight pairs together with the rendering each should have had; the route sweep names
`'1' if value else '0'` as unaccounted; the subclass control reds on a population of 9 where it
declares 8. Measured after: all three green, `True` and `False` still render `b:1` and `b:0`, and
`1` no longer digests as `True`.

**And splitting the branch found an untested value.** While the rendering was one statement,
`f"b:{'1' if value else '0'}"`, the suite reached 100% of `hashing.py` without ever digesting
`False` — the expression form hid it inside a covered statement, and turning it into two returns
made the gap appear as an uncovered line. Both branches are now pinned, along with `False` not
colliding with `True`, `0`, `None` or `""`. A statement can be covered while a value it decides
has never been tried.

Both unverified figures in the entry below are repaired here, and neither by correcting a number:
one was reproducible under no rule, and the other was stated twice with two values. Nothing
measured either, because `CHANGELOG.md` is exempt from this project's own claims auditor by
name — a reason that holds for a released section and not for this one.

### Fixed — two recorded digests were properties of the environment, not of the value

**This is a repair, not a one-time break, and the distinction is measurable.** A break presumes a
correct prior value to preserve, and there was none: **the values that move are exactly those
whose digest was a property of the value's CLASS rather than of the value** — two of them
additionally varying by interpreter, the rest stable and forgeable. Everything that was already a
function of its subject is byte-identical: verified against the previous commit's module over 30
ordinary values, and independently over 67 by an adversarial pass that confirmed `Decimal`,
`Fraction`, `IntEnum`, `IntFlag`, `StrEnum`, plain subclasses, `nan`, `-0.0`, subnormals, `10**40`,
`bytes` and `bytearray` all unmoved. The nine committed corpus trees are unmoved, and so is the
order of all 306 tracked filenames.

An earlier draft of this entry said the moved population was *"exactly the population whose values
were never reproducible"*. That was false and this entry contradicted it two paragraphs later: of
the ten values measured moving, **eight were byte-identical on 3.10 through 3.14 and
locale-independent**. Their old digests were perfectly reproducible — they were just answers about
the class instead of about the value, which is a different complaint and the one that matters.

**`_canonical` rendered through the INSTANCE's dunders where the claim is about the value.** The
module states the rule in `_value_digest`'s docstring — *"Never a `repr`: it is unstable across runs and
across versions, and recording it would present an unstable value as a stable one"* — and three of
its branches reached the instance's rendering anyway, one of them with a literal `!r`. Measured on
3.10 and 3.12, six cases, two distinct failures:

| case | recorded | should be |
|---|---|---|
| `str`-subclass enum | `s:5:fasta` on 3.10, `s:5:SKind.A` on 3.11+ | `s:5:fasta` |
| `int`-subclass enum | `i:7` on 3.10, `i:IKind.A` on 3.11+ | `i:7` |
| `float`-subclass enum | `f:<FKind.A: 1.5>` on both | `f:1.5` |
| subclass overriding `__format__` | `WeirdInt(3)` → `i:9999` | `i:3` |

**The first two put one argument's digest at the mercy of the interpreter**, and `requires-python`
admits both. **The fourth is not instability at all — it is a digest a caller can forge
independently of the value it claims to describe.** Only the `str` row was reported; fixing it
alone would have left four.

**Then two more adversarial passes found more sites, and the third pass found that the exemplar
was wrong.** Counted by the guard's own rule rather than by hand, the pre-repair tree names
**eleven** unaccounted routes under that guard as `8a5a770` shipped it and **twelve** under the
guard as it stands today — the twelfth being the read its `bool` exemption hid, which is the
defect the entry above repairs. An earlier version of this sentence said nine. Fixing the three scalar branches left four in the containers — `list`,
`tuple` and `dict` took their length from the instance, and `dict` took its ORDER from its keys'
`__lt__`, so two mappings that compare EQUAL, whose rendered keys are identical, rendered in
different orders and digested differently. Fixing *those* left five more: `list.__iter__`,
`tuple.__iter__`, `dict.__iter__`, `dict.__getitem__` — a subclass could render `l:3:[i:99]` for
a list it equals, with the length now correct and the CONTENTS still the instance's to choose —
and `bytes.__bytes__`.

**That last one falsified the claim this repair was being justified by.** `bytes` was held up as
the branch that was already right, *"because `bytes(value).hex()` RECONSTRUCTS the base type, so no
subclass method is reached."* `bytes()` consults `__bytes__`: `bytes(BS(b"ab")).hex()` is `ffff` on
all five interpreters. `bytearray` has no `__bytes__` in `dir()` and honours one anyway — **so no
enumeration of base members closes this class**, and the guard over it had to stop being a list.
It now quantifies over every syntactic READ of `_canonical`'s own parameter, giving each a decision
(a type test, an unbound base-type call, or an identity test) and refusing anything left over. On
the pre-repair tree it names **eleven** routes.

Two sentences here were wrong and are corrected below rather than deleted. This entry said *five*
routes, and said that none survived the repair. **One did** — behind a fourth decision this entry
used to list, the truth test under the `bool` branch, excused because `bool` cannot be subclassed.
That fact is true and it was irrelevant.

Measured throughout: no plain value's rendering moves, `sorted()` agrees with the base-typed key
for ordinary keys over the sample stated once in `hashing.py` beside that line — this entry and
that comment gave two different counts for one measurement — and `namedtuple`, `os.stat_result`, `OrderedDict`,
`defaultdict`, `Counter`, NFC/NFD keys, non-BMP keys and a 10 000-key dict are all unmoved.

A `str`-subclass enum now digests as its text, so `Kind.FASTA` and `"fasta"` agree — deliberately:
they are the same string value. That is **not** the `bool`-before-`int` question, where `True` and
`1` are different values that compare equal. It does mean `d(Kind.FASTA) == d("fasta")`, a real
collision, accepted because 3.10 already behaved this way — the repair standardises on the older
of the two renderings rather than inventing a third. Tagging by subclass name was the alternative
and it is refused because a class name moves on a rename while the value does not. An earlier version of this paragraph said the
sharper objection — that a class name is *"as unstable as a `repr`"* — had been **dropped**,
because this module already writes `UNDIGESTIBLE:<type>` into records. It is not dropped:
`hashing.py` refuses the alternative on exactly that rule, so the two statements contradicted
each other inside one commit. That marker is a REFUSAL and not a digest input, so writing it
licenses nothing into a digested form. The length prefix now agrees with its own payload, which
is what `s:5:SKind.A` — five, over a seven-character payload — was telling us.

**`sha256_tree` was a function of `LC_CTYPE`.** `_tree_stream` did `name.encode()` on a name
`os.listdir` had decoded with the locale-dependent filesystem encoding, and that does not
round-trip. One untouched directory holding `caf\xc3\xa9.fa` digested `079f8797b593ac01` under a
UTF-8 locale and `540c2def05141e53` under ISO-8859-1 — **this is C-03, the finding the
cross-version corpus was built after**, and the corpus cannot see it because **none of its names
is non-ASCII** — 0 non-ASCII components among 50 distinct components across 200 tracked files,
measured 2026-11-04 from `git ls-files tests/corpus` with `str.isascii`, checked against a
planted name. An earlier version stated 81, which no derived rule reproduces. For ASCII the two
encodings agree byte for byte. A name the encoding could not
represent **raised**, so `run.input()` on a directory died on one undecodable filename inside it.
`os.fsencode` returns the original bytes, which is what the sort key and the NUL separator were
always about, and the docstring above that line already reasoned entirely in bytes.

**A migration field was considered and rejected — on cost, not on impossibility.** The first
version of this paragraph claimed a field *could not* carry the old value. For the step digest that
is wrong, and the correction is worth stating: `sha256_tree_casefolded` is written **at record
time** by the recording process, and a legacy field here would be the same — computed by the very
interpreter holding the very object whose dunders produced the old value, so it is trivially
computable, and `environment.python` already records which side of the 3.11 enum change that
interpreter was on. What carries the rejection is the second clause: it would keep an
interpreter-conditional rendering path in the package forever, and make a record's own Python
version load-bearing for verifying a digest.

For the **tree** digest one half is genuinely impossible and the other is not, and an earlier
version of this paragraph claimed the whole field was. `.encode()` **raised** for an undecodable
name, so no released version ever recorded a value for one and none can be reconstructed. The
LOCALE half is computable at record time and was wrongly swept in with it: the `café.fa`
directory above digests `079f8797b593ac01` under a UTF-8 locale and `540c2def05141e53` under
ISO-8859-1, and either is obtainable with no raise. So for that half the rejection rests on
**cost**, exactly as it does for the step digest two paragraphs up — the correction made there
had not been carried down to here.

**Nor is an encoding field being added to `environment`.** It was proposed to make a future
divergence attributable — but the repair removes the dependence rather than disclosing it, and a
field recording a dimension nothing reads any more is a cost with no reader.

**What has reach on each, stated.** Both repairs are held locally where the property is local — a
subclass cannot decide its own digest, quantified over every scalar branch `_canonical` declares,
with `bool` and `NoneType` exempt because the language refuses to subclass them (asserted, not
assumed); and the filename round-trips through `os.fs*`. Neither the cross-interpreter nor the
cross-locale agreement can be witnessed by one process: four interpreters measured by hand agree
on one digest, and **no matrix leg sets `LC_CTYPE`**, so the locale half rests on the round-trip
property and not on a leg.

### Fixed — provenance could abort the program it observes, and a run could finish while lying

Both found by a four-lens pre-release audit of `c7e13ad..b494d19` [T-69], neither reachable by
any gate this project runs.

**A run could exit 0 having written a sidecar that said `status: "ok"` beside a history holding
only a start line.** `_persist_yaml`'s docstring says NEVER RAISES and three other written
statements rely on it; the enforcement was `except OSError`. But `render_yaml` does not escape a
lone surrogate, and `UnicodeEncodeError` is a `ValueError` — so in a project whose own root path
is not valid in the filesystem encoding the YAML write escaped that handler, escaped `_persist`,
and left three artefacts disagreeing with the wrong one beside the artifact. That is verbatim the
disagreement `write()`'s own comment says it exists to prevent. The YAML twin is now absent with
a warning, which is what `_persist_yaml`'s own docstring asks for.

**And that was one of four handlers on the write path, not one.** The first repair widened
`_persist_yaml` alone, on the reasoning that *the JSON record was never at risk* because `_encode`
dumps with `ensure_ascii` at its default. **That reasoning was about the record's CONTENT and the
failure is in its PATH** — `resolve()` and `open()` must encode a name to ask the OS, so a lone
high surrogate raises `UnicodeEncodeError` from the path itself. Found by an adversarial pass and
then one at a time by re-running the same scenario after each repair:

| site | its own prose | what it caught |
|---|---|---|
| `_persist_yaml` | *"NEVER raises"* | `OSError` |
| `_persist` | *"NEVER raises"*, and `write()` relies on it | `OSError` |
| `write()`'s resolve fallback | *"must not be what ends the run"* | `(OSError, RuntimeError)` |
| `_wrote` | *"and OSError for the rest"* | `(OSError, RuntimeError)` |

**The last two had each been repaired once already by adding a type to a list** — `_wrote`'s
docstring names that repair as **L-01**, *"catching the obvious name alone … one exception family
over"* — and both lists went short again, in the same direction, against the same new family.
`_persist`'s whole body moved inside its handler too, which is where `text = self._encode()` had
been sitting.

**And the first repair of the two resolve sites was refused by this project's own ratchet**, which
is the part worth keeping. Spelling them `except Exception` made a **sixth** spelling of one
question the package answers five ways, and
`test_the_package_does_not_grow_a_SIXTH_spelling_of_what_resolve_can_raise` said so, naming the
remedy: *"a named constant the way `watch._UNRESOLVABLE` is, so the rule has one definition."*
`watch.py` had already drawn the whole lesson — *"a rule with four copies drifts by a whole case,
which is what it did"* — and its tuple, `(OSError, ValueError, RuntimeError)`, covers every case
measured here, because `UnicodeEncodeError` is a `ValueError`. **All three** of `run.py`'s resolve
guards now share it, including a pre-existing one with the same gap, so that module can no longer
disagree with itself; `prune.py` is the only one left that does.

The ratchet movement, decomposed: **10 guard sites unchanged and three moved from a divergent
spelling onto the shared constant, in a population of 13 across six modules** — `_UNRESOLVABLE` 5 → 8, `(OSError, RuntimeError)` 4 → 1. No
rule changed; three sites of work. An earlier version read *13 unchanged, three moved*, which
implies a population of 16; the population is 13 on both trees, by the derivation
`_resolve_guards()` itself uses.

Measured consequence before: `run.write()` on such a path **aborted the caller** — the statement
after it never ran. After: the warning names the path, the record at the usable path is intact,
and the history keeps its line, which is the rule `write()` is built on.

**And `@run.step` aborted the step before its body ran.** `_value_digest` promised
`UNDIGESTIBLE:<type>` for *everything else* and caught `(TypeError, RecursionError)`, while
`entry["args"]` is built before `f(*args)`. Two measured cases escaped, **and they escaped
differently**, which is why the obvious one-word widening would have closed one of them: a
non-UTF-8 filename raises from the `.encode` *below* the `try`, and `10**5000` raises from inside
it. The second is environmental — `-X int_max_str_digits=0` digests it, so the same argument
aborted a run on a default interpreter and recorded a digest on a raised limit. The digest is now
taken inside the `try` and the breadth is `except Exception`, which is what the
`__runprov_digest__` branch twelve lines above already decided for the same reason in the same
function. *Provenance must not change the program it observes* is stated in README.md, ADR-0010
and this suite's own section header; it is now true.

**The breadth that fixes it is also what could hide a bug**, so a control asserts that a
representative of **every branch `_canonical` declares** still produces a digest — the population
derived from that function's own `isinstance` arms, because the first version of this control was
hand-written and wrong: it claimed `set` was digestible, which `_canonical` deliberately refuses
since a set has no stable order.

**And the pairing clause added in `0df05f7` was held by nothing.** Deleting it left all 1 677
tests green while the history line carried a digest for a sidecar that was never written —
breaking R-33's clause that absence means *runprov took no digest* and never *mismatch*, in the
direction that accuses a reader running the field's own recipe. The state that discriminates is
**one successful persist and one failed, in a single run**, which no test reached: the existing
absence guard uses a fresh `Run`, so the absence came from the `is not None` half instead.

Each repair was reverted in a copy and refused by exactly one guard and no others.

### Fixed — two defects the hosted matrix found in the six commits the local gate had cleared

**The first was the THIRD instance of a class this project had already closed twice.** Swept after
the repair: `atomic_write_text` opens with `newline=None`, so the string it is handed is not the
bytes that land — and `environment.py` says so in a comment of its own, under **A-15**: *"the one
digest whose whole job is to identify these bytes did not — and `sha256sum -c` on the recorded
line failed for a file nobody had touched."* **C-11** is the same file again, and `tools/corpus.py`
restates the rule a third time as *"the same rule as A-15 and C-11"*. A rule written down three
times and enforced nowhere is a rule that leaves with whoever wrote it.

So the guard is over the **relationship**, not the site: across a derived population of **7
`atomic_write_text` call sites in 2 modules**, no digest may take as its subject a string that
writer is handed in the same function. It refuses the implementation that shipped, naming it, and
it reaches four sites the per-site guard could not see. Its limit is stated where it lives — a
name within one function, not a dataflow pass — and `environment.py`'s own remedy, handing the
writer bytes, is what makes the rule unnecessary rather than merely enforced.

**And one arm was passing on Windows while measuring nothing.** `test_verify_treats_an_unreadable_file_as_unpinned`
made a file unreadable with `chmod(0o000)` and asserted `read_pins` returned `[]`. MEASURED:
`read_pins` answers `[]` for an unreadable file, for a readable file with no pin, and for a
directory — three paths, one answer — so on Windows, where `chmod` leaves a file readable, the
assertion was satisfied by the ordinary read and the handler under test was never reached. The
subject now carries a pin, which makes the answer discriminating, and the arm skips rather than
fails where the plant cannot apply — the shape the sibling arm in the same file already had. Of
**19 chmod-using tests, 5 lacked a platform guard and 4 are sound by construction**: one skips on
`os.access`, two use chmod to *enable* execution so a no-op fails loudly, and one asserts a mode
that Windows would refuse.


**Both were green on four consecutive local gates and red on a leg.** They are filed together
because they are one shape: *a value computed from the representation in hand, where the claim is
about a different representation.*

**The record's digest described a string that was never on disk.** `provenance_sha256` hashed the
`text` handed to the writer, calling the re-read an avoidable cost. But records are written in
text mode with `newline=None`, which `_atomic.py` keeps deliberately and states in terms: *"on
Windows that translates every `\n` to `\r\n`"*. So every record on that platform holds CRLF, and
`sha256sum one.prov.json` — **the field's entire recipe, and the reason it can inherit ADR-0016's
R-12 instead of needing an exemption** — contradicted it. Measured on the matrix: recorded
`b14510c54086cecd`, on disk `a0750385230bba1c`. The digest is now read back from the file, which
also keeps the newline rule in one place: reproducing `newline=None` here would make the field
agree with the writer only while two copies of that rule agreed with each other.

**And no value comparison on this machine can see it**, because on POSIX the bytes on disk *are*
`text.encode("utf-8")` and both implementations agree character for character. A guard therefore
asserts it **structurally** — whatever `_persist` digests must be bound by a read of the record —
and it was demonstrated against the shipped implementation, which it names in one sentence.

**The survivor rule digest disagreed with itself across supported Pythons.** The T-67 repair
normalised the rule with `ast.unparse` so a `ruff format` pass would stop reading as a rule
change. But that output is the *interpreter's* spelling: it parenthesises a tuple `for` target on
3.10 and not on 3.11+, and `locate` has exactly that construct, so one character of CPython
reached the digest. `requires-python` includes 3.10, so the 3.10 leg refused with *the matching
rule has changed* — **false, and the remedy it named would have made that leg green and the other
three red.** Measured over the two rule functions on four interpreters, with an 18-mutant battery
(16 behavioural edits that must move the digest, one prose-only and one layout-only arm that must
not): `ast.unparse` takes **2** values, `ast.dump` — the repair that comes to mind — takes **3**,
and the canonical form that replaced them takes **1**, all three scoring 18 of 18 on the battery.
`ast.dump` is worse because it prints every field and 3.12 added `type_params`; the replacement
walks `node._fields` and skips an empty field for that reason. Both rule functions are
byte-identical across the repair, so the re-stamped registry retires nothing: all 28 entries
still resolve.

**What has reach on each, stated rather than implied.** The layout property is held locally — a
raw-source normaliser is refused, measured by planting one. The *cross-version* property cannot be
witnessed by anything running on one interpreter, and the registry pinning **one** digest while
the matrix runs four is what witnesses it. The `chmod` plant behind the absence arm of
`provenance_sha256` was POSIX-only for the same class of reason and is now a parent that is a
file, which refuses on every platform this ships to.

### Added — the record file now carries its own digest in the history, checkable with `sha256sum`

**`verify` holds a pinned artifact to its pin, `chain` holds the history to itself, and the
record in between could be edited with nothing able to notice.** Measured on a real record
written by the 0.8.0 wheel: a registered input, the pin beside an artifact, the artifact's own
body and every history line were all digested — the `*.prov.json` **record was not**, and the
chained line carried `provenance_path`, a path with no claim about its content. `show.py` reads
that path in four places as a pointer and never as a claim.

Each history line now carries **`provenance_sha256`** beside `provenance_path`: a raw sha256 of
the record as written. **Checked with `sha256sum one.prov.json` against the field, and nothing
else** — no new command, and a row in the README's *what you want / what you need* table says so.

**Raw sha256 and not `content_digest`**, which is the same argument `PIN_BODY_FIELD` makes: *has
anyone edited this file* is a different question from *is this the same data*, and a record is
full of the volatile stamps `VOLATILE_JSON` exists to strip. A plain sha256 also needs no reader
inside this package, so the field **inherits ADR-0016's R-12** — *the chain is verifiable with
`sha256sum` and nothing else* — rather than needing an exemption from it. It is deliberately not
the seal of `SPEC-SEAL-AND-SIGNATURE`: a body nobody can reproduce without this package is a
field nobody can check.

**No `HISTORY_SCHEMA` bump.** The precedent is explicit — `imported_code` entered the history
without one, and `diff.py` documents the consequence in its own voice: two records can
legitimately share `runprov.history.v2` and disagree about whether a field exists. **Absence
therefore means *predates the field* or *the record was not written, or could not be read back to
measure it*, never *mismatch*.** A
consumer comparing two records where only one side carries it must block or note, not compare, or
every pair straddling this release reports a false edit. Nothing in the package compares it today
and a guard holds that: the field is mentioned in one module and emitted in one place.

**One hazard the specification did not name, found by building it.** `_persist` runs for paths
the history never names — the seal re-persists every previously written sidecar, and a second
`write()` rewrites one deliberately — so an unpaired field would have carried whichever file was
persisted **last** rather than the one the history line points at. The digest is therefore
**paired with its path**, which also makes the failed-sidecar absence automatic rather than
remembered.

**And one case stays imperfect, so it is disclosed rather than hidden.** A second `write()` to the
**same** path rewrites the sidecar without appending a second history line — one run is one line —
so the line already there still describes the superseded version, and `sha256sum` against the file
would contradict it. runprov now says so on stderr, naming the path. It is not corrected, because
correcting means rewriting a line in a file whose whole property is that lines are only ever
appended; and the field is not dropped, because absence already carries two meanings and a third
would make every absence unreadable. Writing the record at two *different* paths — the case that
branch exists for — is silent, because the file the history names is untouched.

**The last line of a history is not chained**, no successor's `prev` covering it, so the newest
run's record digest is tamper-evident only once another run appends. That is the chain's existing
property, stated here because the risk is a reader over-claiming past it. **The YAML twin gets no
digest**, on `_persist_yaml`'s own authority that the record is the JSON — documented rather than
discovered, because the YAML is the one a person opens beside an artifact.

A `verify` or `chain` integration stays out of scope: `chain.py` reads exactly one file and hashes
its own lines, and making it stat and hash external records turns a self-contained check into one
needing the GONE / moved / unreadable machinery `verify` already carries.

**ADR-0016 is amended with R-33, and a guard is what forced that.** The field's whole argument is
that it *inherits* ADR-0016's R-12 — *the chain is verifiable with `sha256sum` and nothing else* —
so the comment stating it cites ADR-0016. The suite holds a **two-way** check: a module naming
`ADR-NNNN` is the code's claim about which decision it implements, and the record's `Applies to:`
is the document's, and the two must agree. `run.py` had never cited ADR-0016 and the decision
governed only `chain.py`, `sinks.py` and `__main__.py` — so the gate refused, correctly: a reader
following that citation would have found a requirement saying nothing about the record's digest, a
dangling authority of exactly the kind found in `survivors.py` this same day. ADR-0016's title is
*a history shows whether it has been edited*, and R-33 extends it from the history's own lines to
the record each line names, carrying the three limits above. `docs/adr/` ships in the sdist where
the audit ledger does not, which is why the absence semantics belong there.

**And the writer-surface census moved 27 → 28**, deliberately: the disclosure above is a new
`diagnostic` site in `run.py`, and that table exists so a writer call cannot be added without
someone reading the newline clause beside it. The call passes a single implicitly-concatenated
argument with no newline of its own, which is what that clause requires.

**And R-33 then had to be bound to a test, which a third guard required.** Every requirement of
an accepted decision record must be cited by a test, as a bracketed `[ADR-0016 R-33]` — bracketed
because a bare `R-4` once matched `R-4.4` in an unrelated test and silently satisfied a
requirement that had no test at all. Each of the four guards now cites it, in the clause it
actually exercises. **Three separate guards, each refusing a different half-finished piece of the
same change** — the module/record citation disagreeing, the writer census moving, and a new
requirement with nothing holding it — and none of them was caught by any targeted selection.

### Tested — four guards, and the expected digest is computed from the bytes rather than restated

The digest is checked against `hashlib.sha256` of the file **on disk**, never against the writer's
own expression — otherwise the assertion says a line equals itself — and it was additionally
verified against the real `sha256sum` binary by hand. The record is asserted **not** to contain
its own digest, because hashing a file whose contents include the hash has no fixed point.

The absence arm makes the sidecar directory unwritable and requires the field to be **gone rather
than wrong**, with the history line still present (a sidecar failure must not cost the entry) and
a positive control on a writable directory so the absence is the failure and not the test missing
the field. The rewrite arm asserts its own premise first — that the second write really moved the
file — and carries the control that keeps it from crying wolf: writing to a *different* path must
say nothing. All four go red on the pre-change tree, three with `KeyError: 'provenance_sha256'`
and the fourth on its own non-vacuity assertion, *"no module mentions it at all; the field has
gone"*.

**Two of my own mistakes, both caught by the controls rather than by reading.** The ownership
guard first classified the writer's own bookkeeping as a consumer and reported three false
readers; it now asserts the property a text sweep can actually decide — which module owns the
field, and that it is emitted once. And the rewrite arm read `capsys.readouterr()` **twice** and
added the halves: the first call drains the buffer, so `.err` was always empty and the assertion
could only ever fail.

**The third guard this change owed turned out to exist already, so no test was invented for it.**
*A record written before the field must not read as one whose field was cleared* is held by
`test_every_command_reads_a_history_written_by_a_released_version`, parametrised over **all nine
corpus versions — every one of which lacks `provenance_sha256`** — asserting that no command
tracebacks or invents a verdict on them. Writing a second test for the same property would have
been a restatement, and the honest answer to *what holds this* is the name of the guard that
does.

### Fixed — the harnesses' own controls: ownership by substring, a floor satisfied by a constant, a digest of prose

**`torture.py`'s preload decided *is this write the package's* by a path component spelled
`runprov`.** `os.sep + "runprov" + os.sep in inspect.stack()[1].filename` is satisfied by any
path carrying such a component — a copy, a worktree, a venv's site-packages, an unrelated
directory — and, **because this repository's own root directory is named `runprov`, by every file
in it**, including `tests/`, `tools/` and `ci.py`. Measured over 7 real spellings: the substring
form disagrees with the claim on **4**, resolved-path containment on **0**. A wrong `True`
fabricates a finding attributed to this package (*"written by runprov"*); a wrong `False`
**suppresses** a real torn-write finding, because `_not_atomic` returns nothing unless `ours` —
and that is the false-green direction, made asymmetric by the repository's own name. Both sites
now use the resolved-path shape `runprov/run.py` and `bench.py`'s read-proof plugin already used;
this was the only place in either file spelling it as a substring.

**It lived inside an embedded source string, which is why the previous sweep never saw it.** That
audit's own note says *"my AST walk had a boundary and did not report it"*. The new guard walks
`TORN`'s AST and requires **every** ownership verdict in it to be either the derived predicate or
a declared literal, with nothing left over — and it reds on the old code naming both
`UNDERIVED:Compare(...)` sites.

**Part A's VOID floor could no longer notice a seam going blind.** It asked `if not mine` — one
owned row from *any* seam — and **8 of the 8 owned rows come from the two `atomic` seams whose
ownership verdict is a literal `True`**, which the pipeline guarantees by calling the package's own
helper. Measured: with **both** `pathlib.Path` seams deleted from the preload, the census still
reported `8 write site(s) … 8 of them runprov's`, the floor stayed green and the harness exited
**0** — indistinguishable from an intact run. The floor's claim quantifies over *the package's
writes*; its measurement quantified over one row from any seam. The preload now records which of
its four seams actually installed, **measured by `is` against the functions it bound** rather than
assumed, and part A refuses on an absent or incomplete record and prints the per-seam breakdown.
The seventh write site in this package's history was found by *reading*, precisely because it was
spelled `write_bytes` and that seam was unpatched.

**A `--case` that selected nothing exited 0.** `main` returned `1 if found else 0` with no
reference to `cases`, so a selector matching nothing printed `# 0 case(s), 0 finding(s)` and
answered like a clean run — reachable by one typo, and reachable by following the harness's **own**
printed instruction, because a VOID finding's case id selects nothing. It is now **rc 2**, which
this file's header already declared for *the run is void*.

**And two of the reproduce lines named a family rather than a case.** `_not_atomic` emits
`a:{nth}` and part B's missing target emits `b:{target}`, while a full id carries four fields.
Selection is `startswith`, so with ten census sites **`--case a:1` runs 6 cases where `a:1:` runs
3** — measured. The trailing colon pins the field boundary, and a VOID finding now says plainly
that no `--case` reproduces it.

**A VOID finding was reported as a findings run.** Both of part A's VOID findings flow into
`found`, and `main` ended `1 if found else 0` — so a run that measured **nothing** returned the
exit code meaning *we found a problem with the package*, against a header declaring `2` for a void
run. Found by the seam repair above: the new VOID fired and the harness still answered 1.

**`__name__.startswith("runprov")` also matched an unrelated top-level module** — `runprov_extras`,
`runprovtools` — whose `atomic_write_text` calls would then enter the census carrying this seam's
ownership verdict. The package is the module `runprov` and its submodules, which is two
comparisons rather than one prefix.

**`survivors.py` hashed its matching rule's docstrings.** 81.4% of the 2 784 bytes it digested
were docstring — `occurrence_of` 1 863 of 2 105, `locate` 404 of 679 — and **0 bytes of comment**,
so a comment-oriented repair would have been a no-op. Measured, three arms, each one word or one
character: untouched `da78e1e2…` rc 0; **a one-word docstring edit `7bf209f2…` rc 3**; a
behavioural edit `280ddff5…` rc 3. The two are **indistinguishable** in verdict, exit code and
message, and both reds reach two gates. A sha256 over source has no false negatives, so prose did
not make this a weak witness — it made it an **unattributing** one, and the harm is second-order
and specific: the REFUSE message offers *update the digest* as the remedy, so the cheap response to
a false red is to re-stamp the line without re-verifying 28 entries, turning a false red into a
future false green. It now digests the rule's code with docstrings stripped and layout normalised
by `ast.unparse`, so a `ruff format` pass stops reading as a rule change. **Both arms are
required, and both hold**: the prose edit is now green, the behavioural edit still refuses.

**And the neighbour that digest cited does the opposite of what it was cited for.** `claims.py`
hashes a sorted-JSON payload of its rule's *semantics*, splits detection from bindings, excludes
the reasons because *"they are documentation for a reader and change no verdict"*, and says in
terms: *"digesting the function would make every refactor of it read as a rule change."* Opening
the cited neighbour was the whole lesson.

**`bench.py`'s control 6c counted a same-named local as a reader.** It matched any `ast.Name`
whose `.id` equalled the constant — **in any context, `Store` included** — or any `ast.Attribute`
whose `.attr` did, with no scope, import or receiver resolution. Measured over 16 syntactic
positions: **wrong on 10**, among them a local assignment, a parameter, `self.X`, an unrelated
object's `X`, a comprehension target, a for-loop target, an `except … as` name and an attribute
*store*. Demonstrated end to end on this harness's own 6c negative control: planting one line —
a local named like the constant, in a function that never reads it — turned `VOID: No line that
READS it ran` into `1 of 2 reader(s) ran` followed by `VERDICT: SURVIVED … the guard did NOT
notice this mutation`, with the baseline green in both arms. **That converts *nothing was
measured* into *the guard is weak*, which is the exact failure 6c was built for.** It now requires
a `Load`, skips a name the function binds locally unless it declares `global`, and resolves an
attribute's receiver through the file's own imports to the module the mutation was made in —
wrong on **0 of 16**, with both genuine readers still accepted. 0 live instances across a derived
population of 250 module-level names, so this repairs a mechanism rather than a reported verdict.

**A selfcheck row named "control 7" was satisfied by control 4's refusal.** With a selector that
collects nothing, control 4 refuses on the *unmutated* tree before the mutant is ever run, so
`classify` — which **is** control 7 — is never called; and the fragment meant to pin which control
fired, `"collected NOTHING"`, appears in **both** messages. Measured: with `classify`'s `rc == 5`
branch changed from `raise Void` to `return CAUGHT` and control 4 intact, the row still reported
`ok`; removing control 4's clause instead turned it `WRONG`. The row now says what it measures and
is pinned by the half of control 4's sentence control 7 does not contain, and **control 7 is
asserted directly** in `selfcheck`, because neither of `classify`'s refusals is reachable from any
of the 13 rows. Swept rather than fixed in place: **19 numbered control rows across the
instruments — bench's 13, `survivors.py`'s 6, and `corpus.py` has none — and exactly one fragment
was ambiguous.** A guard now holds the property over the whole table.

**And `ci.py`'s `bench` step described a table that had not existed for some time**: *"its own six
cases — one CAUGHT, one SURVIVED and four VOID"* and *"twelve tree copies and twelve pytest
runs"*, over a table of **13 rows, 4 CAUGHT, 2 SURVIVED, 7 VOID**. It now states no count at all —
`len(bench._SELFCHECK)` is importable and the split is a `Counter` over its verdict column — and
the corrected figures are written as a **dated measurement** rather than a live claim.

### Tested — eight guards, two of them recorded as void controls

Right-reason reds on the pre-repair modules: *"an ownership verdict in the preload is neither
`_ours(...)` nor a declared literal"*, naming both substring sites; *"nothing may be tortured when
a seam is missing"*; *"a selector that matched nothing reported the exit code of a clean run"*; *"a
VOID finding is a void run, not a findings run"*; `{'collected NOTHING': 2}`; and *"`selfcheck`
must exercise `classify` itself"*. The control-6c guard and the survivors-digest guard **cannot be
reds** — the signature and the helper they call *are* the repairs — so both are recorded as **void
controls**, and each was demonstrated separately by a matrix run against the old code.

**One existing test was asserting the defect it was written beside.** The consequence-lines test
used `cfg.MAX_CALLS` with `cfg` imported nowhere and expected it to count — which is the
false-reader shape, not the feature. Its fixture now binds the target module under that alias and
carries the two negative arms beside it: an unrelated object's attribute and a parameter shadowing
the name, neither of which may count.

**And a regression this group introduced is repaired here, because the previous commit shipped
it.** While giving a new fixture its own directory, a bulk `str.replace` over the test file removed
`(tmp_path / "b").mkdir()` and `(tmp_path / "d").mkdir()` **everywhere** — two of those lines
belonged to `test_terminal_log_anchors_like_its_siblings` and
`test_verify_collects_files_directories_and_neither`, which then failed on their own first
statement. The rule this project already holds is *assert every `str.replace`, because a silent
no-op reads as success*; the failure mode here is one step worse, a silent **over**-match, and the
same assertion catches both. **The full gate found it**, which is the gate working: two of its
three reds were these, and the third was a CHANGELOG paragraph citing a test name renamed in the
same commit — the standing rule about resolving a cited identifier against its `def` rather than
against prose, met again by the person who wrote the rule down. Every line the whole group removes
was then swept and accounted for.

### Fixed — the corpus's leak control could not fail, and the artifacts it calls untouchable were not

**The one automated check standing between this corpus and a repeat of the 0.5.0 sdist could not
fail.** It ran `materialise(versions[0], planted)` and then asked `if not leaks(planted)` — but
`materialise` substitutes the destination root into the records, because that is its job, so the
materialised tree legitimately carries absolute paths. **Measured: 8 hits with no plant at all.**
The condition was already false, the plant contributed 1 of 9, and the line *"positive control: a
planted absolute path IS found"* printed whatever the scanner did. Demonstrated against the old
code with a scanner that answers the same non-empty list whatever it is handed: it printed that
the control worked. **32 files carrying the generating machine's absolute path shipped in the
published 0.5.0 sdist**, and this is the only automated check against a repeat.

The subject is `leaks`, and `leaks` is meant for a **committed** tree — one carrying the
placeholder and no absolute path at all — so the plant now goes into a copy of that, and the
needle must appear as a **new** hit. The before-arm is reported rather than counted: a committed
tree that already leaks is the leak arm's finding, reported once per version in the loop above,
and counting it again here would be one defect in two places.

**And the artifacts this module calls untouchable were not protected by anything.** The docstring
says *"the artifacts and the environment snapshot are copied BYTE FOR BYTE and never touched …
rewriting either would destroy the exact thing the corpus exists to check"*, and both scrubs
selected every `.json`, `.jsonl` and `.yml` anywhere in the tree, `out/` included. **The comment
that claimed otherwise was false**: it said the matching form *"would silently include a
hypothetical `artifact.json` output"*, and measured over 37 names — 28 real corpus filenames and
9 hypotheticals — `name.endswith(RECORD_SUFFIXES)` and `PurePosixPath(name).suffix in
RECORD_SUFFIXES` select **the same set**, differing on exactly one name, a dotfile literally
called `.json`. **`artifact.json` is selected by both.** What kept the artifacts intact was that
every one of them happens to be `.tsv`, and the artifact population was separately hardcoded as
`out/*.tsv` in **three** places — one of them the oracle the suite compares against — so an
`out/result.json` would have been rewritten here *and* invisible to the test that checks it.

The protected set is now read from the tree's own `scenario.json`, which the generator fills from
a glob of what it really wrote, so a scenario that starts producing a `.json` artifact carries the
protection with it. A tree that does not say what it produced is **refused**: defaulting to an
empty protected set reads exactly like a tree with no artifacts.

### Tested — three guards, each red on the pre-repair module for its own reason

*"a scanner blind to the plant reported a working positive control"*; *"the scrub rewrote an
artifact the scenario declares it produced"*, with the bytes shown either way; and `DID NOT RAISE
ValueError` for the refusal. The artifact guard carries the arm that keeps it honest — a real
record carrying the same needle **must** still be rewritten, or the test would pass against a
scrub that had simply stopped working.

**And the table of self-check arms said five over a list of four**, and the fifth arm — *"THE
SCANNER DOES NOT WORK"* — was never in it, because it needs a broken scanner rather than a broken
tree and the planting helper plants trees. The boundary is named rather than the count left wrong.

### Fixed — the claims auditor's own haystacks, including a binding a withdrawn quote could satisfy

**A binding resolved against the whole document, fences and correction notes included.** So any
copy of the bound sentence anywhere in the file satisfied it. Measured end to end on the real
registry: with `README.md`'s shipped prose rewritten to **9 000** against a live
`Run.MAX_STEPS` of **1 000**, and a correct copy inserted above it inside a fence,
`registry_verdicts()` printed **`ok — README.md says 1,000, live 1,000`** — and the population,
both rule digests and every committed count came out **bit-identical** to the baseline. Nothing
fired anywhere. **The one verdict this file advertises as able to fail was satisfied by a quote
that had been withdrawn**, and the same search binds `observe.MAX_CALLS` in `README-pypi.md`,
which is frozen into the wheel at upload. A binding now resolves only against lines a reader
reads as a claim, and *withdrawn* is a separate verdict from *gone*: the document that stopped
making a claim and the document still making a wrong one are different findings.

**The `example` kind is deleted, and every one of its four alternatives is the reason.** Its
pattern was `^\s*(?:\$|>>>|\||    )` under the reason *"inside a transcript, a table rule or an
indented block"*. Measured over the 4 529 non-fenced lines of the six audited documents:
`^\s*\$` matched **0**, `^\s*>>>` matched **0**, `^\s*    ` matched **0** — transcripts here live
in fences, which are skipped before the kinds loop — and `^\s*\|` matched 253 lines of which 59
carry a number, **of those 59: table rules 0, table data rows 59**. A markdown rule is `|---|---|`
and carries no digit, so the alternative written for table rules could never match one. **34 of
those rows had no other reason at all**, among them the per-leg CI table —
`| **windows 3.12** | **1189** | **55** |` and its five siblings — and the whole 100 000-run
benchmark table. The guard a reader would assume covers that table reads its leg **names**; a
search for `1242`, `1241` and `1189` finds them in no check at all. **The one instrument whose
job is to find figures nothing accounts for was reporting 34 of them as illustrations.**

**`unexercised_branches()` had zero production call sites.** The only references outside the tests
were a CHANGELOG line describing it as installed, two comments and its own `def`; every test
monkeypatches away both `documents` and `_KINDS`, so **nothing had ever pointed it at the live
registry**. `report()` now calls it. And it could not have seen the defect above even if it had
run: it skipped any pattern whose top-level split yields fewer than two branches, and
`pattern_branches` treats `(?:a|b)` as **one** branch by design — so the kind holding the single
widest exemption in the table had **none** of its alternatives under the guard, three of them dead
and undeclared, and the function returned `[]`. It now tests a one-branch pattern like any other,
**tests a declared branch too so the declaration can retire itself**, and reports a declaration
whose branch no pattern spells any more.

**A correction note withdrew the whole blockquote rather than its own paragraph.** A `>`-only line
does not end a blockquote, so a multi-paragraph quote was one block. Measured: 8 paragraphs inside
declaring blocks, 5 declaring and 3 not, and **11 numeric lines exempted by a declaration in a
different paragraph**. Seven of the eleven are the *right-hand* column of a correction table whose
own header reads *"re-measured 2026-10-12"* — the figures that were **not** withdrawn — printed
under the reason *"quoted inside a correction note that withdrew it"*. An eighth reads *"the three
figures above that still live there"*.

**And the detection digest could not see that change.** It held `_SUPERSEDED_DECLARES`' pattern but
not the **scope** that exemption applies over — so narrowing it would have moved the residue while
the digest reported the rule unmoved, and the fall would have been **bankable as work**. That is
the one thing the digest exists to prevent, in the half of the rule nobody had put inside it. The
scope is now a named constant and it is digested.

**Residue, stated as a rule change and not as work:** unaccounted **52 → 94**, superseded
**26 → 15**, population unchanged at **425**. The detection digest moved, so the report says the
old figure *"is not comparable"* — which is the correct attribution, and the baseline is
regenerated under the new rule. **Those 42 lines are not new claims; they are claims that were
being exempted under a reason that did not describe them.**

**One reported finding was split, half of it refuted, and the repair for the other half was
BUILT, MEASURED AND WITHDRAWN.** The `version` kind's `.*`-bridged branches: no alternative is
dead — all three match live lines, and every tool name inside them fires on its own — so the
dead-branch half is **refuted**. The over-wide half is real: `classify`'s unit is the **line**, so
one version token anywhere on it exempts every other number, and **5 of 24 `version` lines** plus
**11 of 22 `reference` lines** carry a number that is no part of any such token — `Machine: 8
cores, 15 GB RAM, CPython 3.12.13` exempted as *"a version of this or another tool"*, and
*"Zenodo accepts exactly one — `release:released` returns 202"*, a live HTTP status, exempted as
*"an identifier"*.

**The residue rule that would catch them was implemented and then reversed, and the measurement is
the reason.** Blanking the span a kind matched — grown to the token's edges, because `ADR-\d`
otherwise matches `ADR-0` of `ADR-0005` and leaves `005` — and re-testing for a surviving number
moves **25 lines**. Reading each one, **about ten are the probe's own artefacts rather than
findings**: `[ADR-0015](docs/adr/0015-….md)` moves because the filename repeats the identifier the
link text already explains; `BSD 3-Clause` moves because `3` survives `BSD`; and the whole
`pkginfo` compatibility table (`| 1.8.0, 1.8.2 | pkginfo >=1.9.4,<2.0 | 1.12.1.2 |`) moves
although **every number on it is a version** — the kind's pattern needs a tool name adjacent and
there is only one on the line, so blanking it leaves the rest unexplained.

**This bucket feeds a gated baseline, so that error rate would have become the project's.** A
predicate good enough to report a split is not automatically good enough to enforce one. So the
project's own documented third option is taken instead: **declare the narrow claim and name the
loose examples.** Both reasons now say the exemption is about *a token somewhere on the line* and
state in terms that it is **not** a claim that every number on that line is one, with the measured
exceptions named beside the pattern. Nothing is gated on a predicate I could not make accurate,
the counts and the detection digest are unmoved — reasons are deliberately not digested — and the
measurement is written down where the next person to reach for the residue rule will find it.

**Also corrected: a stale line citation inside the instrument.** `bound_lines`' docstring cited
*"`README.md` line 1396"* for a sentence that is at line 1564 — in the paragraph that exists to
correct an earlier false claim about itself. It now quotes the sentence, because a line number
inside an instrument is a claim about the tree and rots like any other.

### Tested — five new guards, one of them a void control, and one existing test was pinning the defect

The binding guard carries three withdrawal vectors — a fence, a correction note and
strikethrough — each with the correct figure placed **above** wrong shipped prose, plus both
controls: the right figure resolves and the wrong figure is caught, so every arm is the line
filter rather than a broken comparison. Run against the pre-repair module, five of the six fail
for the right reason (*"a fence satisfied the binding: ok"*; *"line 3 declares nothing and is in a
different paragraph, yet it was withdrawn"*). The digest guard **cannot** be a red — the constant
it reads is the repair — so it is recorded as a **void control**.

**And `test_unexercised_branches_skips_a_FENCED_block_and_TESTS_a_single_branch_pattern` was asserting
the defect.** Its stated reason was that *"a lone branch is the pattern itself and reporting it
dead would report the whole detection rule dead"* — but a kind that matches nothing **is** the
finding. The test now asserts the single-branch pattern is tried, and keeps the property its old
shape was really protecting: the entry after it must still be reached, so a `break` in place of
either `continue` is caught.

### Fixed — three more release-path checks, one of them refusing for a reason that was not true

**`release_check` decided "released" by comparing one word.** The predicate was
`heading.group(1).lower() == "unreleased"`, so any heading not spelled that way read as released
whether or not it carried a date. Measured: all four copies at 0.9.1 under
`## [0.9.1] — unreleased` with tag `v0.9.1` printed **`release-check ok`**; so did
`## [0.10.0] — unreleased` above a section dated 2026-11-01 naming a version no copy mentions; and
inserting a single `## [Yanked]` heading above `[Unreleased]` removed the refusal altogether,
because the word stopped matching. The newest section is now read **once**, as a bracket and a
trailer, and "released" means *the trailer is a calendar date*.

**And the same refusal's message asserted something false, which is worth as much.** It read
*"CHANGELOG.md still heads {version} as [Unreleased]"* — binding this read's subject, the newest
heading of any kind, to `_VERSION_SOURCES`' subject, the newest heading starting with a **digit**.
Those are two different sections of the file by design, and here they are `[Unreleased]` and
`[0.9.0] — 2026-10-22`: the sentence called a dated section undated, on the tag-day path. **A
false red there is what gets a guard edited under pressure rather than read**, so it is a defect
and not a cosmetic complaint. It now names the heading it actually read.

**`CITATION.cff`'s own comment says `date-released` is *"set in the SAME commit that dates the
CHANGELOG section"* — a rule written in prose beside the field and enforced nowhere.** A tree at
0.9.1 whose citation still carried 0.9.0's `2026-10-22` was cleared. The two dates must now agree.

**`matrix-check` accepted any Windows-hosted job as the Windows test leg.** The predicate was
`any("windows" in name for name in legs)`, and a job name is GitHub's rendering of
`<job id> (<matrix values>)` — so a `lint (windows-2025)` satisfied it while the Windows **test**
leg was absent. Measured: eight green jobs, no Windows test leg, and the step printed
`windows included` and cleared the tag, over a step whose own docstring says *"this step exists
for that leg"*. It now requires the job's identity to be `test`, and **prints which leg satisfied
it**. The residual is stated rather than hidden: the label's spelling is still read, so a Windows
leg under a label without that word reds this loudly — and that direction is held at the definer
instead, by the guard that pins the floor-off legs keyed on the platform. The reported *"a skipped
leg reads as passed"* half was **refuted**: the per-job conclusion loop two lines earlier already
catches and names it.

**`.coverage-scale.json`'s existence stood in for its freshness.** One writer, one reader, **zero
deleters**, and the path is gitignored — so a developer's copy survives every branch switch and
rebase while CI's fresh checkout never has one. pytest can exit 0 while pytest-cov declines to
write a report at all. Measured end to end: a planted report dated **2026-08-01** carrying 5 700
statements and 2 150 branches cleared `scale-check` against a README quoting about 6 150 and 2 300
— both inside the 10% band — printing *"within 10% of coverage's own 5 700 statements"*. **The
only thing standing in the way was `--cov-fail-under=100`, which two of the eight matrix legs
deliberately remove.** The report is now deleted before the run, and the `meta.timestamp` coverage
had been writing into the same document all along is read: an unlink is defeated by anything that
recreates the path mid-run, a timestamp is defeated by a clock, and neither alone is the repair.

**And two `git` calls in `matrix-check` ran with no `cwd`**, resolving against the caller's
directory while `run()` two lines above uses `cwd or ROOT` — so `python /elsewhere/ci.py
matrix-check` read one repository's HEAD and cleared another's tag.

### Tested — and one of the five controls is recorded as VOID rather than red

Three of the new guards were run against the pre-repair script and fail there for the right
reason: *"an undated newest section cleared a tag"*, *"two different dates for one release
cleared"*, and the Windows arm's `DID NOT RAISE SystemExit`. The scale guard **cannot be a red at
all** — `_check_scale` took no argument before, so calling it the new way raises `TypeError` — so
it is recorded as a **void control**, and the behaviour was demonstrated separately by handing the
old function a stale report and watching it print `scale-check ok`.

**The fixture was modelling a third wrong document.** `_release_tree` built its heading as
`## [{heading}] — {version}`, so asking for a released section produced
`## [0.1.0 — 2026-08-18] — 0.1.0` — the date inside the brackets and the version in the trailer,
which is the released shape backwards. Every arm that believed it was testing the released path
was testing the other one. The fixture now picks between the two shapes this file really uses.

### Fixed — three holes in the gate that stands in front of an irreversible PyPI upload

`release_check` has five refusals and **all five are tested**, which is what made this look held.
It was the wrong question: a test over a refusal says the refusal fires, not that it fires on its
own subject. **Three of the five were satisfied for a reason unrelated to what they claim**, and
every one of them reads the two documents a release freezes.

**The citation-year refusal was satisfied by the KEY, never the value.** It searched
`^date-released:` and stopped there, under a message that reads *"the citation this project ships
has no year in it"*. Measured: deleting the line refused, while `date-released:` with nothing
after it and `date-released: "TODO before tagging"` were both cleared. GitHub's *Cite this
repository* parses this file and Zenodo reads it at release, and this project's Zenodo records are
closed, so a dateless citation is not one anybody corrects afterwards. It now requires a calendar
date, `fromisoformat` and all, because `2026-13-45` is the shape of a date and not a date.

**The tag probe was NARROWER than the trigger that fires the publish.** `publish.yml` uploads on
`tags: ["v*"]`; the gate decided the same question with `re.fullmatch(r"v\d.*", tag)`. So
`v.0.9.0`, `vv0.9.0` and `version-0.9.0` are each accepted by git, each fire the publish, and each
printed `release-check ok — untagged build` — **both tag refusals silent on a push that uploads**.
One rule, two definitions, the enforcing one narrower. The two copies stay, because `ci.py` runs on
the 3.10 leg and in a build venv holding `build`, `twine` and `comrak` only, so it has no YAML
parser, and an sdist ships no `.github/` for it to read; a test now holds them together, the same
arrangement this project already chose for the pinned tool versions and the coverage floor.

**The pyproject version was the FIRST column-0 `version =` in the file, not `[project]`'s.** A
`[tool.*]` table above `[project]` carrying a `version` of its own is exactly what `commitizen` and
`bumpversion` put there — to keep version copies in step — so the table most likely to appear is
the one whose presence silenced this. Measured: a tool table at 0.9.0 above `[project]` at 0.10.0
under tag `v0.9.0` printed `ok — 0.9.0, tag v0.9.0`, while the wheel hatchling builds carries
0.10.0. **PyPI would have received 0.10.0 under `v0.9.0`**, which is the sentence in the check's own
error message. Each of the four version copies now has its own reader and pyproject's is
structural; `_toml_load` resolves `tomllib` then `tomli` at call time, never by a static import,
because `ci.py` is the first entry in
`test_nothing_imports_a_stdlib_module_younger_than_requires_python`'s own population.

**And one latent instance of the same shape, repaired before it bites.** `build()` read the sdist
`include` list by slicing pyproject's text to the first `]` after the key. **Measured against
today's file it returns all 19 entries, identical to what a parser reads — so the audit's reported
"19 shrank to 2" was wrong about this file**, and the honest finding is a mechanism rather than a
miscount. The mechanism is not hypothetical either: the identical slice over pyproject's `dev`
extra *did* truncate: `"runprov[test]"` ends it **inside the first entry**, so `re.findall`
returns **0 of the 7 pins** rather than a short list — and *"two entries in"* is what that
site's own comment has always said, a number read off prose rather than off a run, corrected
here because this repair cites it. Which
`test_every_pinned_tool_version_agrees_across_pyproject_and_the_workflows` records in a comment of
its own. One rule written twice, bitten in one copy and latent in the other.

**The shape behind four of the five is one thing**: a region defined by *somewhere in this file*
standing in for a region defined by *this one place in it* — the first heading rather than the
newest section, the first `version =` rather than `[project]`'s, the first `]` rather than the
array's, the key rather than the value.

### Tested — every one of those refusals now has a control, and three of them went red on the old script

Each new guard was run against the pre-repair `ci.py` and **three fail there for exactly the right
reason**: `vv0.1.0 fires the publish and was cleared`, `the wheel would carry 0.2.0 under v0.1.0`,
`the key with nothing after it was cleared`. The other two could not be reds at all — their
subjects, `_RELEASE_TAG_GLOBS` and `_toml_field`, are the repair — so they are recorded as **void
controls rather than reds**, which is the distinction this project keeps having to make.

Each also carries the arm such an experiment usually lacks. The tag guard clears the tag the
version really is *and* treats a ref the trigger does not match as an untagged build, so a
predicate that simply refused everything would not pass it. The pyproject guard re-runs **with the
plant removed** and must be green, because the first arming of that experiment was VOID — it
bumped a second copy too, so the arms differed by two things and a red proved nothing. The citation
guard clears a real date after refusing five ways of not being one.

**The fixture itself was modelling the wrong document.** `_release_tree` wrote a bare
`version = "0.1.0"` with no table around it — a pyproject the old whole-file regex could read and
that `hatchling` cannot build a wheel from — so every arm had been exercising the check against a
file shaped unlike the real one, and the one shape that mattered could not be expressed in it.

### Tested — the resolution seam had no guard, and the primitive it needs is wider than it looks

`_history` collapsed *the flag when it is given, else the project's own history* into one helper,
and **nothing then held it**: no test referenced the seam, so the next command spelling the
expression out again — which is exactly how the copies arrived in the first place — would have
been green. A seam without a guard is a convention.

**And the obvious way to check that is wrong, which is worth the sentence.** `_history` occurs as
a whole token **14 times** in the suite, every one of them a **test-local fixture of the same
name**; as a bare substring it occurs 236 times, inside `_history_record` and `_chain_history`.
The seam itself was referenced **0 times**. So a name collision stands between this seam and any
grep for it, and tokenising is the difference between the two readings.

`test_the_SEAM_is_the_only_place_a_run_history_is_RESOLVED` quantifies over **every one of the 60
function definitions in `__main__.py`**, not over the call sites, and asserts nothing is left over.
**4 touch a route to the history: the seam, and 3 that touch exactly one side** — `_capture` derives
the `.prov.json` sibling, `_report` asks whether the flag was *given* to word an error, `_gate`
discloses that `--emit-policy` does not read it. So the discriminator is the **conjunction**, and
those 3 are a live negative control proving it discriminates rather than an assertion that it does.

**THE ROUTE SET IS DERIVED FROM THREE DEFINERS, NOT LISTED**: the option the parser itself declares,
so renaming the flag carries the guard with it; whatever `Project` exposes that **yields a path**,
resolved by runtime identity against the exported class, so an alias or a new accessor is covered
on the day it is written; and the history's own basename as `resolved_run_log` spells it.

**THE PRIMITIVE WAS WRONG TWICE BEFORE IT WAS RIGHT, AND BOTH FAILURES ARE THE REUSABLE PART.**
Two routes looked sufficient — the flag and the resolver. `resolved_run_log`'s body is
`self.run_log or (self.root / "provenance" / "runs.jsonl")`, so **the raw attribute and the
spelled-out construction are each a third route**, and the raw attribute is not hypothetical: two
comments in `__main__.py` record `active().run_log` as a reader that **exited non-zero over an
intact history**. A planted construction is caught only by the basename route, measured.

Then the fixes themselves over-reached, in the two directions this project keeps meeting.
**Matching every route name as a string constant reported 3 functions that do nothing wrong** —
`main` compares `args.cmd` against the command *named* `"log"`, `_timeline_entry` reads
`"history_destination"` as a key out of a past run's record. The same four letters mean different
things in different syntactic positions. And **deriving the route set from a name pattern selected a
method whose own docstring says it answers with a printable string and not a path**; asking what the
member *returns* excludes it for a stated reason instead of by name. The basename is matched by
equality and never containment, because 11 `help=` strings read *"path to runs.jsonl (default: the
project's)"* — prose that happens to live in code.

**9 CONTROLS, EACH FIRING AT ITS INTENDED ASSERTION.** A re-inlined resolution, a hand-built path
and a raw-attribute read each go red and name the function; a plant deliberately *unlike* those,
touching only the flag under an unrelated name, goes red too, so the population is not keyed on the
seam's name. **Run with the plant removed it is green**, which is the control a negative leg is
usually missing. Emptying the detector's route sets — the mutant that makes a guard accept
everything — is caught by requiring the sweep to reach the seam itself; breaking the derivation is
caught by its non-vacuity assertion. Deleting a declared exception, and declaring one for a function
that touches nothing, are both red: the exemption retires itself from both ends.

### Changed — ADR-0020 and ADR-0024 are Accepted, over code built on 2026-10-23

Both records described a feature that was **built** while their status still read *"Specification
for a feature that is not built"*. `docs/adr/` ships in the sdist, so that sentence would have
been permanent in the release that shipped the feature — the miss ADR-0017 already made, reading
*a feature that is not built* through 0.7.0.

The statuses now follow the form the three records built the same day already use — `Accepted`,
naming what it was built as, **with no release-state phrase**. CONTRIBUTING step 2 has to clear
*"not yet released"* statuses on tag day precisely because `docs/adr/` ships; not creating that
obligation is cheaper than inheriting it.

**A false clause inside ADR-0024's status is struck rather than quietly dropped:** it enumerated
*"what remains is the two-digest record model, the comparison and the preflight, none of it
built"*, which was false from 2026-10-23. All three are built and cited.

**THE GOVERNS GUARD CAUGHT THE EDIT THAT MADE IT.** ADR-0024's `Applies to:` was rewrapped onto
two lines while fixing a stray full stop in it — and **the parser's unit is the LINE, not the
bullet**, so three of its four modules became invisible and the check correctly reported that
`env.py`, `pkgset.py` and `__main__.py` name a record that does not list them. Restored to one
line. The requirement-citation enforcer passes in both directions on both records: 13 of 13 and
23 of 23, none missing and none stale.

### Tested — every requirement of ADR-0020 and ADR-0024 is now cited, and the last one got a guard

**13 of 13 and 23 of 23, none missing and none stale.** The citation enforcer requires every
requirement of an `Accepted` decision record to be cited by a test as the bracketed form
`[ADR-nnnn R-n]`; both records were `Proposed` over built code, so this is what the flip needs.

**SIX CITATIONS WERE ALREADY THERE AND INVISIBLE.** The enforcer's pattern needs `]` immediately
after the requirement number, so `[ADR-0020 R-3, R-4, R-10]` and `[ADR-0020 R-5, corrected]`
matched **nothing** — not even the requirements cited correctly elsewhere in the same bracket. Two
of ADR-0020's five apparently-missing requirements already had their tests and were only
mis-spelled. **It fails toward red**, so nothing was ever wrongly green on it.

**ONE MAPPING WAS DELIBERATELY NOT TAKEN.** `[ADR-0024 R-9, R-10]` sat on a test asserting the host
dimension is PRESENT; R-9 requires the dimension list to be exactly three, which that test does not
assert. R-9 went to the test that pins the list by equality instead. **A citation on a near-miss
test is precisely the false claim the enforcer cannot detect** — it checks that a citation exists,
never that it is true.

**THE FIVE POINTER REQUIREMENTS** — ADR-0024's R-2, R-4, R-5, R-18 and R-19, each reading *"MOVED
TO ADR-0025 R-n … the number is kept rather than reclaimed so that a citation written against this
record still resolves"* — are cited on the tests proving the ADR-0025 requirements they name, which
is what that sentence asks for.

### Added — a guard for "no command emits a container recipe", which had none

ADR-0024 R-12 was the one requirement with nothing to point at. **Two derived populations, because
the claim has two routes.** A form a caller can ASK for is an argparse `choices` entry, walked from
the AST of `__main__.py` — the approach `_cli_subcommands` already takes, and for its stated reason:
the parser is built inside `main()` with no factory, and `_SubParsersAction.choices` is private API
that has changed shape between versions — plus the runtime constants that feed `choices`, so a form
offered through a constant is not invisible. A recipe built from literals is the second route: every
string constant in every shipped module.

**THE FIRST VOCABULARY MEASURED THE HOUSE STYLE INSTEAD OF THE SUBJECT.** A bare `FROM ` matches
**56 times across 20 modules**, because this codebase SHOUTS words for emphasis and
*"SEPARATE FROM `_stream` ON PURPOSE"* is ordinary prose here. Measured over **5 330 string
literals**: a line-anchored `FROM <image>`, `Bootstrap:` and `Dockerfile|Containerfile` match
nothing, while a line-anchored `RUN` matches two real docstrings and is excluded. That measurement
is recorded in the guard, because the next person widening it will reach for `RUN` first.

**Both routes controlled.** A `dockerfile` rendering reds the offered-form half; a `FROM python:3.12`
literal reds the directive half and names the line. **The directive control was VOID on its first
run** and was re-run proving the probe is a `str` Constant in the module's AST *before* the verdict
was trusted — which is what separates *the guard fired* from *the guard fired for this reason*.

**And the claim is narrowed to what the two populations can see**, deliberately: they prove no form
is OFFERED and no module carries a recipe DIRECTIVE. A command assembling `FROM` from pieces at
runtime would pass both, and the guard says so rather than claiming a totality it has not got.

### Fixed — six requirements across three decision records that no longer described the build

**`docs/adr/` ships in the sdist, so a requirement that has stopped being true is permanent in the
release that shipped it.** Found while bringing ADR-0020 and ADR-0024 toward `Accepted`: the
citation enforcer requires every requirement of an accepted record to be cited by a test, and
**four of them could not be honestly cited because they were false of the code.** Two more were
found by checking the authority the corrections were drawn from.

| | said | the build |
|---|---|---|
| **0020 R-12** | *"never a pair of digests"* | reports the digest pair where a body is unreadable — and **ADR-0024 R-11, the requirement R-12 cites as its authority, was corrected to require exactly that** on 2026-10-23 |
| **0024 R-13** | *"the renderer remains the default"* | bare `runprov env` is the **preflight** |
| **0024 R-15** | four operand kinds, including a path and `--here` | **three**; no path operand exists and `here` is a reserved word |
| **0024 R-22** | the identity carries *"the platform string"* | `env.py` contains `platform` **zero times**; `Identity` has no such field |
| **0026 R-3** *(Accepted)* | *"a mode is required … the renderer is not built"* | the renderer landed 2026-10-23 and the mode group carries no `required=` |
| **0026 R-5** *(Accepted)* | *"`--here` is a flag"* | **no such flag exists** — zero occurrences in the CLI |

Each amendment **records its correction** rather than silently rewriting, so a reader who cited the
old text can find out what happened to it, and **every requirement NUMBER is unchanged** — 13, 23
and 12 before and after — so existing citations still resolve.

**THE AUTHORITY WAS STALE IN THE CLAUSE IT WAS BEING CITED FOR.** ADR-0026 R-5 is the shipped form
of ADR-0024 R-15 and was opened to supply the corrected wording; it said *"`--here` is a flag"* for
a flag with no occurrences anywhere. Two of the six amendments exist only because the neighbour was
checked instead of trusted — *a rationale that cites a neighbour is the hardest kind to
re-examine*, and this is the second time that rule has paid for itself in this file.

**AND ONE CROSS-REFERENCE WENT STALE INSIDE THE COMMIT THAT WROTE IT.** The note added to ADR-0024
R-15 said ADR-0026 R-5 *"still says"* `--here` is a flag — true when drafted, false four edits
later when R-5 was corrected. Fixed to past tense. **A live claim outside a requirement was also
swept**: ADR-0026's *Alternatives considered* still argued *"`--here` has no record"*. Requirements
are guarded; the prose around them is not, which is why a correction has to be swept rather than
applied once.

### Tested — two guards that could not fail, and what each one's control had to prove

**T-60. A vocabulary guard searched the module that DECLARES the vocabulary.**
`test_the_chain_VOCABULARIES_are_held_and_every_member_is_REACHABLE_in_the_module` promises that
*"a member that appears in no literal anywhere in `chain.py` cannot be produced by it, so it is
dead vocabulary telling a consumer to handle a case that never arrives."* It harvested **every**
string literal in `chain.py` and asserted each member was among them — but `WRITERS`,
`PREDECESSORS` and `AGREEMENTS` are declared in `chain.py`, so each member was in the haystack
because its own declaration put it there. **Green on exactly the defect it names.** No product
defect behind it: all nine members do appear outside their declaration, so what was broken was the
instrument's ability to report, not the thing reported on.

The declaring assignments are now excluded — **by VALUE, not by name**, which is where this departs
from the `_SHARED_FIGURE_LINES` precedent one guard over: keying on the tuple means a renamed
vocabulary carries its own exclusion and a fourth needs no edit here. **And the exclusion is held
to its subject by an equality**: the literals removed must be the declared members and nothing
else, because an exclusion that matches nothing silently restores the guard that could not fail,
and a false clean reads exactly like a pass.

**THE FIRST CONTROL WAS VOID AND IS RECORDED AS SUCH.** Adding `"NEVER_PRODUCED"` to `AGREEMENTS`
reds the test — on its *first* assertion, the literal tuple pin, before execution reaches the
reachability check at all. A control that fails for the wrong reason proves nothing. The valid
control is the realistic defect: add the member **and update the pin**, as a developer would, and
leave nothing producing it. Then **the repaired guard is RED** (*"'NEVER_PRODUCED' is declared
vocabulary that no literal in chain.py produces"*) **and the pre-repair guard is GREEN over the
identical tree** — the same defect caught after and missed before, which is the only pairing that
shows a repair is the repair.

**T-61. Half of a disclosure guard's conjunct was satisfied by source comments.**
`test_the_self_hosted_workflow_says_what_it_cannot_prove` asserted `"Not covered" in text and
"Windows" in text` over the **whole workflow file**. `"Windows"` occurs three times there: twice in
source comments a reader of the run never sees, once in the echoed disclosure. So that half was
dead, and only `"Not covered"` was load-bearing — by the accident of occurring once, in the right
place. Measured: rewriting the echo to `**Not covered:** macOS` left the guard **green** while the
summary had stopped naming the leg this test's own docstring calls *"the leg that proves the
`msvcrt` fallback for `flock` and is the reason Windows is in the hosted matrix at all."*

It now reads the summary **a reader of the run actually sees**, derived from the mechanism rather
than from the job's name: whichever step writes to `$GITHUB_STEP_SUMMARY`. Keying on the job called
`summary` would be a second spelling of the same fact. **Two controls**: dropping `Windows` from the
echo is now red, and a file where no step writes a summary at all is red on its own message —
because a derived population that matches nothing passes over a file that discloses nothing.

**Both were found by T-59's sweep** (1 226 positive existence assertions over text, narrowed to 84
with a document haystack and 53 with a non-distinctive needle). Neither is a product defect; both
are instruments that could not report. **The shape they share is a haystack wider than the claim** —
T-59's was a document section, T-60's is the module under test, T-61's is a source file standing in
for a run's output.

### Fixed — `lineage` could report "produced by no recorded run" when a clock disagreed

**The join's second rule is a comparison between two WALL CLOCKS, and nothing said so.** An edge
resolves when a producer of the same digest finished before the consumer started; `started_utc`
and `finished_utc` are `strftime("%Y-%m-%dT%H:%M:%SZ")` at one-second resolution, and the record
carries `host` but **no clock offset**. Within one host the rule holds. Across hosts a producer
whose clock runs fast fails it, every candidate is excluded, and the input fell into `orphan` —
which the page reads out as *"read, produced by no recorded run"*. `_lineage`'s own docstring
names that sentence as **a false statement about provenance rather than a missing one**, so the
count merged a fact with a falsehood. [T-62]

**`orphan` keeps its total; a new counter `unsequenced` names the subset** where a run produced
exactly those bytes and was excluded **by time alone**. A positive count is not a defect report —
a rebuild on a second machine earns one legitimately — it is the disclosure that rule 2 was the
thing that decided, and that its premise is a clock. **An incomparability is a VALUE and not a
missing key** [ADR-0017 R-14], which is the same discipline as `CANNOT COMPARE` beside `SAME` and
`DIFFERS`.

**`ambiguous` STAYS 0 BY CONSTRUCTION and was NOT the place for this.** The first repair proposed
in the ledger was to increment it; reading its reasoning refuted that. The digest join plus rule 2
are deterministic, so `ambiguous` can only be zero and is reported anyway *"because a count that
can only be zero is a count nobody should trust without seeing it"*. Overloading it would have
destroyed that property to describe a different question. **The new counter is additive**: no
existing field changes meaning.

**MEASURED ADDITIVE, over the 46-invocation probe built for the resolution seam** — eleven reading
subcommands, each with and without `--log`, in `text` and `json`. Every one of the 46 exit codes is
identical and the only output change is **six added lines**: two page lines in each of the two
`lineage` text views and one key in each of the two payloads. Nothing is removed or reworded.

**The split is provably the same selection.** `before` filtered on both predicates at once; it now
filters self out first and time second, which selects the identical set, and it is `sorted()`
either way — so `resolvable`, `orphan` and `edges` are untouched. `others` is reused rather than
re-derived, so the second cause is separated **without a second walk** [ADR-0015].

**Three arms, because one of them passing proves nothing.** The skewed case must be disclosed
(`orphan 1, unsequenced 1`), the genuinely unproduced case must **not** be (`orphan 1,
unsequenced 0`), and the ordered case must still resolve (`resolvable 1`, edge present) — so the
counter can be satisfied neither by always firing nor by never firing. The page is asserted too: a
payload leaf that does not move the text is a leaf the derived-leaves guard cannot see.

**AND THE GATE REFUSED IT, FROM A GUARD WHOSE NAME OUTRAN ITS REASON.** The guard on the lineage
payload asserted its key set as a **literal**, under a name about NOVELTY — *gains no new key* —
where its stated reason is about SIZE: *"the script-name map … is an OUT-PARAMETER precisely so it
does not land in that document — putting it there would trade a memory problem for a bigger file,
**adding one entry per run** to the thing a consumer reads."* **The hazard it names is SIZE, not
novelty** — and this payload has already been extended additively after shipping (`path` and
`unreadable`, under Taylor's ruling of 2026-09-30), while a scalar counter is O(1) where the script
map is O(runs).

So the guard is **narrowed to the claim it can defend** rather than worked around, and renamed
`test_the_lineage_json_gains_no_PER_RUN_key`: the key set is now DERIVED from `_LINEAGE_COUNTERS`,
leaving the vocabulary to the counters test beside it and the SHAPE to this one, which asserts that
**no payload value is a map keyed by run**. That is the same defect class as T-59 — a guard whose
name is broader than its subject — found this time by it refusing a correct change rather than by
accepting a wrong one, which is the cheaper direction to find it in.

**A SHIPPED DOCUMENT CANNOT NAME THE OLD TEST, and that is the right behaviour.** This paragraph
first spelled the previous name and the gate red again, from
`test_every_command_the_documentation_tells_you_to_run_actually_EXISTS`: every `test_*` in a root
document is resolved against this suite's own `def` lines, so **a renamed test's old name is a red
by construction**. A changelog is a log of the past, and for identifiers the past is unspellable —
so a rename is DESCRIBED here rather than cited. Worth knowing before writing the next one: the
guard caught a dead citation in the very entry explaining a rename, which is the same class as
citing a test name reconstructed from its docstring.

### Changed — one definition for "which history does this command read"

**The expression `pathlib.Path(args.log) if args.log else <project>.resolved_run_log()` was
spelled at ELEVEN call sites in `runprov/__main__.py`**, in two variants — six over a `project`
already bound and five calling `active()` inline — with nothing holding them in agreement. It is
now `_history(args, project=None)`, called once per site. **No behaviour changes**, and that is
measured rather than asserted.

**G-06 IS THE INSTANCE ALREADY PAID FOR, which is why eleven copies was not merely untidy.**
`chain` was the one reader of the nine that resolved `active().run_log` rather than
`resolved_run_log()` — `None` in any project that does not pass `run_log=` explicitly — so in the
layout this package documents, `log` and `lineage` answered while `chain` said *"no history
configured and none named"* and exited 2 **over an intact history**. A rule applied in eleven
places drifts, and the halves differ by whole cases rather than by details.

**`project` is optional because the resolution is LAZY, and that is load-bearing rather than
stylistic.** At the five inline sites `active()` is reached only when `--log` is absent, because
the conditional short-circuits; an eagerly evaluated argument would construct the `Project` where
today nothing does. Passing it where it is already bound keeps the call count exactly what it was
at all eleven sites.

**MEASURED BYTE-IDENTICAL over 46 invocations** — eleven reading subcommands, each with and
without `--log`, in `text` and `json`, over a two-run history plus the absent-history arms:
19 exited 0, 4 exited 1, 23 exited 2, and every byte of stdout and stderr matched. **With the
control, which is what makes that worth reading:** returning a path that cannot exist from the
helper's default arm moves **527 lines and 22 exit codes**, so the probe demonstrably reaches the
sites that changed. A byte-identical result over a probe that misses the code reads the same as
one over a probe that hits it.

**It is also the prerequisite for ADR-0021** (`Proposed`, T-37), which would accept a directory
wherever `--log` takes a file: that becomes one edit instead of eleven. The collapse stands on its
own either way — eleven copies with two spellings, one positional (`chain`), two
accepted-and-ignored flags and eleven byte-identical help strings held in agreement by nothing is
a drift surface, not a feature.

### Tested — the CI section's job total was asserted by a check that could not fail

**The job-total half of `test_the_ci_sections_legs_are_the_legs_the_workflow_ACTUALLY_DECLARES`
read the whole of README.md's *"What has actually been run"* section**, which is eighty-one lines
carrying two tables of measurements and a correction note. A bare `re.search` for the number, or
its spelled form, over all of it therefore asked only whether the number appears SOMEWHERE on a
page full of numbers. Measured
across the nine plausible job totals: **eight were already satisfied** — 4 and 5 by the per-leg
table's own skipped counts, 6 by *"six test legs"*, 10 to 12 by *"CPython 3.10, 3.11, 3.12"*, and 9
by a figure the section's own correction note had already withdrawn. **Only 7 could fail**, so
adding or removing a job — the one event the assertion exists for — left it green. [T-59]

**It is now scoped to the state table by that table's own header and asserted as an EQUALITY**,
which is the same correction the leg half of this test already carried and for the same reason: a
comment there records that reading the whole section let a different table satisfy it. The claim
is bound to the noun it counts, so *"six test legs"* in the very same row is not read as a job
total. **Five controls**, each run against the real tree and each failing with a message naming
the actual problem: breaking the live claim to *"six jobs"* (`{6} == {8}`), deleting the row
(`set() == {8}`, reported as *"no job total at all"*), adding a ninth job to `test.yml`
(`{8} == {9}`, which names `spare` as the new job), reformatting the header (*"no `| | state |`
table"*), and adding a SECOND such header above it (*"2 headers … a second one silently moves its
subject"*).

**The anchor needed its own count, and that was the integration sweep's finding rather than
mine.** An empty first header cell is a house convention in this README — **thirteen** tables open
`| | ` — so `| | state |` is distinctive only in its second cell, and `split(..., 1)` takes the
FIRST match. A second such header added above this one would have silently redirected the guard to
the wrong table, which is this finding's own shape one layer inside its repair. The ledger entry
had rejected this anchor as *"not distinctive"* on evidence from `ROADMAP-0.9.0.md`, a document in
the other repository; in README.md the literal is unique, and the resolution was to do BOTH things
the entry treated as alternatives — anchor on the table and bind to the noun.

**And the two anchor failures needed two messages.** One count assertion covering both directions
reported *"0 headers"* while advising which of the two to rename: a message written for the
duplicate case cannot diagnose the missing one. Measured by control, and the redundant
`len(state) == 2` assertion went with it, since one header or more always splits into two parts.

**The equality catches three things the existence check cannot, and one the recommended repair
could not either.** Binding the number to the noun was the remedy the ledger entry proposed, and
measured alone it takes the assertion from eight of nine satisfied to one of nine — but the section
says *"eight jobs"* **twice**, the second time inside the correction note, where it is a permanent
historical sentence that must never be edited when the matrix changes. Dropping the note's lines
via `claims.superseded_lines` repairs that and was built and measured, scoring **six of nine**
controls: it stays green when a second row contradicts the first, and when the note loses its
self-declaration *and* the live claim is wrong. The table-scoped equality scores **nine of nine**
and needs no cross-module dependency at all, so what the note declares about itself can no longer
widen what this guard ignores.

**THE PATTERN IS ONE NAMED CONSTANT, AND THE GATE IS WHY.** Written as an f-string over the word
list, the only thing left in the source was the fragment `\b(\d+|` — a literal that captures a
number and does not compile — and `test_these_are_every_file_that_binds_a_FIGURE_in_a_shipped_document`
went red naming the file and line. That collector refuses such a fragment rather than skipping it,
because a pattern it cannot read is a pattern the double-binding sweep cannot check, and that
sweep is what stopped README's test count meaning two different quantities to two instruments with
neither red. **Its error branch carried `# pragma: no cover - no fragment exists today`; this is
the first change in the repository's life to execute it, and it worked on first contact.** The
tempting repair — reordering the alternation so no fragment holds `(\d` — would have silenced the
detector while hiding a real number-capturing instrument from it, so the pattern is spelled in
full instead and the closed word set is DERIVED from it, leaving one definition rather than two.

### Added — `env --can-check` answers in JSON, which it had never done

**`runprov env --can-check --format json` now emits `runprov.env.answerable.v1`**, built by
`env.answerable_payload` beside the other three. Until now the fourth mode had
`render_answerable()` and **no payload builder at all**, so it printed the human page verbatim
under `--format json` at rc 0 — the only member of this package that answered in TEXT under a JSON
format flag. The mode is also the DEFAULT, so bare `runprov env <run> --format json` was the
affected invocation. [T-58; Audit L1-2, 2026-10-24]

**A FOURTH NAME AND NOT A VARIANT OF `runprov.env.v1`, and the finding's own ledger entry
proposed the variant.** [ADR-0017 R-5]'s second sentence decides it — *a consumer must be able to
tell which shape it has without inferring it from which keys happen to be present* — and under one
name the only way to tell a preflight from a comparison would be that `a` and `b` did not turn up.
The entry's supporting measurement was also wrong: it recorded `--digest` and `--render` as
answering in `runprov.env.v1`, where they have carried `runprov.env.digest.v1` and
`runprov.env.render.v1` since they were built, so `env` already had three names for three modes
and a fourth mode continues the pattern rather than breaking it. Its second argument — that a
variant is *"additive on a shipped payload"* — rests on a premise that is false: `runprov/env.py`
was added 2026-10-23, **one day after v0.9.0**, so no `env` payload has ever shipped and there was
nothing to be additive on.

**The guards decided it independently of the rule.** A new `*SCHEMA` constant is collected by AST
and held to an equality against the shapes the cross-command collision guard drives, so a fourth
name **forces** a row into the only check policing cross-command field vocabulary. A variant under
an existing name forces nothing — `answered.values()` is a set and the `env` row already yields
that name — so the new key set would have been invisible to that guard by construction. Measured
by removing the row: *"versioned and unexercised: runprov.env.answerable.v1"*.

**And the payload states each subject as FIELDS rather than as a sentence to parse.** The page
folds a subject into one string through `Field.__str__` (`<the sidecar was pruned>`), which is
right for a reader and wrong for a consumer, so `answerable`, `value`, `how` and `absent` are four
keys — `render_payload`'s `floor` lesson, where a boolean replaced a comment. Three of those four
are what a comparison already calls the same facts, so only `subjects` and `answerable` are new
names in the cross-command vocabulary.

**[ADR-0020 R-13]'s LOCK SUBJECT HAD NO ROW, for the eight days between the preflight and this
entry.** R-13 names four subjects and the last is *"the lock archived or not, which decides
whether rank 1 exists at all"*; the preflight carried the package set, the interpreter, the host
digest and the named packages. A reviewer asking what could be answered here was not told whether
an exact rendering was available — the one subject of the four with a consequence for what they do
next. It is answered through `_lock`, the same predicate `--render` ranks by, so a preflight cannot
promise a rank-1 rendering the renderer then declines. The page gains the row too, because both
renderings read one builder.

### Fixed — a refusal answered in the wrong shape in two of `env`'s four modes

**MEASURED 2026-11-01: `env <unresolvable> --digest --format json` answered in `runprov.env.v1`,
the COMPARISON's key set**, where the mode answers in `runprov.env.digest.v1`. `_env` chose its
refusal builder with `render_refused if rendering else refused` — a **two-way switch over a
four-way population** — under a comment at the choice site asserting that the refused shape always
matches the shape the invocation would have answered with.

| mode | answers in | refused in | matched |
|---|---|---|---|
| `--compare` | `runprov.env.v1` | `runprov.env.v1` | yes |
| `--render` | `runprov.env.render.v1` | `runprov.env.render.v1` | yes, and it was the one checked |
| `--digest` | `runprov.env.digest.v1` | **`runprov.env.v1`** | no |
| `--can-check` | nothing at all | `runprov.env.v1` | vacuously |

**Two of four, and the two that passed are the two a reader would have sampled**: the mode with
the dedicated builder, and the mode whose shape the boolean's `else` happens to name. The rule
broken is the one `RENDER_SCHEMA` was introduced for — *"a consumer parsing the failure path is
parsing a document it has never seen"* — and `--can-check` was harmless only while it had no key
set of its own to be wrong about, which this release ends. The selector is now **derived from the
argv** rather than passed in at each refusal, so a fifth mode cannot be added without choosing;
`env.digest_refused` and `env.answerable_refused` join the other two, each built through the real
builder. Four of four, measured.

**And the preflight's verdict and its page were one expression apart from disagreeing.** `_env`
returned `0 if first.package_set.value else 2` while the page asked `value is not None`, so a
`Field("")` would have printed `yes` beside exit 2 — the two-instrument failure [ADR-0024 R-23]
names. Both now read `Field.known`, and the exit code is built in the payload and read back out of
it, which is `--digest`'s arrangement one branch down. No constructor produces an empty value
today, which is exactly why it would have been found by a reader rather than by a run.

### Tested — the refusal-shape rule now has a guard, over all four modes instead of one

`test_every_env_answer_shape_REFUSES_in_its_own_shape_too` drives an answering and a refusing
invocation for each of `env`'s four shapes and asserts the schema, the key-set equality and that
the refusal says so. **Its population is the module's own `*SCHEMA` constants and the scope line is
an EQUALITY**, so a fifth answer shape fails here by name on the day its constant appears — the
previous guard named `--render` while the rule held for every mode, which is this project's most
repeated defect shape. Three controls, each measured: restoring the `--digest` mismatch reds it
with the schema diff; deleting one pair reds the scope line; and deleting the `env --can-check`
shapes row reds the collision guard's `*SCHEMA` equality.

`test_the_preflight_PAYLOAD_states_each_subject_AS_FIELDS_and_carries_R13s_LOCK` holds the new
shape, both arms of the lock row — archived, absent, and an entry recorded by blob id that `_lock`
declines — and an absent subject beside a present one, because *"a mutation making every row read
`yes` SURVIVED, on one test"* and a payload whose rows all read the same way is that mutation
again.

**AND THE `--digest` MISMATCH WAS NOT UNGUARDED — IT WAS PINNED.** The fix came back RED from the
gate, on a test that had asserted the defect:
`test_the_env_command_refuses_every_OPERAND_it_cannot_resolve_and_says_which` ended
`assert answer["cannot_check"] and answer["schema"] == runprov.env.SCHEMA` — the COMPARISON's
shape — on a refused `--digest`. **The mechanism is visible in its own comment**, which names the
subject as *"exit 2 carries the shape [ADR-0017 R-15]"*: R-15 is about a payload EXISTING, and the
schema beside it was written as whatever the implementation emitted rather than as what the rule
requires. **An expectation copied from the output under test cannot disagree with it** — it reads
exactly like a verified one, and it is a regression test for the bug. Swept the population that
shape lives in, all **30** `["schema"] ==` assertions in the suite: **one instance, that one.** The
only pre-existing refusal-shape assertion that was right is `--render`'s, which is the mode that
had the dedicated builder. `gate`'s two shapes are recorded as **unexamined, not clean** — its
refusal path needs a policy and a history and emitted no payload in a bare directory.

**Two guards disagreed about their population and that is why the fourth shape was invisible.**
The markup-in-payload guard is keyed by COMMAND and allows `env` exactly one invocation, so three
of its four shapes are unmeasured there; the collision guard carries a row per SHAPE and gained
`env --can-check`. The markup guard's comment stated that `--can-check` *"prints its page and never
looks at the flag … Filed, not fixed here"* — true when written on 2026-10-31, false the next day,
and held by nothing. Rewritten to say which guard covers which shapes rather than to repeat a
sentence about the build.

### Changed — the hosted matrix no longer runs on a label that can move without a commit

**All eight `ubuntu-latest` sites now name `ubuntu-24.04`**, across `test.yml` (the `lint` job,
the matrix axis, the `3.13` `include`, the `build` job), `publish.yml` (all three jobs) and
`dco.yml`. **The target was not chosen from documentation** — GitHub's own docs and the
`runner-images` README still printed the pre-migration mapping — but read off this repository's
own green run: `dd27b7b`, job `test (ubuntu-latest, 3.12)`, `Image: ubuntu-24.04`, version
`20261025.353.1`. The pin therefore freezes the image the matrix had already passed on and
changes nothing about current behaviour. GitHub announced `ubuntu-latest`'s migration to Ubuntu
26 across 2026-10-19 to 2026-11-19 (`actions/runner-images#14748`), and `macos-latest` has
already moved under this repository once, to macOS 26.

**Why a label and not a convenience.** Every other input to CI here is pinned so that a red
belongs to a commit: actions by SHA, `ruff` and `mypy` by version, the interpreter by
`python-version`, the build front-end by `build==1.6.1` and `twine==7.0.0`. A floating label was
the one remaining input that could change with no commit, no diff and no author — and
`publish.yml`'s `build` job is the one whose bytes PyPI freezes.

**It pins the OS, not the image, and that limit is stated rather than implied.** Images are
rebuilt weekly and no label can request an older build, so a new 24.04 build still arrives
unannounced. This bounds the environment; only a container image would reproduce it.

**`macos-latest` and `windows-latest` are pinned too, to `macos-26` and `windows-2025`**, off
the same green run: `Image: macos-26-arm64` version `20261026.0455.2`, and
`Image: windows-2025-vs2026` version `20261021.278.1`. No label in any workflow now floats, so
the section heading above is a statement rather than an aspiration.

**The image name is not the label, and for these two that mattered.** `ubuntu-24.04` happens to
be spelled identically as an image and as a label; neither of the others is. `macos-26-arm64` is
not a label at all — the arm64 macOS 26 label is `macos-26` — so pinning to the measured image
name would have failed at dispatch. `windows-2025-vs2026` IS a label, which is the worse case:
GitHub's migration changelog calls it "meant for testing only" and says that after the June 2026
migration it points at the `windows-2025` image, so pinning to it would have frozen a
transitional alias instead of an OS. Both labels were confirmed against two independently-keyed
sources, the `runner-images` README table and GitHub's hosted-runners reference.

**macOS carries an architecture in the label, not only a version.** `macos-26` is arm64; the x64
macOS 26 images are the separate labels `macos-26-intel` and `macos-26-large`. So `macos-latest`
moving could move the ISA, which is a larger unattributed change than a version bump, and
`macos-26` holds the architecture that was measured green.

**One bit was not measured before the commit, and is named rather than glossed.** The green run
resolved `windows-latest`, not `windows-2025`. GitHub's changelog states both migrated to the
VS2026 image by 2026-06-15, but `win25` and `win25-vs2026` are still both rebuilt weekly — four
releases each in the last month — so the two labels carrying different images is not impossible.
It is harmless either way here, since no step invokes a C toolchain.

**Settled by the pin's own first run, 41331118843, green on 8 of 8.** `windows-2025` resolved
to `Image: windows-2025-vs2026` and `macos-26` to `Image: macos-26-arm64`, so neither label
diverges from what `-latest` was serving and GitHub's changelog is accurate about both.

**And that run demonstrated the OS-not-image limit within the day, rather than leaving it an
argument.** The Windows image came back as build `20261030.294.1` against the `20261021.278.1`
this pin was measured on — a newer weekly build of the same OS, arriving under a *pinned*
label with no commit. That is precisely what the paragraph above says a label pin cannot stop,
and it happened on the first run after the pin. `macos-26` came back on `20261026.0455.2`, the
same build as the measurement.

**The pin degrades loudly, which is what makes it safe to leave.** A retired label is terminated
with an error after weeks of scheduled brownouts, never remapped to a newer image; and the one
route by which that could be absorbed quietly — a self-hosted runner carrying the label — does
not apply, because this repository's runner is registered `[self-hosted, Linux, X64, local]` and
matches no version label.

**A derivation had made the label's SPELLING load-bearing, and the naive pin would have left two
guards unsatisfiable at once.** `test_the_ci_sections_legs_are_the_legs_the_workflow_ACTUALLY_DECLARES`
mapped a leg to the README's prose with `removesuffix("-latest")`, which is a silent no-op on a
pinned label — so it produced the expected string `ubuntu-24.04 3.10` against the README's
`ubuntu 3.10`. **And the README could not have been edited to satisfy it**, because that test's
row pattern captures `[A-Za-z]+`, so rewriting the rows makes them stop matching and fails the
non-vacuity check instead. Measured over 8 labels GitHub actually serves, the suffix rule is
wrong on 5 and right on 3 — all three of them floating. Three call sites now share one
`_platform()` definition, held by
`test_a_runner_label_resolves_to_its_PLATFORM_pinned_or_floating` with the superseded rule as
its control. One consequence worth recording: the README's own description of that guard, which
says it would name `ubuntu 3.14`, stays true under the general rule and would have become false
under the suffix rule — and it sits in a correction blockquote, the one bucket `tools/claims.py`
is instructed not to resolve.

### Tested — an `include` whose label drifts from the axis ADDS a leg instead of modifying one

**Measured on the half-finished edit, which every floor guard called clean.** Pinning
`test.yml`'s `os:` axis while leaving the `3.13` `include` entry on `ubuntu-latest` expands the
matrix to **seven** legs: a real `ubuntu-24.04 / 3.13` leg with the coverage floor ON, which
cannot reach 100% and is therefore permanently red, beside an orphan `ubuntu-latest / 3.13, off`
whose exemption modifies nothing. `include` is not append — an entry matching an existing
combination modifies it, and one matching nothing adds a leg.

`test_only_the_two_legs_that_cannot_reach_the_floor_turn_it_off` stayed green on that tree,
because it reads the `include` entries and finds the exemption it expects.
`test_every_leg_that_cannot_reach_the_floor_says_so` stayed green, because it flattens the
matrix to a set of bare strings and never asks whether an entry matched anything. The only
assertion that noticed was a leg-count non-vacuity line thirty thousand lines away, written for
another purpose — **a side effect is not a guard**.
`test_a_floor_override_MODIFIES_a_leg_the_matrix_actually_runs` now holds the mechanism
directly, keyed on the platform so that adding a leg for a platform the axis does not carry,
which is how macOS and Windows enter this matrix at all, stays legal. Demonstrated red on the
partial edit and green on the finished one.

**Two more guards had the label's spelling load-bearing, and they failed in opposite
directions.** `test_no_workflow_anywhere_lowers_the_coverage_floor_outside_the_stated_exemptions`
allowed `{"os": "windows-latest"}`, so pinning the label would have turned the Windows leg into
an offender — **loud**. `test_every_leg_that_cannot_reach_the_floor_says_so` gated its own scope
on `legs & {"3.13", "windows-latest"}`, so pinning would have emptied the Windows half of that
intersection and left the guard checking the 3.13 clause alone — **silent**, and its existing
`checked >= 2` non-vacuity line stays satisfied by the other clause. Both are keyed on the
platform now, and the silent one gained `seen == exempt_needed`: an exemption no leg carries is
a clause that examined nothing. Four controls, each measured: the old spelling on the pinned
tree now reds with `never seen: ['windows-latest']`; a token no leg carries at all reds the new
assertion on its own; deleting the Windows leg's `coverage_floor` still reds the primary
assertion; and the stale allowlist reds loudly. The tree was restored byte-identically after
each.

**That guard was renamed in the same pass**, from
`..._except_the_windows_leg` to `..._outside_the_stated_exemptions`: its name named one
exemption where its rule allows two, and the rule is the line this change edits — leaving the
name narrow beside a corrected rule is the "fixed in one place and never swept" shape this
repository keeps meeting. The new name carries no count, because a numeral there would need
maintaining by hand while the rule already refuses a third. Swept for the shape two
independently-keyed ways, since a name-keyed sweep finds only the names someone phrased
carefully: **names carrying an exception clause (10 of 1505 tests) and literal multi-case
collections under a bounding name (4 of 1505)**. Nine of the first ten use "but" in ordinary
English rather than to enumerate cases, and three of the four hold accumulators or probe tables
their names do not enumerate — so both passes converge on this one instance, which is the only
one either found.

### Fixed

**ADR-0016 R-12's `sha256sum` recipe named a culprit its own evidence cannot identify, in
three shipped places at once.** Its break line read `echo "line $n breaks the chain (line
$((n-1)) changed)"` — in `README.md`, in the ADR, and in `runprov/chain.py`'s module docstring.
R-10, three screens above R-12 in the same file, had been **amended twice to take exactly that
clause out of the command**: once after Audit E (E-07), for naming a line that does not exist
when the first line of a history is deleted, and once after Audit H (H1-4), for accusing lines
that are byte-for-byte what the original held. Both corrections reached the command and neither
reached the recipe. `README.md` also contradicted itself within one screen — *"a break names the
GAP between two lines, never a culprit line"*, then the recipe, naming one.

**Nothing had ever executed the sentence.** R-12's test wrote its own loop with `echo "BREAK
$n"` where the published line stands, so the recipe was checked for DETECTION and its message
was read by nobody, while the test's docstring said it ran the recipe printed in the ADR.
Re-measured against histories built by the real sink, the old message reproduced both audit
findings exactly. The break line now reads `line $n: prev does not match what precedes it`,
which is true at *n* = 1 and names no cause, and all three copies carry it.

**Three tests replace the one.** The recipe is extracted from the ADR and executed, its message
asserted by exact text; R-10's two amendment cases are asserted against the shell; and the six
working lines are held identical across the ADR, the README and the module docstring, with the
`done < …` redirect left as each site's own. Both documents now also say, where they print the
recipe, that it reports by output and never by status — it exits 0 whether or not it found a
break, so `sh check.sh || abort` is a gate that cannot fail — and that property is asserted too.

**`impact` printed a digest it could not accept back, and said *"no recorded run read these
bytes."* at exit 0 — the one reading its own docstring forbids.** The page heads itself with the
digest cut to 16 characters. The operand pattern takes `[0-9a-f]{16,64}`, so the cut value was
accepted as a digest and then compared with `==` against full 64-character keys. It matched
nothing, and an empty result from this command is explicitly not allowed to read as *"a green
light to overwrite a reference"*. **A quoted digest is now a PREFIX CLAIM**, resolved against the
digests the history knows.

**This is the SECOND INSTANCE OF A CLASS ALREADY REPAIRED, and the rule was reused rather than
rewritten.** `env --compare` had the identical defect — found 2026-10-26, fixed by
`pkgset.identifies`, whose docstring says *"a quote is a PREFIX CLAIM, not a string"* and *"the
width comes from the operand"*. That repair landed at its own site and the class was never swept.
The sweep is one pattern, `[0-9a-f]{` over the package: **exactly one command takes a
digest-shaped ARGUMENT**, so the class has two members and both are now closed.

**A quote identifying SEVERAL digests is refused at exit 2, never resolved** — picking one would
answer a question the reader did not ask, which is the same failure direction as the empty result.
A full 64-character digest still compares exactly, and nothing here widens what a digest is.

**And the first draft of the repair resolved against run uids.** It matched the quote over
`consumers` *and* `outputs_by`; `outputs_by` is keyed by **run uid**, which is also hex, so a
16-character quote could have prefix-matched a run and answered about it instead of a file. The
test written to reach the refusal branch is what found it — a branch that cannot be reached
cannot be trusted to refuse.

**AND THE OTHER HALF OF THE REPORT WAS DECLINED: `impact <path>` hashes the raw digest only, and
that is correct.** It was reported alongside the
above as a defect — a CRLF copy has an equal `content_sha256`, a different raw digest, and
`impact` on it reports no reader. But the question this command asks is *"if I change the bytes
that are there, what breaks?"*, and the copy is a different file that no recorded run read, so
nothing breaks. The three-key index in `_lineage` exists *"because preferring one and falling back
compares two different keys and invents orphans"* — **graph integrity across record shapes, not a
claim that content-equivalent files are interchangeable.** Changing the path branch to fall back
to the content digest would answer a different question without saying so.

**The claims report called a bucket *"permanently unverifiable"* and it is not — the word was
doing the work of a check.** `tools/claims.py` sorts every documented number into BOUND,
CLASSIFIED, HISTORICAL or UNACCOUNTED, and anything in HISTORICAL cannot fail. Measured
2026-10-28: figures in that bucket were re-measured against the trees they name, in about two
minutes each. A bucket nothing can fail is one nobody re-opens, so the claim is narrowed to
**"examined and found NOT CHECKABLE BY ANYTHING IN THIS REPOSITORY"**.

**It is now stated ONCE, as `_HISTORICAL_MEANS`, and referenced** — because the first attempt
changed three of four sites and missed the closing summary, so a single run described one bucket
two contradictory ways, 131 lines apart. **A phrase grep could not find the fourth site, because
the phrase is split across two source lines** (`"examined and permanently "` then
`"unverifiable."`), and the repair's own explanatory quotations then camouflaged the miss. Sweep
by the family word, never by a phrase; and this file's own rule — *a claim stated once and relied
on in N places is N unguarded claims* — is what removes the class rather than the instance.

**And the first draft cited a figure that is not in the bucket.** It named *"32 of 55 steps
covered"*, which was wrong and had shipped — but which lived in `runprov/environment.py`'s
docstring, while this bucket classifies lines of audited markdown only. Claim and quantification
were different sentences, in a note about that very defect.

**The repository already held the true sentence** and this file had dropped its qualifier.
`README.md` says: *"Nothing in this repository's gate can check a path outside it, so these
figures are permanently unverifiable **here** and are dated rather than asserted."* Renaming a
claim to what it actually holds is a repair, not a retreat; the arithmetic is untouched, and both
digests and all three ratcheted counts are unmoved.

**And a category with no declared reason was unguarded, in both directions.** `_HISTORICAL`'s own
docstring requires a category *and* a subject, *"because a category alone is an excuse with a
label on it"* — but nothing held the categories to `_WHY_HISTORICAL`. `report()` prints its
per-category summary by iterating the declarations, so an entry carrying an undeclared category
is **silently dropped from the summary while still lowering the residue**, and the reason it
gives is printed nowhere. Measured by planting one against a real README line: full suite 1608
passed, 27 skipped, rc=0 — nothing noticed.

Both directions are now asserted, quantified over the two tables' own keys rather than over any
list, **and never over a count — which is what makes them survive a baseline regeneration.** The
shape that matters: an undeclared category on an unaccounted line *does* go red on the old tree,
but on the COUNT assertion, naming the number instead of the category — and doing what that red
tells you to do (`ci.py claims-baseline`) turns it green with the undeclared category still live.
The documented remedy laundered it.

**Two more assertions beside them, because the key sets cannot see every shape.** An entry with a
category but an empty SUBJECT makes the report print a label with nothing after it, closing the
other half of the docstring the guard quotes. And `report()` selects a category's rows by the
substring `f"{category} —"`, so a category whose name is a suffix of another counts its
neighbour's rows: planted, the summary accounts for **88 rows under a header saying 68**, and both
key-set assertions stay green. The summary's arithmetic is now held against `survey()`, the same
source `report()` and `counts()` both read. The real repair is for the summary to carry the
category as a field rather than match it as a substring.

Every assertion was shown to fail before it was kept: each plant rc=1 naming its own offender,
beside a void control rc=0 and a byte-verified revert.

**`environment.py`'s module docstring made three claims about the predecessor corpus and all
three were wrong — and they shipped, in the 0.9.0 wheel and sdist.** The docstring justifies
content-addressing by citing a measurement of the sibling pipeline's pip-freeze corpus.
Re-measured 2026-10-28 against that corpus:

* ***"32 of 55 steps covered"* joined two populations by a sentence neither supports.** 55 is the
  distinct `- step:` names in that project's `transformation_log.yml`; 32 was the distinct
  filename stems — and not even stems of SCRIPTS, because it keeps the `_vN_` token, so one
  script at three versions counted as three. Under one normalisation rule that leaves no residue
  the corpus holds **27 scripts, of which 16 are exactly a step name** and 11 are plotting or
  repair scripts that are not steps at all. The honest form is a bound: **at most 27 of 55, and
  16 demonstrably.** 16 is the figure stable under every rule tried, so 16 is the one printed.
* **The filename pattern was stated as `requirements_<script>_v1_<timestamp>.txt`.** The literal
  `_v1_` holds for **54 of the 87**; the rest carry v2, v3 or v4, and six carry no version token.
* **And the worst, because it is the sentence the paragraph used to make its own argument:**
  *"the per-script copies got this right with `sys.executable -m pip`; the shared one, the one
  that was never called, did not."* **Five of the per-script copies run the same bare
  `["pip", "freeze"]`**, and those scripts' snapshots are among the 87. A rationale that cites a
  neighbour is the hardest kind to re-examine, because the neighbour sounds like it was
  consulted. Nobody opened it.

The log is now named **by digest**, because the denominator depends on which copy is read: one
copy has 300 entries and 55 distinct steps, a sibling copy 295 and 50. The README carried the
same sentence and is corrected with it; the forensics stay in the docstring and the README points
at them, because an earlier draft put the full measurement in the README and **raised the
unaccounted claim count by two** — one claim spanning four lines while an exemption matches one.
Extending the exemption table to cover that prose would have been the wrong repair.

**The identity `env --digest` prints could not be fed back to `env --compare`.** It printed
`<algorithm>:<digest cut to the display width>` — the form ADR-0024 R-16 calls quotable, *"what
goes in a methods section, a data-availability statement or a review report"* — and that value
returned **DIFFERS at exit 1 while printing the two digests as identical**, because the
comparison was `==` over the full digest and the operand carried the cut one. The one value this
package tells a reader to quote was the one value that could never match itself, and the failure
direction is the one R-17 exists to prevent: **a reviewer reads a correct rebuild as a failure.**

* **A published quote is now a PREFIX CLAIM, and the width comes from the operand.** Twenty
  characters compare over twenty, sixty-four over sixty-four — so two full digests still compare
  exactly, and nothing here widens or narrows what a digest is.
* **`pkgset.MIN_IDENTIFYING_CHARS` is a floor, and it is deliberately NOT `DIGEST_CHARS`.** That
  module's own rule is *"a display width, never an identifier width"*; binding the two would let
  a decision about how wide a digest PRINTS silently re-decide which published citations are
  still accepted. The two are free to be equal and **nothing asserts that they are** — what holds
  them compatible is a round-trip test, which is a measurement rather than an assertion between
  two constants and so cannot be satisfied by both drifting together.
* **A quote too short to identify anything is refused by name**, rather than reported as a
  difference: *"this is not enough of a digest to tell"* and *"these environments differ"* are
  different answers and only one of them is true.
* **And the display says when it cannot show the difference.** Two digests agreeing over the
  shown width printed one value twice beside a verdict of DIFFERS — the verdict and the evidence
  contradicting each other, with the evidence being the half a reader can check. The width stays
  one decision; a sentence is added, only when it is true.

**The guard is a ROUND TRIP, and it had to be**: every existing test constructed its own operand,
so each agreed with itself and none could see this. The new one takes the string from the
producer and compares it against the identity that produced it — and it carries a vacuity
assertion, because an earlier draft used the test helper's fake digest, which is built at the
display width, and compared sixteen characters against sixteen while the defect was live.
Measured both ways with `tools/bench.py`: reverting the prefix comparison and deleting the
disclosure sentence are each CAUGHT, with control 6 confirming the changed statement ran.

Found by a reviewer attacking the article's prose rather than the code.

### Added

**`runprov env --render requirements|conda|uv` — the recorded environment as something you can
install.** ADR-0020 R-1..R-10, the last of `env`'s work. Four of its requirements were corrected
before a line was written, by reverifying the specification against what the record actually
holds:

* **R-5 claimed the record holds the names of distributions it could not identify. It does not,
  and must not.** Only `len()` of that list is recorded, and what the list holds is a filesystem
  path from the recording machine — exactly what the committed-identity guard refuses and the
  corpus leak scanner exists to catch. The output states the count and says the names are
  unavailable by design.
* **R-2 did not say what happens when the caller asks for a form the archived lock is not.**
  Rank 1 is the lock's own bytes when the forms agree; otherwise the list comes out with the lock
  named, digested and located, declared a floor beneath it. Refusing was rejected — a reviewer
  who needs a `requirements.txt` out of a `uv.lock` project has a real question.
* **R-8's "the form the recorded manager implies" was not a function**: `manager.detected` is a
  LIST, and `["uv", "venv"]` is the ordinary case. It is a precedence table now, and a recorded
  manager with no entry in it refuses by name rather than falling through to a last `else`.
* **R-9's "never writes into the project" would have refused your repository**, which is where a
  `requirements.txt` belongs. The store is owned by containment and the history by identity, and
  `--force` reaches neither.

**`--render` carries its own schema**, `runprov.env.render.v1`, because a rendering answers a
different question from a comparison — and because the refused shape of an invocation must match
the shape it answers with. Both are built through one builder, so the key sets cannot drift.

**And `--digest --format json` carries one too**, `runprov.env.digest.v1`, built by
`env.digest_payload` beside the other two and carrying `cannot_check: null` like them. It was a
dict literal assembled at the emission site in `__main__.py` with **no `schema` key at all** —
and that is not a weakly-checked shape but an **unreachable** one, because every guard this
project has over answer shapes finds them by collecting module-level `*SCHEMA` constants. It was
about to freeze at 0.10.0 with nothing able to see its key set. A new floor asserts that no
`json.dumps` call in `__main__.py` is handed a dict or list literal; the docstring says what that
floor does **not** cover, which is assembly rather than emission, one file rather than the
package, and the `json.dumps` spelling rather than every route to JSON.

**Both export vocabularies now carry the environment, which neither did.** ADR-0027, accepted.
Measured before it was built: `export.py` mentioned the environment **nowhere**, so a record
deposited at Zenodo or handed to a reviewer through RO-Crate or PROV said what was read and
written and nothing about whether the environment could be checked. This was scheduled as
*"nearly free — put the digest into export"*; there was no environment there to put a digest
into, and neither vocabulary has an environment concept.

**In RO-Crate it is a `PropertyValue` referenced through `additionalProperty`** — a property of
`Thing`, so nothing is invented. Inventing a `SoftwareEnvironment` type would be the well-formed
lie: a validator accepts it and no consumer can resolve it. It is **not** `sha256`, which on a
crate entity is a promise a validator checks against bytes on disk, and this digest is over a
canonical rendering rather than over a file.

**In PROV it is an entity related by `prov:used`**, which the standard defines as the beginning
of utilizing an entity by an activity — and a run utilizes the environment it ran in. The
narrower gloss in `to_prov_json`'s docstring, *"`used` (a run read a file)"*, was true of the only
entities that existed when it was written and is **widened in the same commit** rather than worked
around.

**Deduplicated by digest, and that is a feature:** two runs in one environment share one node, so
an export now **shows which runs shared an environment** — the capture-once-per-distinct-environment
property, legible to an outside tool for the first time.

**What is deliberately refused:** the package list, which lives in the content-addressed sidecar
rather than in the record; recomputation for a record written before the digest existed, because a
derived view that recomputed would answer differently depending on the machine it was rendered on;
and any claim that the environment *caused* the outputs, which PROV would allow and the record
cannot support.

**`runprov env` — can someone else check this environment?** ADR-0026, accepted and built. Three
questions of one object: `--digest` prints the quotable `runprov.pkgset.v1:<hex>` identity for a
methods section, `--compare` answers whether two environments hold the same packages, and the
default `--can-check` says what can be answered from what is actually here before anyone tries.

**A comparison of two records needs neither environment present** — the case a journal referee or
an external auditor is in, holding two submissions on a laptop with neither installed. Operands
are a run name or uid, the reserved word `here` for this environment, or a published identity
string; **none is inferred from its shape**, and `here` colliding with a run actually called that
is a refusal naming both readings rather than a silent choice.

**Three independent verdicts — package set, interpreter, host — and the exit code is keyed on the
package set alone.** A host difference is reported and is never the finding, because it is a fact
about where the reader is standing rather than about whether the environment was rebuilt
correctly. **`diff` reported this very pair as `blocked` until now.**

**Nothing is excluded by default and the expected difference is named.** Across nine released
versions the recorded package-set digests are nine distinct values and exactly one once `runprov`
itself is excluded, so a reviewer who installs runprov to check a record differs by one package
every time. When the recorder is the whole difference the output says so and names `--ignore`; an
ignore is printed, carried in the payload, and reported when it matched nothing; and under an
ignore **no recorded digest is quoted**, because a digest covers the excluded name too.

**Where the packages cannot be named, that is declared rather than left to silence.** Naming them
needs both snapshot bodies, and a record that travelled may have neither — so the comparison
reports the digest pair, says which side it could not open, and says that whether the only
difference is the recorder **cannot be determined**. Silence about an unavailable diagnosis is
indistinguishable from that diagnosis coming back negative.

**A record that disagrees with its own sidecar is neither believed**, and a digest absent from a
record is **recomputed from the body and labelled as recomputed** — which is what makes all nine
corpus versions comparable today, none of which wrote a digest. The corpus recipe exercises
exactly that path, so it would redden the day the canonicaliser stopped reading an old body.

**Capture records a host-independent package-set digest beside the host-bound one**, as
`snapshot.package_sets`, a map keyed by the algorithm's name. A reader looks the digest up BY the
form it implements, so being handed one computed under another form is impossible rather than
merely discouraged, and a record written during a transition can carry both. It reaches the
history projection too without a second edit, because `run.py` projects the snapshot record
wholesale rather than re-listing its keys.

**A body the canonicaliser refuses is recorded as a REASON and breaks nothing.** `pkgset` refuses
a body it cannot reduce, because a verifier that guesses is worse than one that stops — but a
recorder must not stop. Left to propagate, that refusal reached `environment_snapshot`'s
`except Exception` and would have **collapsed the whole block to `{"error": …}`**, losing the
path, the host digest and the package count over a field that did not exist last week. So
`package_sets_unavailable` carries the reason and everything else survives. Three states a reader
can tell apart: the digest, the reason there is none, or neither — which means the record predates
the field.

### Fixed

**`env`'s compared map was a SECOND, hand-written definition of what a canonical package entry
carries, and it was lossier than the digest it is checked against.** `pkgset.canonical_text`
writes `conda <name> <version> <build>`; `env._comparable` re-joined the version and the build
by hand and rstripped the result, so the named view inherited neither the canonical form's
equivalence classes nor its collisions. *The digests agree* and *the named sets agree* were one
question by **maintenance** rather than by construction, and ADR-0026 R-12's first sentence is
the claim that rested on it. Measured through `compare`, on two records each of which is
self-consistent: a conda half of `('1.21', 'x')` against one of `('1.21 x', '')` digested
differently and rejoined identically — **exit 2, *could not look***. So did `('0.7.17', ' ')`
against `('0.7.17', '')`. Both are **exit 1, an ordinary difference**, now.

**The repair is one definition — `pkgset.canonical_entry`, called by `canonical_text` and by
`_comparable`.** Byte-identity is by string algebra rather than by sampling, `" ".join((v, b))`
being `f"{v} {b}"`, and it was measured anyway: over 45 synthetic bodies spanning every awkward
spacing of a version and a build, the released `canonical_text` and the new one moved **0**, and
the nine frozen released-snapshot digests are unchanged. Dropping that function's last field
moves **all nine at once**, which is what shows the freeze reads it.

**Comparing a `(canonical, display)` pair instead was measured and refused.** Pair equality is
the intersection of two kernels and so is strictly finer than canonical equality: conda halves
of `('1.21 h5', '')` and `('1.21', 'h5 ')` render **one** canonical line, so the digests agree,
and the pair form returns exit 2 where the shipped code returns 0 — a new false contradiction in
place of the one being removed. The display is derived one layer out, in `_named_difference`,
and **per manager**: `_PIP_ENTRY`'s version group is `(.+)`, so `numpy==1.0 ` parses to `'1.0 '`
and a uniform `rstrip` would have moved the pip half's display to suit the conda half's.

**Disclosed, because it is what this was decided on.** No conda-produced input distinguishes the
two forms — conda's version grammar admits no spaces, so every discriminating input needs an
anomalous `conda-meta`. This is one definition and a future-proofing, not a reachable bug. **And
it retires the reachability example** `119a078` put into four places: this file, ADR-0026,
`env.py` and the test. All four say the example is retired and none of them replaces it with a
claim in either direction.

**The first form of this repair made a real difference print as no difference, and the display
now has two rules rather than none.** Carrying the canonical entry into the comparison means
`_shown` drops, for display, three things the comparison DID compare: the manager, the canonical
name and conda's empty build. Measured: the pair above printed
`version     conda:samtools  1.21 x -> 1.21 x` — exit 1, and a line telling a reviewer to change
nothing. **Rule 1**, tested first: where the two shown halves are EQUAL, the line falls back to
the two canonical ENTRIES, quoted, because quoting equal halves discloses nothing. **Rule 2**:
where either half begins or ends with whitespace, both are quoted — `numpy==1.0 ` parses to
`'1.0 '`, and `1.0  -> 2.0` offers a difference a reader cannot see. The same one-value test
quotes an `only in` line.

**Neither rule subsumes the other, which is why there are two, and it was measured rather than
argued.** The conda collision carries no edge whitespace once `_shown` has rstripped it, so rule
2 alone does not fire on it; the pip look-alike is not a collision, because its halves differ, so
rule 1 alone does not fire on it. **The trigger is the SHOWN value and never the entry's tail**:
an empty conda build is common and its entry ends in a space, so keying on that would quote
`1.21 -> 1.21 h5`, an ordinary line. The three ordinary rows are byte-identical to what shipped,
and so are the suite's eight pre-existing difference-line assertions.

**A derived guard holds the property rather than the cases.** Over a product of awkward spacings
— 25 conda halves and 5 pip versions, **310 pairs, 307 difference lines** — every pair the
comparison calls different must print two halves that are not equal. Measured distribution: 175
ordinary, 17 through rule 1, 115 through rule 2, and **3 pairs print nothing at all** because
their two halves render ONE canonical entry, which is the equivalence class the comparison now
inherits from the digest. An independent recount from the raw halves finds **20** pairs that
could lose their difference to the display, and 17 + 3 closes against it.

**One residual, declared and deliberately not repaired.** A pair differing in BOTH the build text
and its trailing whitespace — `('1.21', 'h5 ')` against `('1.21', 'h9')` — fires neither rule and
prints `1.21 h5 -> 1.21 h9`. That is **truthful but incomplete**: it names the `h5`/`h9`
difference and not the space, so a reviewer who repairs only what the line names still gets exit
1. Understatement is not contradiction, and widening the matcher to reach it would quote ordinary
lines for a case nobody has met. It is stated at the guard and pinned by an assertion, so
widening it later is a deliberate edit rather than a silent one.

**`env`'s recorded-against-recomputed refusal was the last package-set display width spelled as
a number, and the guard that landed with the binding could not see it.** That message prints two
package-set digests through locals called `recorded` and `recomputed`, both cut by a literal
`[:16]`; the sweep holding every other such site classifies a slice by its sliced expression
naming the package set, or by an `algorithm` standing beside it in the same f-string, and
neither reaches a local called `recorded`. Both now read `pkgset.DIGEST_CHARS`. **Measured: the
rendered message is byte-identical, and loses a character under `DIGEST_CHARS = 15`** — so the
constant is read rather than decorative. `runprov/env.py` falls from 6 literal `[:16]` to 4, and
the four left are an archived lock's sha256 and the host digest, which are different quantities.

**The sweep gains a third classifier, and the general form of it is refused by measurement.** A
slice inside an f-string handed as `Field(absent=…)` is a reason a person reads; `export`'s
crate `@id` and PROV entity key bind their f-string to a local used as an identifier, are
deduplicated by digest, and must never move. That is the whole discriminator, and it needs no
dataflow. **Keying on "any keyword argument" instead — or on "any reason-bearing keyword" —
turns the guard red naming `__main__.py`'s `cannot_check=`, which cuts a `run_uid` to 12**: a
different quantity at a different width that the widened guard would demand be respelled. So
the keyword is one name, held against `runprov.env.Field`'s own dataclass fields rather than
against a second copy of the string, and renaming the field reddens this instead of silently
emptying the classifier. What it identifies is a POSITION and not a subject, and the guard says
so: of the 12 `absent=` arguments under `runprov/`, exactly 2 carry a slice and both are this
digest.

**Stage 3's mutation run over `env` closed twelve gaps, nine of them in one sitting.** Eighty-five
units derived from the diff; **84 CAUGHT and one verified equivalent**, after the twelve that
survived were given the tests they were missing. What survived has a shape: the feature was
tested on its happy paths and its key sets, and almost nowhere on its refusals. Among them --
bare `runprov env`, exercised by **no CLI test at all** while eighteen named a mode explicitly;
ADR-0007's *could not look* arm of the preflight; ADR-0026 R-5's rule that no operand is inferred
from its shape, whose only test used a string that carries the family prefix it was meant to
check for; a `--ignore` that could have turned every comparison into agreement; and an archived
lock recorded **with an error** being quoted as the better answer.

**And one class now has two instances in two sittings: a fact rendered twice, with one rendering
asserting its VALUE and the other only its PRESENCE.** Last time the PROV digest; this time
`cannot_check`, whose key is in the cross-command declaration table and whose value was in no
assertion. The detector is a mutation that changes a value without changing a key -- every
key-set guard stays green by construction, so nothing else can see it.

**`env`'s own docstring claimed three things that are no longer true.** That the mode group is
`required`, that `env`'s rendering half is not built, and that no honest default exists yet --
all three falsified by **this project's own next two commits**, none of them by a change to that
function. `--can-check` is the default and bare `runprov env` describes what can be answered from
what is here. A present-tense claim about the build, written inside the build, is a check waiting
to be written, and a reader reaches for a function's docstring precisely when deciding whether it
still applies.

**`env --compare` could answer SAME while the two package-set digests differed.** `same` was
decided by the DIGESTS and the difference list was built from the MAPS, so where the two
disagreed the list won silently: no difference named, nothing blocked, **exit 0**. Found by
mutation — replacing `from_here`'s package-set digest with the HOST digest survived the suite,
because the maps still agreed and nothing read the digest it had corrupted.

**And the first repair was wrong, which measuring it is what showed.** Refusing the disagreement
outright accused an ordinary case: `Identity.packages` is a name-to-VERSION map while the
canonical form the digest covers is `conda <name> <version> <build>`, so two hosts resolving one
version to two builds carry **two digests over one map** and neither is wrong. Measured:
`samtools=1.21=h50ea8bc_0` against `samtools=1.21=hAAAAAAA_9` was exit 0 with an empty difference
list before, and a false refusal after. The compared map now carries the build, so *the digests
agree* and *the maps agree* are the same question — and the residual disagreement is a refusal
(exit 2) naming the contradiction, the rule ADR-0026 R-8 already held for one identity against
its own sidecar and nothing held across two. **It was written here, and in the code, and in the
test, and in ADR-0026, that no shipped source could reach the refusal; that was measured false on
2026-10-24.** The argument holds of each operand alone and the contradiction is between two: a
conda build string differing by a trailing space gave agreeing maps, because `_comparable`
rstripped, and differing digests, because `canonical_text` does not. All four sentences are now
in the past tense and no replacement claim is made in any of them. **That example is itself
retired as of 2026-10-25** — see the `[Unreleased]` entry above — and all four places say so. **ADR-0026 R-12 is added** to
specify both halves, and it records the wrong first repair beside the right one.

**And an `--ignore` that excludes nothing no longer buys that verdict.** The refusal was guarded
by `not ignore`, so **any** `--ignore` disabled it — `--ignore nothing-matches-this` over two
identities whose digests differ and whose maps agree returned exit 0 with nothing blocked, the
exact pair the refusal exists for. An ignore is now *in play* only where it excludes a real
difference: a name identical on both sides, or absent from both, changes neither map, so the
digests still answer the question the maps answer. An `--ignore` that does exclude a difference
is still exempt, because there the recorded digests legitimately cover a name the comparison no
longer does. The refusal reports the **digests'** verdict rather than `same`, which under an
ignore is the maps' verdict and made the sentence contradict itself.

**The two-way ADR guard caught the citation that paid for this, and its own prose was wrong.** It
said it read *"a module's top docstring"*; it has always read the whole module file, which is the
stronger claim and the one that fired on a comment deep inside `env.py`. The prose is corrected
rather than the scope narrowed -- a claim and its quantification have to be the same sentence.

**A test helper that could build an impossible state had a test written against it.**
`_env_identity` named its package-set digest after the LABEL, so every pair it built carried two
different digests whatever their packages were — a state no source can produce. One test asserted
that as its premise and read the resulting agreement as proof the named sets were consulted; what
it proved is that a wrong digest changes nothing. The digest is derived from the packages now.

**The exported PROV digest is asserted, and a mutation proved it was not.** Truncating
`runprov:package_set_sha256` to eight characters **survived the suite**: the test asserted the
entity's type, its algorithm, its `used` relation and the absence of a causal claim, and never
the one value an external tool reads — while the RO-Crate half of the same fact *did* assert its
`value`. **Asymmetric coverage of two renderings of one fact**, which no reading of the tests
would have shown, because both look thorough.

**`export` finds the snapshot block in one place rather than two**, which a mutation control
found rather than a reviewer: both readers opened with the same three lines, so an anchor on them
matched twice and the experiment was refused. Two copies of *find the snapshot in either record
shape* would have drifted by a whole case. **`diff._snapshot_of` is a third copy** one module
over, recorded here and not reached by this change.

**A typed truncation helper in `env`'s dimension renderer.** Two untyped lambdas in a conditional
expression, which `mypy` over the derived scope rejects as a call to an untyped function in a
typed context — and which reached `main` in a commit that should not have been green. The nested
function that replaces them reads better than the lambdas did. **The CHANGELOG entry belongs in
the same commit as the change and was not in that one either**, which is why this line is here
rather than in that commit: the guard holding it is topological over git history, so gating a
working tree cannot predict what the committed state will say.

**`diff` answers the packages dimension where it used to refuse.** `compare` reported a differing
snapshot digest as `blocked`, with the reason *"a snapshot digest covers the interpreter and the
platform as well as the packages, so it cannot say which of them moved"* — correct, and it meant
that **laptop-against-cluster, the pair ADR-0014's rejected alternatives name as "exactly the pair
this is for", answered *unanswerable*.** With a package-set digest on both sides the dimension now
reports `unchanged` for one package set on two hosts, naming in `examined` why the snapshot
digests differ, and reports a real package difference as a difference.

**And where it still blocks, it names which side cannot answer, in three distinguishable forms:**
the record predates the field and is repaired by re-recording; capture refused the body and the
writer's own reason is quoted, so the environment is what to fix; or the record carries a digest
only under a form this build does not implement, which is a version skew. **The third case is why
the field is a map** — a flat field would have handed this reader a digest computed under other
rules and compared it as though it were this one, turning a skew into a reported package
difference.

### Added

**`runprov/pkgset.py` — the canonical package set of an environment, and its digest.** ADR-0025,
accepted and built. One module, **importing nothing but the standard library**, so an auditor can
copy it out of an installed runprov or an unpacked sdist and run it in a container that has no
runprov in it: `python pkgset.py env-<digest>.txt` prints `runprov.pkgset.v1:<hex>`. The rest of
the package imports that module rather than carrying a second copy of the form.

**Three checks hold the property that makes it copyable**, because *copyable* is what an ordinary
refactor removes silently: one derives its intra-package import edges with the same resolver the
layering guard uses and requires none; one asks the interpreter whether every remaining import is
in the standard library; and one copies the file to a temporary directory and runs it under `-I`
with the repository nowhere on the path, because the static halves cannot see a package-level side
effect and a subprocess can.

**A collision of canonical names is refused rather than merged**, which was found by reverifying
the specification before building it: PEP 503 normalisation maps `zope.interface` and
`zope_interface` onto one name, `installed_packages()` keys its map by the raw metadata name, and
**keeping the last of two colliding entries made the digest depend on line order** — one
environment, two digests, contradicting the order-invariance the form promises. It refuses, naming
both versions, because the two differing is exactly why neither may be chosen.

**The form is frozen by nine committed digests**, one per released corpus version, so a change to
a single byte of it moves nine rows at once and names itself. A deliberate change is
`runprov.pkgset.v2` under its own key, never a new value for v1: a digest quoted in a paper cannot
be recalled.

**A pip entry written below the conda separator is now REFUSED rather than digested.** The conda
pattern matched `name==version` as a name, an empty version and a build, so `scipy==1.14.0`
appearing in the conda half parsed to `('scipy', '', '1.14.0')` and the digest then described a
package set that is not the one the body carries — the failure this module exists to prevent,
reachable through ADR-0025 R-6's auditor path for any externally produced or merged snapshot. The
build group is optional now, so such a line matches nothing and `parse` raises, naming it. **The
canonical text does not move**: a build-less `samtools=1.21` still renders `conda samtools 1.21 `
and still digests to `2b27745f94ef5cf7`, because the optional group yields `None` where it used
to yield `''` and that is restored at the one place it is read.

**The no-bare-`print` guard's exemption is DERIVED, and it is the CONJUNCTION of two properties
rather than one.** `pkgset.py` may print because it has no reporter to emit through: ADR-0025 R-6
requires it to be copyable out of an installed runprov and run as a file where no runprov is
installed, so it may not import `_report`. Both halves of that are computable — and **one of them
alone is wider than the cause.** *No intra-package import edge* qualified **seven** modules where
one earned it; five of those are ordinary library modules free to import the reporter whenever
they need it, and a bare `print` planted in `export.py` was not caught. The exemption is now
*runs as a file* **and** *has no intra-package import edge*, which is `pkgset.py` and nothing
else. The run-as-a-file census is held by an **equality** against the modules whose `__all__` is
`["main"]` — two independent spellings of one property — so a module cannot join the exempt
population by acquiring one of the two and not the other, which a non-emptiness assertion was
green for.

### Changed

**The cross-version corpus is now `env`'s test bed, with its three blind spots asserted as
counts.** Measured over all 27 records in all 9 corpus versions: every record carries the full
eight-key environment block, the content-addressed snapshot file is present at the recorded path
27 of 27, its body hashes to the recorded digest 27 of 27, and its filename equals that digest's
first sixteen characters 27 of 27 — with **nine distinct bodies**, so this is nine writers rather
than one file counted nine times. Every assertion was proved reachable by planting the defect it
is about and reading which assertion fired.

**And what it cannot reach is stated rather than left to look like coverage.** The scenario
installs two packages into a bare venv, so `lockfiles` is empty in 9 of 9, no body carries the
conda separator, and `n_unreadable` is 0 in 9 of 9 — **zero cross-version coverage for ADR-0020's
R-2 rank 1, R-7 and R-5.** Those three zeros are asserted as counts, so each announces its own
retirement: the day the scenario gains a lock file or a conda prefix the test goes red and names
the row of the ADR's table that has stopped being true. Nine green versions would otherwise read
as coverage of a feature with three untested branches.

**A documented hole in the decision-record guard is closed by declaration rather than by code.**
ADR-0017's status said *"a feature that is not built"* through the release that shipped it, and
the two-way GOVERNS check still cannot see that case: it exempts a `proposed` record from
declaring what it governs, and skips a record that declares nothing. ADR-0020 and ADR-0023
therefore declare `Applies to:` while still proposed, naming only a file that already exists —
measured in both directions, a planted module citing ADR-0020 reddens the check with the field
present and **passes with it deleted**. The reasoning is recorded at the guard, because the
obvious tidy-up is to remove a field the guard's own docstring calls exempt.

**ADR-0024 is added: an environment now has two digests, because one digest cannot answer two
questions.** The existing `snapshot.sha256` covers the whole rendered body — platform header
included — so it answers *"has this environment changed on this host?"*. A new
`snapshot.packages_sha256` covers a canonical package set and answers *"are these the same
packages?"*. Measured: identical package sets on x86_64/glibc2.35 and aarch64/glibc2.39 move the
first and leave the second alone. A reviewer, researcher or auditor is never on the original host,
so the comparison that matters to them was the one the package could not make.

**The snapshot body is not touched, and nothing already written moves.** The second digest lives
in the record and is recomputed from the body for every record written before the field existed —
all nine corpus versions included — because the body is content-addressed, its filename is its
digest, and 27 of 27 corpus records hash to the value they carry.

**The canonical form is specified as bytes so it can be recomputed without this package**, with a
domain separator (`runprov.pkgset.v1`), PEP 503 name normalisation, and a total parse in which an
unclassifiable line refuses rather than being dropped. **Reimplemented from the ADR text alone,
stdlib only, no runprov and no network, it reproduced all nine corpus package-set digests.** The
algorithm is named in the record, and the name freezes on release like `runprov.gate.v1`.

**The comparison takes one operand or two, and is never mandatory.** With one it asks whether
the environment standing here is the recorded one; with two it asks whether two records describe
the same package set, **which needs neither environment present** — the case a journal reviewer or
an external auditor is actually in, holding two submissions on a laptop with neither installed. A
published `runprov.pkgset.v1:<hex>` identity is a first-class operand, so a reviewer with only a
paper and the authors' record can answer the question. Operands are named explicitly and an
ambiguous one refuses rather than being inferred from its shape.

**The recorder's own version is the expected difference, and the output says so.** Measured over
the nine corpus versions: their package-set digests are nine distinct values and **exactly one**
once `runprov` itself is excluded — every other package is identical across all nine. So a
reviewer who installs runprov in order to check a record differs by exactly one package, every
time, and would read a correct rebuild as a failure. Nothing is excluded by default; when the
differing set is only the recorder the comparison says so in words and names the flag; `--ignore`
prints and records what it ignored, and reports an ignore that matched nothing.

**One implementation of the canonical form, stdlib-only, shipped in the distribution.** It is a
single module an auditor can copy out of an installed runprov or the sdist and run in a container
with no runprov in it, and the rest of the package imports that module. A guard asserts its
imports are stdlib-only, derived from its own AST. The earlier reimplementation-from-the-ADR
measurement is evidence the specification is sufficient, not a licence to keep two copies.

**`runprov env --compare` is specified for 0.10.0**, reporting three independent verdicts —
package set, interpreter, host — with the exit code keyed on the package set, so a container that
differs from the recording machine is reported rather than failed. ADR-0020 gains R-11 and R-12
for the surface; ADR-0023's R-11 and R-12 now cite ADR-0024 instead of restating its canonical
form. Both remain `Proposed`; no behaviour changes in this release.

**ADR-0020 is rewritten and ADR-0023 is added: rendering a recorded environment and rebuilding
one are now two decisions, not one.** ADR-0020's 2026-10-21 version both specified the renderer
and **rejected** standing the environment up again. That rejection is reversed — the three
clauses it rested on are answered by requirement in ADR-0023, and the sentence that justified it,
*"runprov records; the manager installs"*, is the sentence ADR-0023 R-6 preserves. The reversal
is recorded in ADR-0020, the record that made the refusal.

**Two records rather than one, because the citation guard partitions by declared status.** The
feature ships across two releases, so a single record would either be `Accepted` while a dozen
of its requirements had no code to cite them, or stay `Proposed` through the release that shipped
half of it. The second is verbatim the defect ADR-0017's own status line records about itself.
Each record now carries one status and enters the guard on the release that ships it.

**One requirement came out of measuring the specification rather than writing it.**
`_render_snapshot` puts `platform.platform()` inside the body that `write_snapshot` digests, so
two identical package sets on two kernels produce different snapshot digests. A rebuild that
verified by comparing body digests could therefore **never report equal on a different machine**
— the only case that matters — and would answer *"it differs"* while listing no package
differences. ADR-0023 R-11 compares the package set below the header and reports host drift
separately; R-12 adds `packages_sha256` to the snapshot **record**, recomputed from the file for
records written before it existed, because the body is content-addressed and nine releases of
digests depend on its bytes.

Both records are `Proposed`. No behaviour changes in this release.

### Fixed

**`ci.py matrix-check` no longer reports "no run" for a matrix that exists.** The step asks
GitHub for runs filtered by head sha, and **that filter is eventually consistent**: measured
2026-10-22 against runs that were `completed`/`success` with all eight legs green, asking with
the full forty-character sha returns **an empty list a large fraction of the time** — 2 of 6 in
one sample and 6 of 12 in another, with `total_count: 0` on 1 of 6 through the documented REST
filter. **The direction is the finding and the rate is not quoted as one**, because three
samples gave three different fractions. Three consecutive runs of the step then answered `OK`,
`no test.yml run`, `OK` about one settled matrix — and the refusal told the reader to push a
commit that was already pushed.

**Verified end to end after the repair**, which is why the sample sizes above are worth having:
across 12 consecutive calls against a settled green matrix the underlying filtered query came
back **empty 6 times**, the confirming listing found the run **12 times**, and the step answered
**`OK` 12 times**. The filter still goes stale; it no longer becomes a wrong verdict.

An empty filtered answer now gets a second witness whose completeness the step can check, and
the three outcomes are kept apart instead of collapsing into one: the listing **has** the sha, so
the filter was stale and the run is used; the listing is **complete** and lacks it, which is a
real absence and keeps the old advice; the listing comes back **full**, so the commit may be
older than the window and the step says **CANNOT DETERMINE** rather than issuing a verdict. No
clock is consulted — this host's runs four minutes fast, and a full window is a fact about the
response rather than about time.

The 2026-10-14 fix for the same symptom — a *short* sha also answers `[]` — was right and
incomplete; its guard still holds, and this is a second cause.


**A registered directory input is no longer reported as an unregistered read, and the policy
gate no longer refuses a correct run.** ADR-0002, amended. `run.input(DIR)` hashes the tree, so
the package opens every file under it — and the audit hook attributed those opens to the caller.
Measured on 0.9.0: the record carried `unregistered_reads` naming the files while the pin carried
the `sha256_tree` over exactly those bytes, the terminal warning said they were *"NOT in the
record and NOT in the pin"*, and `no_unregistered_reads` returned **VIOLATED, exit 1**. Scoped by
measurement to a directory input under the project root with digest on; outside the root and with
`digest=False` it was already clean, which is the control that named the cause.

`watch.our_reads()` now suppresses attribution while the package itself is reading — re-entrant,
per thread — and `hashing.sha256` and `hashing.content_digest` carry `@_our_read`. Those two are
the only public functions in that module that open a file, asserted from the AST rather than
listed, so a new public reader goes red on arrival.

**Not fixed by excluding the directory's subtree**, which is the obvious repair and is unsound: a
tree digest covers the files that existed when it was taken, so a file created after registration
and then read is not in the pin, and a subtree exclusion would have hidden it. The test carries
that case as its control and requires it to still be reported. The old warning's remedy made it
worse than noise — `warn_unregistered_reads=False` is project-level and is this ADR's own named
route to a vacuous green, so taking the advice traded one false VIOLATED for a permanent MET.

### Added

**Documentation: a local model's weights are an input like any other, and the two cases that
are not.** `README.md`. No code changed — the point of the section is that none had to.
Measured on 0.9.0 before it was written, because reading `input()`'s signature is not running
it: a single-file GGUF registers with `sha256`/`content_sha256`; the same file over
`digest_max_bytes` records `digested: false` with the measured size and the limit that
rejected it; a checkpoint directory of shards records `kind: directory` with `sha256_tree` and
its file counts. This is the case the 0.9.0 ceiling was built for — a quantised checkpoint is
in the same size class as a reference genome.

The section states what registration does **not** buy, in the same words the package uses
about a declined digest: it names which weights ran, and it does not make a sampled step
reproducible. (Written while the directory case under the project root still carried the defect
the **Fixed** entry above describes; that is why the example places the weights in a cache
directory. Both placements are now clean, and the example stays as it is because a cache
directory is where a checkpoint actually lives.) A model that is not hosted locally has no file to digest and no stable served
version, so the honest ceiling there is *what was asked and what came back*; an agent loop has
no call site to register at all, and its transcript is recordable as an artifact rather than
as a re-runnable step. **A digest may be declined but never invented, and reproducibility may
be declined but never implied.**

### Fixed

**`runprov env X --compare Y` named two environments and compared one of them.** The first
operand was `args.compare if args.compare else (args.run or "")`, so a positional run name was
discarded outright whenever `--compare` carried a value: `env no-such-run-name --compare here
--against here` was **exit 0 and SAME on all three dimensions** about an environment the caller
never named, with a run name that does not exist accepted in silence. It is a refusal now —
exit 2, nothing on stdout, both operands named and the invocation that asks the question they
describe spelled out. Written inline rather than through `env`'s `cannot()`, because that helper
emits the comparison's own shape on the `--format json` path and a bad invocation must not be
handed the key set of an answer.

**The predicate is `args.compare and args.run`, and the obvious `args.compare is not None` is
wrong.** `--compare` is declared `nargs="?", const=""`, so `is not None` is true for a BARE
`--compare` — the one case in which the positional IS the first operand and nothing is
discarded. Measured over the four invocations, exit codes in order: the truthiness form gives
2, 0, 0, 0 and the `is not None` form gives 2, 0, 0, **2**, the last being
`env <run> --compare --against here`, which answers today. **The whole suite is green over that
regression** — measured on this tree with the new test deselected — because nothing in it paired
the positional with a bare `--compare`. One test does now, and it carries a second bare-`--compare`
leg with a run name that cannot resolve, because the first one is exit 0 whether the positional
is used or discarded. Every path that still answers is byte-identical before and after,
`--format json` included.

### Tested — W-1's narrowing of the conda matcher, which nothing in the suite could see undone

**`07e45ff` tightened `_CONDA_ENTRY` so a pip spelling after the conda separator is refused
instead of parsed as a conda entry with an EMPTY version, and it shipped as `runprov/pkgset.py |
4 ++--` with no test.** Measured 2026-10-26 on `14298a7`: putting that one regex back to its
pre-W-1 form, `([^=]+)` to `([^=]*)=?`, left the suite GREEN — 1631 selected, 1603 passed, 28
skipped — verdict **SURVIVED**, with the bench harness's controls 6, 6s and 6c all firing, so the
mutated statement was reached and its one reader ran. The two neighbouring mutations are caught,
which is what made this one easy to miss.

**`test_a_line_that_is_neither_a_package_nor_an_annotation_is_REFUSED_not_dropped` gains a third
row, `conda-half-PIP-SPELLING`.** The same mutation is now **CAUGHT**: 1632 selected, exactly one
failing node, `Failed: DID NOT RAISE PackageSetError`. In that run `conda-half` and `pip-half`
both pass, which is the point — `conda-half` feeds `nothing`, a line no matcher was ever going to
accept, so it shows the classification is TOTAL; this row feeds `scipy==1.14.0`, which looks like
a valid entry, so it shows the two matchers do not OVERLAP.

**The body carries no valid conda entry and the expected message NAMES the offending line, and
both of those are load-bearing.** A valid entry anywhere in the body raises in the offender's
place, so the row would pass while W-1's property was violated: under
`^([^#\s=]+)==([^=]+)()$` the pip spelling is accepted as conda and something else supplies the
refusal. Naming the line closes the mirror case, where narrowing the pip arm makes `numpy==2.1.0`
the refuser. Both halves were broken on purpose: that `==` form is **CAUGHT** too, and dropping
`{line!r}` from the refusal message reds this row alone, `Regex pattern did not match`.

**What it does not hold, stated rather than repaired.** A conda-arm edit keyed on `_` —
`a==h50ea8bc_0` — violates the same property and this row does not catch it; `or ""` is held only
by `" ".join` refusing a `None`, which is a crash and not a pin. No corpus body can see any of
this: 0 of the 9 carry the separator.

## [0.9.0] — 2026-10-22

### Added — a cost escape for digesting, which may decline a hash but never invent one

**`configure(digest_max_bytes=...)`, plus `digest=` on `input()` and `output()`.** ADR-0022, and
the last open item of the 2026-10-09 council. `None` is the default and is the previous behaviour
exactly: everything is digested, whatever it costs, so no existing run changes.

```python
configure(digest_max_bytes="1GiB")
run.input("ref/hg38.bam")  # over the limit -> recorded, not read
run.input("critical.vcf", digest=True)  # override: hashed anyway
run.output("out/big.bam", digest=False)  # override on the output side, applied in write()
```

**Why, measured rather than assumed.** Digesting runs at **263 MiB/s cold** off an external SSD
here, so a 50 GB input cost about **194 seconds per registration** — and a first registration is
cold by definition, which is why the warm figure (815 MiB/s, ~63 s) is the wrong one to quote.
The stated audience is genomics. `README.md` already named that exact cost, with that exact file
size, **for the checker** — *"reading every byte of a 50 GB BAM to learn it has no pin is the cost
that gets a checker deleted"* — while the recorder paid a strictly larger version of it
unconditionally. The case was considered, in print, one command over.

**The sweep changed the design, and that is the part worth reading.** The council filed
`Run.input()`. An AST walk over every module in the package — a `grep` for the same thing reported
fourteen sites of which ten were the word `describe()` in prose — found the shape *a per-file read
whose cost scales with the user's data, with no bound and no escape* in **three** places:
`input()`, **`write()`'s output loop** (a run writes large files too), and the directory-tree
digest whose own comment measures a 40 GB reference directory. **An escape on `input()` alone
would have put one rule in two places with an escape in one**, drifting by a whole case. So the
decision is made in exactly one method, `Run._digest_decision`, and
`test_every_RECORDER_digest_of_user_data_goes_through_THE_ONE_DECISION` derives the recording
sites from the code so a third is covered the day it is written.

**What the record says, and what the commands then say.** An undigested entry carries
`digested: false` and a note giving the size and the limit, or naming the caller's choice —
positively, because *absent* and *false* are different statements. The digest-based answers
degrade and **name the reason**: `verify` reports `UNVERIFIABLE … (the run recorded no digest for
it)` and exits **2**, *we could not look*, a different code from *this artifact is wrong*.
`show --rehash` agrees.

**And the stat-based answer keeps working, which is why `kind` is untouched.** `show --stale`
compares `size_bytes` and `mtime_utc` and never read a digest for any input, so an undigested
entry is as checkable there as any other. `show`'s non-rehash path decides an input is
*uncheckable* from `kind not in ("file", None)` — so spelling the skip as a new `kind` would have
made the stat check report `?` and **discard an answer it can still give**. Measured both ways
before choosing; the first version of the test asserted the wrong command and had to be corrected.

**This is not a cache and must never become one.** A `(size, mtime, inode)` cache would record a
digest the run did not compute — *measured, not declared* — and would report OK on a hash nobody
took. **A digest may be declined; it may not be invented.** ADR-0022 R-9, and the rule is now in
`CONTRIBUTING.md` so it cannot be reintroduced quietly.

**Sizes carry their own unit, and a bare number is refused.** An `int` is bytes; a string must say
`"1GiB"` or `"500MB"`, and both unit families are honoured because this project writes `64 KiB` in
its own documentation. `"1000000"` is refused — `parse_age`'s rule applied to a second magnitude —
and parsing happens at `configure()`, so a bad value fails there rather than at the end of a long
run. `Project.digest_max_bytes` is annotated `int | str | None` and the new
`resolved_digest_max_bytes()` narrows it, in the house pattern beside `resolved_run_log()`: an
`assert isinstance` would have been the usual answer and is stripped by `-O`, which is the one
condition under which it would be needed.

### Fixed — the mirror-thread timeout and the number the record quotes were two definitions

`self._thread.join(timeout=5.0)` and `self.error = "mirror thread did not finish within 5 s"`
sat **three lines apart**. Changing the bound would have left the RECORD saying 5 while the code
waited something else — and that message is `self.error`, which a reader sees. Now one
`_JOIN_TIMEOUT` with two references, and an f-string that cannot disagree with the value it
waits. The emitted message is byte-identical.

### Tested — python capture put a tee on both streams and could put back neither

Two mutants left the interpreter broken after a run. `self._py_saved = (sys.stdout, sys.stderr)`
→ `None` makes `_restore_python` a no-op — its whole body is behind `if self._py_saved is not
None` — so **the tees stay installed for the life of the process**, writing into a closed run's
log. And `sys.stderr = _StreamTee(…)` → `None` is worse than losing the tee: `_report._write`
returns silently when `sys.stderr` is None, so every diagnostic for the rest of the run
disappears — the one failure that module exists to prevent.

Also closed: the log's directory is created with **every** missing level (asserted two deep,
because a one-level fixture agrees with `parents=False` — the lesson `sinks.py` already paid
for); a never-started capture reports `error: null` rather than `""`, which is the same
known-versus-unknown distinction this package draws elsewhere; and **the mirror thread is a
daemon**, since it blocks on a pipe held open until the capture stops and a run that never stops
one would hold the interpreter open for ever.

**Five are provable equivalences, each measured rather than argued** — three in `_quiesce`, plus
`prebound_handlers`' initial value (overwritten before anything reads it, in every state the
program can actually reach) and `_CHUNK`'s read size (identical bytes and identical count).

### Tested — the pump's byte counter, which the drain is the only reader of

`_seen` is the one thing `_quiesce` can watch to decide a pump has gone quiet, and nothing
measured it. Three mutants broke it with the suite green: starting it at 1, **assigning** each
chunk's length instead of adding it, and subtracting.

The assignment is the one that matters. An assigned count reads **the same for any two
consecutive reads of equal size**, so the drain would call a busy pump drained and close the log
on output still in flight — the exact failure `_quiesce` exists to prevent, arriving through the
number it relies on.

**Driven from a file rather than a pipe, deliberately.** `_CHUNK` is 65,536 and a pipe's buffer
is about the same, so a pipe cannot be pre-filled past one read without a second thread — and a
single read makes an assignment indistinguishable from an addition, which is precisely the mutant
this has to catch. A 100,000-byte file guarantees two reads with no concurrency in the test.

### Tested — the out-of-order drain's two defaults were never exercised by anything

`_quiesce()` is called in production with **no arguments**, and both existing tests pass `limit=`
and `idle=` explicitly — so the two numbers that decide how long an out-of-order `stop()` may
hold a caller were unmeasured. `limit` could become 3.0 and `idle` 1.05 with the suite green.

The pair is worth pinning because this is the only place a `stop()` waits on another thread
without being able to close the descriptors and force an EOF: **`limit` is the longest a run can
be held by provenance bookkeeping, and `limit / idle` is how many chances the drain gets to
notice the pipe went quiet.** Measured with an injected clock — 40 polls, 2.0 s — so the
assertion is deterministic and takes no time.

**The expected count is written down rather than read back from the signature**, deliberately:
taking it from the defaults would move the expectation with the mutation and assert nothing.

**And the sentinel must not collide with a real byte count.** `last = -1` cannot equal any number
of bytes; `last = 1` can, so a capture that had seen exactly one byte would be declared drained on
the first look, losing everything still in the pipe.

**Three of the six are provable equivalences, measured over six cases** (byte counts 0, 1, 2, 7
and 1024, plus a pump that never settles): `last = -2` and `last = None` behave identically to
`-1` because the sentinel's only job is to differ from a non-negative count, and `<` → `<=` on a
float clock differs only when the time is exactly the deadline. Recorded rather than guarded —
there is nothing to guard.

### Tested — nothing in the suite had ever written to file descriptor 2

Every existing fd-level capture test drives `os.write(1, ...)`. **Not one wrote to fd 2**, so
three mutants that move a descriptor number survived: `{1: os.dup(1), 2: os.dup(2)}` could save
stderr under a key nothing restores, `os.dup(2)` could dup the wrong descriptor, and
`os.dup2(wfd, 2)` could redirect fd 3 instead of stderr — with the suite green either way.
**Stderr is where a traceback goes**, so a capture that quietly misses it loses the half of a
failing run that explains the failure.

Now exercised: a child's stderr reaches the log, and **fd 2 is restored when the capture stops** —
asserted by writing *after* the block and requiring it to be absent from the log, which is what
catches a wrong key in the saved map. Both sinks are read back, because capture must tee and
never divert.

**And it recorded a limitation that was not written down anywhere.** One pipe sat over both
descriptors, so the mirror thread could not tell which stream a byte came from and sent
everything to the saved **stdout**. Measured during a captured run, before the repair below:

| destination | received |
|---|---|
| the capture log | stdout **and** stderr ✓ |
| the caller's stdout | stdout **and stderr** |
| the caller's stderr | **nothing** |

So `cmd > out 2> err` left `err` empty for the duration, and `cmd \| consumer` had the caller's
stderr injected into the consumer's input. That is the shape this package guards against for its
*own* diagnostics — `_report._write` exists because a run once put 725 bytes of provenance
chatter into a caller's data channel — while fd capture routed the *caller's* stderr into it.

**AND IT IS FIXED, not merely recorded — see *Fixed — one pipe per descriptor* below.** This
entry originally ended *"recorded and asserted rather than changed … the assertion is written so
that a repair makes it fail and tells you to update the record"*. The repair landed the next day.
**The assertion did fail and was updated; this record was not**, and it sat for nine days saying
a data-corruption defect had been left in place. Corrected 2026-10-22, before the tag, because a
CHANGELOG is what PyPI serves and a release cannot describe its own shipped behaviour wrongly.

### Tested — a terminal capture could lose the REASON it failed, four different ways

`Capture.start()` never raises — *"a failure downgrades, then gives up quietly"* — so the only
thing between a user and a silently absent terminal log is the `error` field and the warning that
carries it. **Every assignment to `self.error` could be replaced by `None` and the suite stayed
green**: the record would say a capture did not happen and never say why.

Four reasons, four assignments, now each exercised: the log file that could not be opened (it
names the path), the case where neither mechanism is available, **the specific reason surviving
the generic fallback** — `self.error or "no capture mechanism available"` keeps it, `and` throws
it away — and the python level's own failure. Plus the `capture: "none"` value a consumer keys on.

**A capture that SUCCEEDED can still carry a reason, and that is the point.** fd capture sees
subprocesses and python capture does not, so a run that fell back has a log with a real hole in
it; `error` is where the cause of that hole lives, beside `capture: "python"` and the caveat
saying what is missing. Removing the assignment leaves the hole and deletes its explanation —
the same shape as the `note` defect above.

**One mutant came back VOID rather than caught or survived**, with control 6 reporting that the
python level's assignment was never executed by the three cases next door. That refusal is why
there is a fourth test: a VOID verdict is the instrument saying *ask again*, and it is worth more
than either answer would have been.

**And that fourth test is separate because the patches do not compose.** Written as a fourth case
it failed on the unmutated tree — the case before it stubs `_start_python` to return `False`
without setting a reason, so the generic message won and the assertion could never see the
specific one. Four cumulative `monkeypatch` calls in one test is more than one variable.

### Fixed — a terminal capture's most complete-looking record was its least complete

**`Capture.describe()` dropped two disclosures.** It wrote `rec["note"]` from three branches —
two assigning and one appending — so **the last assignment won.** A python-mode capture that was
also stopped out of order reported only the out-of-order sentence: the reader was **not told that
subprocess output is missing from the log**, nor that logging handlers bound before the capture
had been writing somewhere else, while `prebound_stream_handlers: 3` stayed in the record as a
field whose explanation had vanished.

Measured before the repair, all three conditions true at once:

```
note: "this capture was stopped while an inner capture was still running, …"
   subprocess caveat present?  False
   handler caveat present?     False
   prebound_stream_handlers:   3      ← the field survived; its meaning did not
```

**A disclosure that erases a disclosure** is the one thing this module's own comments argue
against — *"the disclosure has to displace the false clause, not sit beneath it"* was never meant
to mean *delete the other one*. The caveats are now collected in a list and joined once, with the
separator the append used, so **a record carrying a single caveat is byte-identical to before**
and a fourth caveat is safe by construction rather than by whoever adds it remembering `+=`.

**Swept, with a denominator.** An AST pass over all 24 modules found 13 record fields written
more than once inside one function and **exactly one** mixing an append with an assignment —
this one. The other twelve are mutually exclusive branches.

**The guard holds the registry to the code.** It asserts every caveat appears when every
condition applies, and that the count of `notes.append(...)` calls in `describe` equals the
number of caveats named — so a caveat added without a row is a red rather than a silent gap.
Both halves were broken on purpose: making the last caveat win is caught by name, and adding a
fourth unregistered one is caught by the count.

Found by a surviving mutant on the single `+=` of the three — the line that was right.

### Fixed — a test that failed whenever pytest's own `-k` expression contained one word

`test_the_yaml_view_flags_a_log_that_stops_before_its_run_does` asserted
`"out_of_order" not in cli._yaml([b.record])`, and that rendering carries **`run_command` — the
argv of the process that produced it.** So a `-k` expression naming
`test_stopping_captures_out_of_order_does_not_destroy_stdout` put the string into the record
legitimately, and the test failed for a reason that had nothing to do with its subject.

**It passed alone, passed in the full suite, and failed in a 34-test subset.** In a module that
swaps `sys.stdout`/`sys.stderr` and dups file descriptors, that reads exactly like an inter-test
state leak — a very believable wrong diagnosis. Bisecting the 33 companion tests named the two
with `out_of_order` in their own names, which is what turned it from "a leak somewhere" into
"the string is in the command line".

**The package is correct here**: recording the interpreter, arguments and working directory is
the sixth property, and *"which python ran it is most of the answer to why did this run differ"*.
The defect was the assertion's SUBJECT. It now checks the record's own keys —
`"terminal_log_out_of_order" not in yaml.safe_load(...)[0]` — which is the claim it was always
making. **A substring assertion over a page that interpolates an outside value is not a claim
about the page.**

Found by a mutation sweep that this made VOID: 62 mutants were reported caught by that
pre-existing failure rather than by anything done to the source. The real figures for that module
are 61 survived, 10 killed by the type checker, 1 caught. And it was a landmine for anyone, not
just this sweep — any future `-k` carrying that substring would have broken the same test the
same invisible way.

### Tested — `_report.py`'s 12 surviving mutants, and a fallback that could not be seen to work

**12 survivors → 7 caught, 3 killed by the type checker, 3 provably equivalent. Nothing left
unexplained.** `_report.py` is the package's one stderr emission point, so every `diagnostic()`,
`summary()` and `progress()` call in the package passes through it.

**Seven of the twelve sat in `_write`, whose whole contract is that it NEVER raises — and the
fallback that makes it true is wrapped in `except Exception: del exc`.** So every way of breaking
the degraded path produced exactly the observable of a working one: silence. The docstring
promises *"unencodable characters become the target encoding's replacement and the warning still
arrives"*, and nothing asserted that the warning arrives. Mangling the `encoding` attribute name,
the fallback codec, and the trailing newline all survived inside that guard.

The repair drives a console whose encoding cannot hold the text — the case Windows CI actually
met — and asserts the degraded message **arrives**, keeps the characters the stream's own encoding
can hold, and ends in its own separator. `latin-1` holds `é` and not an em dash, so a fallback
that silently reached for `"ascii"` instead loses both and is now caught.

**The progress cap was a boundary nobody stood on.** `PROGRESS_MAX_LINES` is bound to the README
by the claims tool, so its VALUE was held while the comparison was not: `>=` → `>` narrates one
line past the cap **and never prints the suppression notice at all**, because the equality that
triggers it becomes unreachable. The notice is now asserted by its **shape** — it is indented like
the narration it replaces — which also kills the mangled-prose mutant that a substring assertion
cannot, since mutmut's operator wraps.

**And the at-fork handler is now held by its consequence rather than its spelling.** A child
inheriting a lock held by a thread that does not exist in it deadlocks on its first message;
the test forks with the parent holding the lock and asks the child for it **non-blocking**, so a
regression fails by name instead of hanging.

**Three are provable equivalences, each measured rather than argued.** `printable`'s `c == " "`
clause can never decide the answer — `str.isprintable()` already admits the ASCII space, and over
all 1,114,112 code points the two forms differ nowhere; the cause is now pinned by an assertion so
the day it changes, something says so. `_write`'s `or` → `and` is indistinguishable because
`not hasattr(None, "write")` is also true, and the one case that differs is swallowed by the outer
guard that exists for it. And the fallback's `.decode(enc, …)` error handler is unreachable:
`encode(enc, "replace")` yields bytes valid in `enc` by construction.

**Two of the nine intended kills did not kill, and the bench is why that is known.** Both were
re-measured in an isolated copy across four stream shapes, reclassified as equivalences, and the
test docstrings that claimed them were corrected — including one test that kills no mutant at all,
whose falsifiability was then demonstrated by deleting the guard it protects rather than assumed.

### Tested — `impact.py`'s 43 surviving mutants, and a refusal that had outgrown its measurement

**43 survivors → 32 closed by six assertions, 1 killed by the type checker, 1 uncompilable, 2
provably equivalent, 7 left alive deliberately.** No product defect: unlike `watch.py` and
`sinks.py`, every one of these was a gap in what the suite asserted, which is a measurement about
this module worth stating rather than passing over.

**The page's LAYOUT is a property, and it pins no prose — 18 of the 26 `render` survivors.** The
standing reason for leaving rendered prose alive, recorded for four modules now, is sound: mutmut's
string operator **wraps** (`"XX…XX"` contains the original), so `"the sentence" in page` is true of
the mutant too, and pinning exact phrasing is the brittle assertion this project refuses. **But
that argues about one assertion shape, and it had been applied to the whole class.** A line that
must be EMPTY is outside it — `"" in out` is exact list membership over a list of lines, and
`"XXXX"` is not `""` — and so is any line whose wrap lands at its start. So the assertion is the
page's shape: one flush-left digest header, and after it every line is a blank separator or an
indented entry. Measured in an isolated copy with a void control and a positive control: **18 of
26 die on that one line, and not a word of prose is asserted.** The 7 that remain are mid-line
fragments of concatenated f-strings, where the wrapping argument does hold.

**A claim about a key's presence and a claim about its value are different claims.** `payload`'s
docstring argues both in one sentence — *"`unregistered: 0` is looked, and found none, and a key
that simply was not there would be indistinguishable from this version did not look"* — and the
test asserted the presence half plus the two values where null-versus-false was the subtle
question. **Every numeric zero in the no-history branch was unasserted, and six mutants lived
there**: a `1` says one read bypassed registration in a history that does not exist. The counter
population is now DERIVED from `Chain`'s resolved annotations plus `artifacts`, so a seventh is
covered the day it is added.

**`continue` → `break` in the walk IS the `beyond_depth` count, and nothing else.** The frontier's
depth is non-decreasing, so once an over-limit entry is popped every later one is too: `break`
leaves the rebuild order identical and loses only the tail of the count. And **a linear chain
cannot discriminate** — one run beyond `--depth 1` is what a saturating `= 1` also reports — so the
fixture fans out to two runs at the same over-limit depth: correct gives 2, `= 1` gives 1, `+= 2`
gives 4, `break` gives 1. One assertion, three mutants.

**`Chain`'s defaults are documented, relied on at 15 construction sites, and were asserted at
none.** An AST census of the suite found 15 constructions with five or six positional arguments and
not one supplying `unreadable`, so `unreadable: int = 0` → `= 1` survived: a chain nobody gave an
unreadable count to would report a hole in its own answer.

### Fixed — one README sentence, two instruments, two different measurements

`README.md`'s *about 1,200 tests* went out of tolerance on this commit — six new tests took the
suite from 1,328 collected to 1,334, and `|1,200 − 1,334| = 134` against a 10% bound of `133.4`,
**over by less than one test**. Updating it exposed the real defect: **two instruments bind that
same sentence, with the same 10% tolerance, to two different quantities.**

| instrument | what it measures | live |
|---|---|---|
| `test_the_quoted_scale_figures_have_not_drifted_out_of_meaning` | what pytest **collects** | 1,334 |
| `tools/claims.py` `_DERIVED` | `^def test` **definitions** | 1,227 |

They differ by 8.7% — parametrisation — so each accepts a different window and **only 149 values
satisfy both**: `[1,201 … 1,350]`. *about 1,200* sat 0.6 below that band and *about 1,350*, the
first repair, sat 0.3 above it. Now *about 1,300*, which has 110 tests of headroom.

**And the suite's own guard had already argued which definition is right, naming this exact
failure mode.** Its docstring: *"COLLECTED, NOT `def test_`, because the number in the README is
the number pytest PRINTS — that is what a reader can check. … measuring one while the document
quotes the other let the known-stale figure sit inside the tolerance of a baseline it was never
compared against."* That is precisely what happened: the figure sat green inside `claims.py`'s
window while being red in the test's. The duplication itself is filed, not fixed — one definition
in `ci.py` with two callers — because it is a change to three files and not to `impact.py`.

**This is the fifth drift of that sentence** (L-09 → C-03 → L-58/L-101 → the *about N* repair →
here) and the first caught by the gate on the commit that caused it rather than by an audit weeks
later. The tolerance remedy never claimed the figure would stop moving; it claimed a wrong figure
would stop being silent, and measured against that claim it worked.

**And one test stripped the whitespace that encodes the order it was asserting.** `render` prints
each step's depth twice, as a number and as an indent, and the rebuild-order test reads the number
after `.strip()`. The indent is now held by what it IS — whitespace — after two wrong shapes were
measured first: a guard on the row's leading whitespace cannot pass (the indent sits between the
number and the name, so every row starts with two spaces), and a guard on where the name begins
cannot fail (`'XX  XX'` is a constant-width unit just as `'  '` is).

### Tested — the bench harness now measures a guard whose subject is not Python

**Control 5t, and it closes T-42.** The reach proof added in T-41 let the harness measure a guard
that reads its subject, but only if the subject was Python — the mutation control diffs two ASTs,
so a Markdown, TOML, YAML or JSON target was refused before the reach proof was consulted. Of the
file-subject guards in this suite, that was most of them.

**The inversion is the whole decision.** Control 5 strips docstrings because prose cannot change
execution. *That reasoning inverts for a text target: the prose IS the subject.* A TOML guard's
business is the content, so there is no region to strip, and the only thing decidable without a
parser is that the bytes differ. The no-op half survives the inversion and is the half that still
applies — a `--revert` that replaced 2 of 3 uses once left the tree byte-identical and reported
`1 passed`.

**It is weaker, and it does not stand alone.** Coverage cannot report on a file Python never
executes, so on this arm the read proof is not an alternative to the executed proof: it is the only
one, and a run where it does not fire is refused with nowhere to hide. That makes the text arm
strictly *more* demanding about reach than the Python arm.

**And a SURVIVED is worth less there, so it no longer prints the same.** Reach on the text arm is
proved per file rather than per line, so a SURVIVED has two readings the harness cannot separate —
the guard does not check that property, or it never read that part of the file. The verdict now
carries that qualifier. `CAUGHT` is unaffected. Two verdicts of different strength printed
identically is how a correct measurement produces a wrong conclusion.

**The arm is chosen by whether coverage can report on the file, which is not the same as whether
it is Python.** A `.pyi` parses and is never executed, so it takes the text arm despite being
Python — and a suffix test written as `".py" in target` gets it wrong, which is a case the new
test names.

**Found by its own controls, not foreseen.** Benching a config file for the first time mutated
`addopts` to `-qq`, which suppresses pytest's summary line — so a run with one test in it reported
**`0 collected` beside a CAUGHT verdict**. A mutation had disabled the harness's own
instrumentation, the failure the guard under test exists to prevent arriving from the other side.
The verdict came from the return code and was unaffected; it was the number that lied, and
`outcomes` now returns *unknown* rather than zero. Separately, a control showed the arm decision
was an expression with no test, while every other control here has one for its pure decision; it
is a named function now.

`ci.py bench` reproduces 11 verdicts, up from 7, and the suite asserts the grid rather than a list
of labels: every verdict on every arm, derived from each case's own target and expectation. The
first version of that test checked three named labels, and could not have noticed that the text arm
had a CAUGHT and a VOID and no SURVIVED — which is what it had.

### Changed — ADR-0005's torn-line repair now has one definition instead of two

**It was written twice**, in `JsonlSink.append` and `YamlLogSink.append`, and the second copy's own
comment read *"Same torn-line repair as `JsonlSink`, for the same reason"* — the duplication was
acknowledged in prose rather than removed. It guards the property this package exists to protect: a
process killed mid-append leaves an unterminated line, `O_APPEND` glues the next record onto it, and
**both** become unreadable while a reader counts the result as ONE lost line.

`_close_torn_line` is now that rule, once, and it is total — an empty file has no final line to
close and `seek(-1)` on one raises, which inside the lock would abandon the append and, through
`run.py`'s catch-all, the whole record. Behaviour is unchanged; the callers keep their own emptiness
test where it decides something else, because `YamlLogSink` writes its banner when the file is new.

**Eleven of this module's surviving mutants sat on the duplicated lines**, and they could not even
be attributed to a site, because the two blocks were textually identical. Extracting the rule
resolved seven of them by construction.

### Fixed — a sink destination two directories deep was never tested

`mkdir(parents=True, exist_ok=True)`: the `exist_ok` half was covered and the `parents` half was
not. `parents=False` needs only the immediate parent, so it agrees with `parents=True` everywhere
the suite looked — every existing test puts its history one level below the temporary directory. The
destination that separates them is two or more levels below something that exists, which is what
`configure(run_log="results/2026/runs.jsonl")` asks for on a fresh checkout. These sinks swallow
every exception and emit a diagnostic, so the failure was a warning on stderr and a record that was
never written: the quietest way this package can lose a run.

### Tested — Windows file locking, rehearsed on a Linux host

Three surviving mutants lived in the `msvcrt` branch: the lock and unlock byte counts, and the
condition guarding the unlock. **None of them needed the matrix.** The branch needs
`sys.platform == "win32"` and an importable `msvcrt`, and both are injectable — the module's own
comment already recorded that the POSIX side was *"verified by stubbing fcntl to raise"*. The matrix
does not run mutation analysis, so deferring them would have left them unmeasured indefinitely.

**The byte count and the position are both asserted, and the second was missing.** `msvcrt` locks a
range from the current offset, and appending moves the cursor to the end — so `seek(0)` before each
call is what makes the lock and the unlock cover the same byte. The first version of this test said
that in its docstring and checked only the mode and the count.

**The unlock condition is a latent defect worth naming:** `locked == "msvcrt" and sys.platform ==
"win32"` as `or` is satisfied on Windows by the platform alone, so a lock that FAILED is followed by
an unlock of a byte that was never locked — raising inside a `finally`, which replaces the body's
outcome and abandons the append.

The stub's constants are sentinel strings rather than the real `1` and `0`, because
`locking(fd, LK_LOCK, 1)` and `locking(fd, 1, LK_LOCK)` are indistinguishable when every value is 1.

### Fixed — `RecordSink`'s docstring explained a mechanism the code had abandoned

It said `runtime_checkable` was what made `configure()` fail early with a clear message. That
stopped being true when the guard was rewritten to bind the real signature against a specimen
record — and the README has said so explicitly for some time: *"that is not what validates a sink
and it could not be"*. **Two statements about one mechanism, disagreeing, and a reader reaches for
the docstring.**

The decorator stays, because the protocol is public and a caller writing their own sink may
reasonably ask `isinstance(mine, RecordSink)`. That affordance is the only thing it provides, and it
is now held in place by the README's own example — `isinstance([], RecordSink)` is `True` — which is
also why that check can never validate a sink.

### Fixed — `watch.unregistered` promised to be total and three of its four paths raised

**One rule, four implementations, drifting by a whole exception type.** `Path.resolve()` raises
`ValueError` for a path carrying a null byte. A-01 made `RuntimeError` universal in this function
and its comment states that rule as universal — *"at EVERY `resolve()` in this function"* — but
`ValueError` was never made universal with it: the `opened` loop had caught it all along and the
other three sites never did. Measured by calling the function directly, as its own docstring
invites: **three of the four raised**, against a promise two lines above them that *no failure
here can affect a caller*.

**An escape here is not a local failure.** It lands in `run.py`'s catch-all and abandons the whole
unregistered-read check for the run, so the record omits the field — byte-identical to what a
clean run writes. That is A-01, whose own comment called it the fifth instance of this exception
family. This is the sixth.

**Severity, stated rather than implied: no route to it was found through the public API** —
`run.input` refuses such a path with `FileNotFoundError` first. So this is a consistency defect
against a documented contract, not a live user-facing one. It is repaired because the contract is
unconditional and because `watch.unregistered` is pure and directly callable by design, and as
**one tuple with four references** rather than three widened handlers, since a rule with four
copies drifts by a whole case — which is what it did.

**Swept: 13 `resolve()`-guarding handlers across 6 modules use 5 different tuples for one
question**, and one module disagrees with itself. Unifying them is a change to six modules'
failure behaviour and is not folded in here; a ratchet now refuses a sixth spelling, refuses a
divergent spelling spreading to more sites, and refuses a new module that disagrees with itself.

### Tested — `watch.py`'s 26 surviving mutants: two sets tested one element each

**26 survivors → 18 caught, 5 covered, 3 provably equivalent.** Sixteen of them were one shape:
`_NOT_DATA` lists ten suffixes that are code rather than data and `_NOT_DATA_DIRS` names eight
directories that are never the user's, and the existing filter test exercised **one element of
each**. A sample whose subject is the population cannot test the population.

Each case is now built per element of a hand-written copy of the set, and every planted file
**exists, is inside the root and is unregistered** — so the suffix or the directory name is the
only reason it can be excluded. A non-existent file would be dropped by the `is_file` check
instead and the case would pass with the check under test deleted.

**Nine `continue`s separate *skip this path* from *stop scanning*,** and the filter is handed every
path a run opened — so `break` costs every finding after the first skip, which is A-01's shape
again. The skipped path is offered FIRST in every case, because with it last both spellings give
the same answer. Five mutant ids could not be mapped to one site each, so all nine were measured
rather than guessing which five; all nine are caught.

**And the cap got a second side.** `WATCH_MAX_PATHS` had a range assertion — `100 <= x <= 100_000`
— which is a floor satisfied by 2 001 as readily as by 2 000, so a mutant moving the value inside
the range survived it. The range is kept (it says the bound is plausible rather than 1) and an
exact second side added beside it.

Three survivors are **provably equivalent** and recorded as such: `_installed` is read only in a
boolean context; `mode`'s default wrap changes no answer; and over the **57 mode strings `open()`
actually accepts**, the `"wax+"` wrap's only new trigger character is `X`, which none of them
contains.

### Fixed — a guard that was green on the whole local gate and red on NTFS

**`str()` of a relative path, compared to a `/`-spelled literal.** The Windows leg failed eight
minutes in with `assert ['mine\entry.py'] == ['mine/entry.py']`, on a guard added by the same
commit. Lint, test at 100%, claims, surface, the bench selfcheck and build were all green here.

`as_posix()` **deletes the class rather than testing it**, so the repair is a spelling and not
another emulation; `check.py`'s own JSON payload already spells every path that way. **And it was
rehearsable locally the whole time** — `PureWindowsPath("mine") / "entry.py"` gives `mine\entry.py`
from `str()` and `mine/entry.py` from `as_posix()` on Linux, so the flavour is a class and a
character set, not a platform.

**Swept, because it is the shape's second instance** (the first was a recorded name, 2026-09-01).
A new guard walks every comparison in the suite and flags a stringified relative path against a
literal carrying `/`. Its subject is narrower than that pattern on purpose: a stringified relative
path used to **open** a file round-trips, since `\` *is* a separator on Windows, and one such site
exists and is correct — so flagging every `str()` of a path would be a check that cannot pass.

### Tested — `check.py`'s 41 surviving mutants: 26 closed, and each of the 13 explained

The static checker is the module that enforces the project's rules, and it was the least measured
code in the package. Six guards over derived populations, each with a hand-written second side so
the test's input cannot come from the constant under test.

| class | n | outcome |
|---|---|---|
| every name in `OPENERS` | 12 | an entry point built per name, plus an opens-nothing control |
| every directory in `VENDORED` | 5 | a vendored entry point per name, plus the declared relationship to `observe.VENDORED` |
| `imported_names` separators | 4 | each import spelling paired with the dotted parts it must make available |
| `continue` → `break` | 5 | the skipped file sorts FIRST, so each `continue` has a successor |
| an undecodable source file | 1 | reported, not crashed on |
| the printed page | 2 | one listed path per line, carrying nothing else |

**The thirteen that remain are accounted for, not outstanding.** Three are provably equivalent —
`rsplit(sep, n)[-1]` does not depend on `n` for any `n ≥ 1`, and `growing` is read only by
`while growing:`. Ten are whole prose sentences: the mutation operator **wraps** a string, so
`"XX…XX"` still contains the original and a correct substring assertion cannot kill them. Their
checkable parts — the counts, and the remedy's two function names — are asserted; pinning phrasing
word for word is the brittle assertion this project refuses.

**Two findings about the tool rather than the code.** `**{` → `*{` is a `SyntaxError`, and mutmut
records an uncompilable mutant as **survived** — so every survivor total it reports is an upper
bound. And `growing = False` → `True` makes the fixpoint spin forever: detected, but only as a CI
timeout, which names no test and no line. A loop cap was considered and refused, because it turns
the hang into a `raise` no input can reach; the termination argument is stated at the loop instead.

### Tested — the bench harness could not measure a guard that READS its subject

**Control 6s, and it closes T-41.** Control 6 intersects a mutation's lines with coverage's
executed set, so it can never fire for a guard that parses a file instead of running it — the
claim ratchet, the ADR-citation guard, the leg-table guard, the dependency-pin guard. Every one of
those was `VOID` here, correctly and uselessly. An audit hook on the `open` event now supplies the
second proof: **the selected tests opened the mutated file.**

**They are alternatives, not a fallback**, and the distinction is the whole design. `__pycache__`
is cleared, so importing the mutated module compiles it from source — which opens it; and `--cov`
makes coverage open every source it reports on. A naive read proof is therefore satisfied by every
mutation of any target, which is control 6 weakened to nothing. So each open is classified by its
stack and only an explicit read counts: no `importlib` frame, and some frame belonging to a real
file under the tree. **Both halves of that were wrong once** — `<frozen runpy>` is not an importlib
frame and sits at the base of every stack under `python -m pytest`, and
`Path("<frozen runpy>").resolve()` lands under the tree, which made the third arm unreachable.

**The scope is narrower than "a guard that reads a file", and the figures are dated rather than
derived.** Control 5 diffs two ASTs, so the target must be Python whatever the guard does with it.
Of the 68 file-subject guards in the suite on 2026-10-11: **19 named only Python files and are
fully reachable, 16 named Python among others, and 26 named only Markdown, TOML, YAML, JSON or
text and are still refused** — by control 5, before 6s is consulted. A third class was found while
building this and is filed rather than fixed: a guard whose subject is a **docstring** can be
measured by none of the three controls, because control 5 deliberately strips docstrings.

`ci.py bench` now reproduces seven verdicts, up from six, and the new case is the experiment that
produced T-41 in the first place. The harness's control count is bound to its own enumeration,
which nothing checked while it said seven and listed seven.

### Added — `digest_max_bytes` is documented in both READMEs, which it was not

0.9.0's one new public API shipped undocumented on the two pages a user reads. Measured before
the tag: `digest_max_bytes` appears in `docs/public-surface.txt` — so it is a **promised** API,
`Project:digest_max_bytes` and `Project.resolved_digest_max_bytes` — and **zero times** in
`README.md` and `README-pypi.md`. The CHANGELOG entry above and ADR-0022 both ship, so it was
not undiscoverable; it was absent from the discovery surface.

**`README-pypi.md` is why this could not wait for 0.10.0.** PyPI freezes the description at
upload and never lets it be replaced, so the 0.9.0 page would have described 0.8.0's feature set
permanently — for the release whose only new public API is this one. `README.md` can be fixed in
any later release; that page cannot be fixed for this version ever.

Both additions keep their examples in fenced blocks and their figures in inline code, because
the claims instrument skips fences and strips inline code before asking whether a line makes a
numeric claim in prose. Verified rather than assumed: residue `121 of 418` before and after.

**And `ruff format` reaches INTO a README's python fenced blocks**, which is worth knowing
before writing one: the first version of this section aligned its trailing comments into a
column, `ruff format --check` objected, and the gate went red in `lint` before any test ran. A
README example is held to the same formatter as the package, so it cannot drift into a style the
package would reject.

**Two claims in the first draft were narrowed because nothing verified them.** It said
*"`verify` and `chain` say cannot check for such an entry"* — `chain` is about the history's
hash linkage and not about file digests at all, so it was simply the wrong subject, and
`verify.py` contains no reference to the `digested` flag, so the other half was unestablished
too. It also enumerated four consumers that would "see an absence". What replaced both is the
mechanism actually read out of `hashing.py`: the entry carries `digested: false` and no digest
keys, which is what `verify`'s *green must mean checked* rule rests on. **Shipping an
unverified claim in the commit whose purpose is documenting truthfully would have been the
defect this release spent its day removing.**

### Tested — the CHANGELOG is maintained in the commit that earns the entry, and that is now enforced

**Taylor's instruction, made a check rather than a habit.** Cutting this release found this file
untouched since 2026-10-12 while 53 commits had landed in ten days, 10 of them changing the
package — and **11 of the 16 commits touching `runprov/` since the 0.8.0 tag carried no CHANGELOG
change, 69%.** The informal rule was *"eventually"*, and 69% is what *"eventually"* measured.

`test_the_changelog_is_not_behind_the_package` goes red when any commit has changed `runprov/`
since this file was last touched. It asks **topology**, not dates — `rev-list <last CHANGELOG
commit>..HEAD -- runprov/` — because a rebase moves timestamps and this host's clock runs four
minutes fast. It skips on a tree with no `.git`, which is the sdist the build leg tests from, and
a sibling guard keeps `fetch-depth: 0` in every workflow so that skip is for a human's shallow
clone rather than a hole in CI.

`test_the_changelog_follows_keep_a_changelog_where_new_work_lands` holds `[Unreleased]`'s section
headings to Keep a Changelog's six names plus `Tested`, this project's one declared addition.
**Scoped to `[Unreleased]` by measurement rather than by taste:** a whole-file rule *cannot pass*
— there are 22 headings across 12 non-standard spellings, every one in a released section, and
rewriting those would make this file disagree with the sdists already published under those
versions. `[Unreleased]` was already 30 for 30, so the rule is green the day it arrives. That
count is itself asserted, in both the pre- and post-release states, so the exemption cannot
quietly start covering nothing.

**What neither check can do, stated:** tell whether an entry is *about* the change. A commit
touching both files for unrelated reasons passes. The standard they enforce is that the author
was in the file.

### Fixed — one pipe per descriptor, so a capture can no longer corrupt the caller's data channel

**Taylor's call, and the asymmetry was the argument.** A single pipe sat over file descriptors 1
and 2, so the pump could not tell which descriptor a byte came from and mirrored everything to
the saved **stdout**. In the order the consequences bite:

1. `script.py | gzip > out.gz` had its warnings injected into the gzip stream. That is **data
   corruption caused by the observer**, which is the one thing this package exists to refuse.
2. `cmd > out 2> err` left `err` empty for the duration, so a caller who separated the streams
   for a reason stopped getting what they asked for.
3. A supervisor watching stderr for warnings saw none while a run was captured.

`_report._write` already returns silently when `sys.stderr is None`, precisely because a run once
put 725 bytes of provenance chatter into a caller's data channel and none into stderr — and the
same module then routed the caller's **entire** stderr into that channel. One of those was held
by a test; the other was written down nowhere until the audit found it.

There is **one pipe per descriptor now and one pump per pipe**, each mirroring to the saved copy
of *its own* fd. Measured after: the caller's stdout receives only stdout, their stderr receives
stderr including a child's, and the log still receives both.

Three things the change needed beyond the second pipe, each a defect in its own right:

* **A lock over the shared sink, and only that.** Two pumps reach one log file, so without it a
  chunk can be split by the other's write, and `self._seen += len(chunk)` is a read, an add and a
  store that can lose an increment — understating the byte count **in the record**, silently,
  under load only. Scoped to the file write and the counter; the mirror writes stay outside it, so
  a slow terminal on one stream cannot hold up the other.
* **The failure path closes what it opened.** With one pipe nothing could leak. With two, the
  second `os.pipe()` can raise after the first succeeded — `EMFILE` is exactly when — stranding a
  descriptor pair for the life of the process, from the branch whose whole job is to degrade
  cleanly.
* **The join is per pump and the error names the stuck one.**

**The cost, stated rather than discovered later: the log's ordering *between* the two streams is
now approximate.** A detect-and-disclose alternative existed and lost, because a warning emitted
into the stream it is about is not a remedy.

### Fixed — the unlocked history append is made SAFE rather than removed

A record was lost on Windows because `_exclusive` treated a **contended** lock as a filesystem
that cannot lock, and then appended unlocked. **Taylor's decision:** correct the claim, then the
in-process lock, then verification, then the `errno` split — and accept that refusing the append
is the wrong default.

Refusing is wrong because it loses the record *always* rather than *sometimes*, and
`RecordSink.append` could not signal a refusal anyway: its contract is MUST NOT RAISE and it
returns `None`. **So the fallback was not the defect. The defect was that the fallback was not
safe.**

And the rot ran the other way than expected. The notice said concurrent writers may *interleave*,
which is the POSIX outcome and an understatement where a record can be destroyed — while `WHY.md`
already had it right. When a runtime message and a shipped document disagree, find out which is
right before assuming it is the document that rotted.

### Fixed — the undigested note has ONE definition, at all four sites, and its reason is a contract

The note an undigested entry carries was written **twice** as the same formatted string, a
thousand and eighty-eight lines apart — then two more sites were found still inline. Four sites,
one field.

**This is a record value, not a diagnostic**, which is what decides it: the prefix reaches the
record, so a mangled copy ships `XXnot digested: XX<reason>` to every consumer that reads a note.
The key half is not prose either — it is a **field name**, so a consumer's `.get("note")` returns
`None` while the record carries the key under another spelling. The mutation campaign reported
the note key *and* the note text surviving on both the `UNHASHABLE` and the `MISSING` branch:
four mutants, one finding. `path`, `kind` and the kind value were all held because a test asserts
`kind == "UNHASHABLE"`; nothing held the note.

The **reason's wording** is a contract too, because this document promises a note giving the size
and the limit or naming the caller's choice. The assertion meant to hold it tested for a
*substring*, and a substring test cannot kill a mutation that **wraps** a string rather than
replacing it, so the wording was unguarded in practice. The rule now lives beside the code: the
threshold reason leads with the measured size and ends with the limit that rejected it, and the
explicit-choice reason names the argument the caller passed.

### Fixed — the per-run sidecar name states which three properties are promised

A mutation run left eight survivors on the two lines that build the name, and **deciding which of
them matter had to come before asserting anything, because a guard over an unspecified behaviour
guards nothing.**

Three properties are the contract, because they are what a consumer depends on: the name still
matches the glob every reader uses to find these files, two runs inside one second get different
names, and the name is a function of the record, so the same run yields the same path. **The
exact spelling of the stamp is explicitly not promised** — nothing reads it back and every
consumer takes the start time from the record itself. Stating the boundary is what stops the
unpromised half drifting into a contract by accident.

### Changed — `guards-ok` is defined and enforced: silence is what must say why

**Taylor's call: define and enforce.** The marker had been in use since 0.1.0, in ten modules, and
was named in no test, no tool, no document and no lint config — so the bar was whatever the
comments happened to say. No rule could be derived from its own usage either: it appeared on
narrow handlers and on handlers that report, and was missing from most of the ones that swallowed.

    a handler whose body is only `pass`, `continue`, `break` or `del`
    must carry `# guards-ok:` and a reason.

**Silence is what needs justifying, not breadth.** A rule keyed on `except Exception` would have
missed every one of `terminal.py`'s fd-teardown handlers while demanding markers on handlers that
already report. And it needs **no name list**, which is why this definition and not a
better-sounding one: *"does it call something that reports"* requires enumerating reporting
function names, and the syntactic form is total by construction.

28 handlers, 12 newly marked, **no product defect found.** Five of the twelve already carried the
reason in prose and lacked only the token, so those reuse the author's own words. One marker was
**removed** rather than filled in: a bare `# guards-ok` on a handler that reports through
`diagnostic` asserts nothing while reading as a justification, which the check now refuses.

### Fixed — two comments that had stopped being true, in the places hardest to re-examine

**The withheld-names comment.** The note explaining why the unsafe-suffix table is not exported
said it was documentation rendered into a refusal message. It was, and that stopped: **25 of the
40 binary suffixes are absent from the table** and fell to the refusal's default, so the message
named the wrong cause for most of them. The comment now says what is true, the suffix set is held
against the rendered table in the README, and the reasons reach no record and no message — which
makes a change to their wording uncatchable *by design* rather than by oversight. **A stale claim
inside a comment explaining a deliberate withholding is the hardest kind for a later reader to
re-examine.**

**The environment snapshot's manager-variable comment.** It read *"their values are paths … so
only the fact that they are set is recorded"*. `HATCH_ENV_ACTIVE` is in the name table too, where
Hatch sets it to an environment *name*, and that write lands second. **The behaviour is right; the
sentence had been overtaken by a member added to the other table, and was false of that member
from the day it joined.** Found by a test that asserted the comment rather than the contract.

Also: `_TOOL_SOURCES` was declared and read by **nothing** — not the package, not the suite —
while the vocabulary of `tool.source` was written three times. `_TOOL_SOURCES = None` changed
nothing anywhere. It has a second side now: the set of `source=` values the module's own AST can
assign, held by equality rather than containment.

### Fixed — the git timeout is stated in seven files and was bound in two

Four of the seven were bound by nothing, and three of those describe **current behaviour**:
`SECURITY.md` tells a reader what this package runs on their machine and with what ceiling;
`docs/adr/0003` quotes the same contract with status **Accepted**, so it is a claim about how
this behaves today rather than a record of a decision since changed; and `runprov/__init__.py`
repeats the contract sentence in a comment. This file is **exempted by name**, because a CHANGELOG
states what a release did and that stays true after the bound moves — and the exemption retires
itself if the entry ever stops carrying the figure.

### Tested — the instruments, the declared tables, and the record chain: 40 commits with a denominator

Three sweeps, reported together because individually they are one commit each and the shape is
what matters.

**The instruments were at 33% while the package was gated at 100%.** Roughly 4 700 lines of gate
and harness code — `ci.py`, the bench harness, the torture harness, the corpus generator, the
claims instrument — were type-checked by nothing and tested by nothing, in a project whose whole
thesis is that an unmeasured guard is no guard. `--cov` **cannot** measure `ci.py`, because it is
spec-loaded and the module name is never imported; `coverage run --include=` measures by path and
can. Splitting the remainder by I/O was what made it actionable: of 842 unexecuted statements,
**706 were hand-run harness code and 143 were pure decisions**, and closing the pure half moved
35% → 47%. The **scope** of that out-of-band measurement is now held by a test even though its
result is not, because what may not drift silently is the set of things the number is about.

**Every declared table in the package is now held by equality, with nothing left over.** A table
is only held when something *else* can compute its right-hand side; several had no second side at
all and were restatements. The sweep that found them was itself defeated once — it could not see
a **dotted wrapper**, so it swept 35 of 39 tables, and the mutation run is what found that. Along
the way: the three constants that decide an outcome are held and five fixtures no longer move
with the constants they test, and two display caps are sized by a literal while the two **floors**
are deliberately left alone.

**The record chain's own field set is asserted, on both sides.** `_append_history` projects
`inputs` and `outputs` through byte-identical lines, and the re-check measured what a one-sided
assertion costs: every digest mutant in the `inputs` block was killed and every one in `outputs`
survived. The entry contract is now asserted **once and run over both lists**, with a directory
registered on each side so the `sha256_tree` fallback is reachable rather than an equivalence. The
start line and the in-flight marker — the only records a run killed by `SIGKILL` leaves — have
their exact field sets held, which nothing did before: `START_SCHEMA` is named 22 times in the
suite and its key set had never been the subject of an assertion.

And **28 accepted mutation survivors are declared** in `docs/survivor-registry.jsonl`, each with
the reason it can never be killed — 15 uncompilable, 10 annotations never evaluated under
PEP 563, 2 provable equivalences, 1 mutmut does not generate. It retires itself from both ends:
the cheap end (*the line this entry is about is gone*) is a pure function of the source tree and
runs in the default gate; the expensive end (*the mutant is killable now*) needs a mutation run
and is `python ci.py survivors`.


## [0.8.0] — 2026-10-11

### Fixed — a release guard that could not pass on tag day, found by cutting this release

`test_the_readme_doi_example_names_the_VERSION_citation_cff_declares` compared the README's
version-DOI example against `CITATION.cff`'s **`version:`** field. Tag day bumps that field in
step 1, and the new version's DOI does not exist until **step 6** creates the GitHub release that
Zenodo's webhook fires on — so between those steps the assertion could only be satisfied by
**inventing a DOI**, which `CITATION.cff`'s own comment refuses in the same breath as a
placeholder ORCID.

**A check that cannot pass is worse than one that cannot fail**, because the only ways past it
are to fake the data or to skip the test, and both of those are how a release ships a lie. It
blocked `ci.py` on the 0.8.0 release commit and was found by running the gate rather than by
reading.

**The intent is unchanged — it is what the test's own docstring already described**: *"the moment
`CITATION.cff` is bumped to the new version **with its new identifier**, this fails until the
README's example follows."* The identifier is the half that exists only once the DOI does, so the
comparison keys on **the newest version paired with a DOI** instead of on `version:`. It now
fires at the moment the README *can* be updated rather than at the moment it cannot — verified by
planting a 0.8.0 identifier, which reds it immediately.

**And a new leg, since the two fields can now differ legitimately:** `version:` may run *ahead*
of the newest DOI — that is the brief tag-day window — but never *behind* it, which would mean a
DOI exists for a release the file does not claim to be. Demonstrated separately, with the README
agreeing with the DOI so only that assertion could fire.

### Tested — the `repo` marker's scope was narrower than its name, and nothing guarded the machinery

**No package code changed.** `tests/conftest.py` derives every test's tier from its call graph, and
the orthogonal `repo` marker — *the test's SUBJECT is this repository's own files* — matched
**four named helpers and nothing else**. A test reading the package's own sources inline, as
`pathlib.Path(runprov.__file__).parent`, had exactly that subject and got no marker: the **call**
there is `pathlib.Path`, which every test in the suite makes, so a callee sweep separates nothing.
**Eleven tests were in that hole** — the citation file, the licence, `py.typed`, the console
script, the PyPI readme, and the four source sweeps — every one a *does the packaging still
describe the code* check. `-m repo` goes from **98 items to 109**, and all four tiers are
unchanged (591 / 540 / 81 / 75), which was the control.

The attribute read is carried through the call closure as a synthetic token spelled so that
`_called` cannot produce it, so it rides the same fixed point as every real callee, through
helpers, for free.

**And the first draft of that rule matched any `X.__file__`** — which caught `fake.__file__`,
`good.__file__` and `bad.__file__`: module objects the suite *builds* in `tmp_path`, whose subject
is not this repository at all. Found by printing what the sweep matched rather than its count.

**The other half was attempted, over-selects, and is now declared instead of claimed.** Deriving
from `REPO` and `__file__` as well gains **thirty-two**, of which about five are not
subject-tests: a signal test setting `PYTHONPATH=REPO` for a child, a subclass test locating its
own file. The identical expression `str(REPO)` is a **subject** in
`ast.parse((REPO / "runprov" / x).read_text())` and a **fixture** in
`env["PYTHONPATH"] = str(REPO)`, and the difference is what the value flows *into* — a dataflow
property this walk cannot decide. Excepting the five would put the list back one level over, which
is the shape the finding was about. So the repository-root half stays four names and the docstring
says so, rather than calling itself derived.

**Nothing guarded any of this before.** `conftest.py` is not measured by the coverage gate
(`--cov=runprov`), so the tiering walk, the fixed point and the marker application had no test of
any kind — and the finding sat in a docstring describing itself for two days. Two guards now, with
both sides derived and neither of them `conftest`'s own closure: the left is each function's
**source text** via `inspect.getsource`, the right is a real `pytest -m repo` collection in a
child process. Comparing the closure against the closure would prove the fixed point converges
and nothing else.

A second guard holds the token's safety as a **property of its spelling** — anything `_called`
can emit is a dot-joined sequence of identifiers, so a token that is not makes the collision
unspellable rather than unlikely — and asserts the four declared helper names still resolve to
functions, since a rename would silently narrow the marker again.

**The over-selection direction is not caught, and that is stated with its measurement**: the
widened rule takes `-m repo` to 113 items and both guards still pass. Nothing selects on this
marker in `ci.py` or any workflow, so the residue costs a reader's attention rather than a green.

### Tested — `_atomic.py`'s three filed survivors: one was equivalent, two were real

**`runprov/_atomic.py` is unchanged.** These three were filed rather than fixed on 2026-10-10
when the other two of its five survivors were repaired. **Each was re-applied to the current tree
first**, because this module's tests moved that day and a cached verdict from before them says
nothing: all three still survived the full suite.

* **An arbitrary pick is not a decision, and `hex[:12]` → `[:13]` stays alive deliberately.**
  Grepped the package and all twenty-one ADRs for any statement about the random component's
  length, collision resistance, or a name-length budget: **there is none**, and nothing reads the
  component — `verify` matches `endswith(TEMP_SUFFIX)` and `__main__` tells the user the same.
  Twelve hex characters is 48 bits and thirteen is 52; both work. A test pinning twelve would
  assert an accident as a contract, which is the same call as `TOOL_ID = 3` and `indent=2`. The
  duplication behind it — `run.py:712` builds the shape independently — was already closed by
  the 2026-10-10 repair, which covers **both** writers and pins the suffix as terminal for each.
* **A provenance record created where nothing existed could have been executable.**
  `_write_atomically` creates its temporary with
  `os.open(..., 0o666 if mode is None else mode)`, and that arm was asserted nowhere — a mutant
  moving the literal to `0o667` passed the whole suite. The extra bit is **other-execute on a
  data file**, on the ordinary *first* write to a path. **The assertion is not the number**: the
  docstring promises *"the umask default, which is what a destination that does not exist gets
  anyway"*, so the test writes the same payload twice — once with `open()`, once with
  `atomic_write_text` — and requires the modes to be equal. Two sources, and it holds the
  sentence the module actually makes.

  **And the umask is set explicitly, which is as much the test as the assertion.** The mutation
  is invisible under a restrictive umask — `0o666` and `0o667` both yield `0600` under `0o077` —
  so a test inheriting the ambient value would pass on this machine (`0o002`) and be vacuous for
  anyone with a tighter one. `0o022` is set and restored in a `finally`, since `os.umask` is
  process-global.
* **Seven places quoted `.runprov-tmp` and none was bound to anything.** Renaming `TEMP_SUFFIX`
  moves the writer and the reader together — so that mutant survives correctly — and silently
  falsifies ADR-0005, two comments in `run.py`, two test docstrings and two changelog entries.
  **The claims ratchet cannot see this**: its subject is numeric claims in shipped markdown, and
  this is a string quoted in a `.py` comment. Same class, one layer in. Swept now **by shape**
  (`.runprov-<anything>`) rather than by value, because a sweep for the current spelling comes
  back empty after a rename and reports nothing wrong — which is the failure it exists for.

  `CHANGELOG.md` is excluded, with this project's own reason: an entry describing what an older
  version wrote is **correct** when the constant moves, and the practice here is to quote the
  superseded value rather than delete it. **The exclusion's subject is asserted** — the sweep
  must still find the literal outside the changelog, and must still reach the file that *defines*
  it, or the exemption has quietly started covering the tree. Both legs demonstrated by narrowing
  the pattern and by widening the exclusion.

### Tested — `prune.py`: two legal durations were refused by surviving mutants, and nobody could tell

**`runprov/prune.py` is unchanged.** 151 mutants, 108 killed, **43 survived** — and the split is
the finding: **21 of the 43 are the mutation operator, not the suite.** This module is mostly
user-facing prose (a dry-run preview, six survivor reasons, four usage errors), mutmut **wraps**
strings rather than replacing them, so `"XXnothing to do.XX"` still *contains* `"nothing to do."`
and every assertion on that prose is a substring check. **Those are the right assertions** —
pinning the six reasons word for word would assert wording as a contract. Half this module's
survivors are therefore not gaps, and a score quoted without that is wrong by 49%.

**Of the 22 real ones, two are refusals of input that is legal today:**

* **`--older-than 0d`** means *older than zero seconds*, i.e. everything — a reasonable thing to
  ask for. A surviving mutant changed `if n < 0` to `n <= 0` and turned it into a usage error.
* **`--older-than 0.5d`** is twelve hours; nothing about the flag says it takes whole units. The
  mutant `n < 1` refused every fractional age.

Neither was tested, because the five bad inputs in `test_parse_age_refuses_a_bare_number` are all
either malformed or genuinely negative — and that test raises with **no `match=`**, so every
refusal message was unchecked too. Two mutants exploited that in a worse way than wrapping: they
make the message **quote the wrong fragment of what the user typed**, which is the one thing a
message explicitly *"meant for a user, not a log"* must not do.

**And the rest, each with what it costs:**

* **Two of the five duration units were held by nothing.** Tests exercised `d`, `m` and `H`;
  mangling the `"s"` key makes `--older-than 30s` a usage error, and moving `"w"` to 604801
  shifts every week-based cutoff. Swept now over a **hand-written** seconds table, because
  iterating `_UNITS` would look a mangled key up under its mangled name.
* **`LISTED` was derived by the test that checks it** — `range(LISTED + 3)` against
  `count("dead") == LISTED` — so moving it moved both sides. The same tautology that was
  introduced into the observer's ceilings the day before, already here.
* **Five counters each exercised with exactly one instance**, so none could tell `+= 1` from
  `= 1`. The user-visible consequence is a preview reporting *1 kept* over four hundred, in the
  command whose whole purpose is to say why nothing was removed. And **`foreign` is one counter
  fed by three arms** — a non-file, unreadable JSON, and a dict with no `run_uid` — so the
  fixture reaches all three twice, interleaved. A **directory** named `*.json` rather than a
  symlink out of the directory, because Windows runners cannot create symlinks and an arm
  covered on five legs of six is covered by nothing on the sixth.
* **Three `continue`s that could be `break`s**, each abandoning the rest of the directory — the
  same defect `export.py`'s `_files` had, surviving for the same reason.
* **A marker exactly `--older-than` old** flipped from removed to kept under `<=`, which is the
  difference between a repeatable command and one whose result depends on when it ran.
* **The documented race was untested.** `apply` passes `missing_ok=True` because *"the run that
  owns a marker may reach `__exit__` between the plan and this loop"*; no test let a file vanish,
  so `missing_ok=False` survived — and under it the ordinary race becomes a reported failure and
  a non-zero exit on a prune that did exactly what was asked.
* **The preview's line structure** was invisible to substring assertions: exactly `LISTED`
  removals printed *"… and 0 more"*, *"nothing to do."* could be printed over a plan that removes
  files, and the `"\n"` separator could be mangled without any assertion noticing — which is what
  `printable_lines` escaping exists to protect, since a forged `GATE: MET (exit 0)` line was
  reproduced through this very function.

**Both of the new guards failed their own demonstration first**, and both for fixture reasons
rather than assertion ones: `"xd"` cannot tell `[:-1]` from `[:1]` — both are `"x"` — and
planting one `foreign` arm twice satisfied the total while two arms went unreached. **The
counter is one name; the thing to quantify over is the arms.**

### Tested — `heartbeat.py`: the assertions were right, the fixture's **values** were not

**No behaviour changed.** `runprov/heartbeat.py` loses one `pragma: no cover` and gains the
comment explaining why; everything else is the suite. 48 mutants, 36 killed, **10 survived and 2
timed out**, and eleven of the twelve share a cause that is not a missing assertion — the
existing tests assert the exact rendered beat line and the daemon flag, and were still blind.

* **A fake clock starting at `0.0` cannot tell `-` from `+`.** `elapsed = int(now -
  self._started)` was mutated to `+`, and with `_started == 0.0` the two are the same number.
  Two more mutants changed `elapsed // 60` to `// 61` and `elapsed % 60` to `% 61`, invisible
  because the fixture beat at an elapsed of **25**, where `25//60 == 25//61 == 0` and
  `25%60 == 25%61 == 25`. **Choosing zero as the clock's origin and a sub-minute duration is the
  natural, readable thing to do, and it disabled an assertion on the whole output string.** The
  fixture now starts at 1000.0 and beats at an elapsed of 120: the three mutants render
  `[35:20]`, `[01:00]` and `[02:59]` against the true `[02:00]`. Values computed, not guessed.
* **A `saw()` between two beats repaired the field under test.** A mutant setting
  `self._last_event = None` after a beat survived, because the test called `saw()` in between —
  and `saw()` re-sets that field. Two consecutive beats with no event between them raise
  `TypeError: unsupported operand type(s) for -: 'float' and 'NoneType'` from inside `tick()`,
  **outside the `try` that only wraps the beat emission** — which in the thread means the
  heartbeat beats once and then dies silently. Recorded, **not fixed in the product**: with
  correct code that subtraction is float-minus-float and cannot raise, so it is unreachable
  rather than latent.
* **An assertion before cleanup turned a named failure into a hang**, which is why the
  `daemon=True` → `False` mutant was recorded as a *timeout* rather than a kill. Measured: the
  assertion fires correctly **in 2.95 s** with a message naming the flag, and the process then
  hangs until killed, because the assert ran before `stop()` and left a **non-daemon** thread
  alive on a 0.05 s interval. **The best diagnostic in the run, unreadable** — CI reports a
  killed job and *hung*, never *the daemon flag changed*. Now in a `try/finally`, and the same
  mutant finishes with a failure in three seconds.
* **`_loop`'s `pragma: no cover` was true of its body and false of its `while`.** The exemption
  read *"the body is `tick`, tested directly"* — and **both** mutants that survived in this
  module's thread are in the `while` line itself: inverting the negation makes a stop a *trigger*
  rather than an exit, so the loop spins on `tick()` forever, and widening `min(self.interval,
  1.0)` doubles how long a stop takes to be noticed. Driven now by a stub event with a scripted
  `wait` that records its timeouts — **no thread, no sleeping, and no timing assertion**, which
  would have measured the host. The exemption is retired and `heartbeat.py` is at 100% with
  nothing excluded.
* **Three declared numbers were never the ones in force**: `DEFAULT_INTERVAL` (every test passes
  an interval explicitly), the 1-second poll cap, and the 2-second join budget — the two
  latencies `Run.__exit__` depends on. Hand-written second sides, for the reason
  `_PACKAGE_MODULES` already gives.
* **The thread's name was unasserted.** `runprov-heartbeat` is what identifies it in a traceback
  or a `py-spy` dump of a stuck run.

**One mutant is not a finding and says why:** a mutated type annotation, inert because the module
has `from __future__ import annotations`. Confirmed still alive after the repairs, because a fix
that kills an equivalent mutant has pinned something nobody decided.

**And `ruff` caught a real closure bug in one of the new tests** — `clock=lambda: now[0]` built
inside a loop reads whichever `now` the last iteration left behind (B023), so the first two passes
would have been driven by the third's clock. Bound as a default argument instead.

### Tested — `observe.py`'s mutation survivors, and **no behaviour changed**

**`runprov/observe.py` is untouched by this entry.** 128 mutants, 109 killed, 19 survived, and
every one of the 19 turned out to be a gap in the suite or an artifact of the tool — unlike
`export.py`, where the equivalent exercise found a live contract violation. Said plainly, because
a changelog entry that reads like a fix when nothing was fixed is its own kind of false claim.

**Nineteen survivors were six findings and nine non-findings**, and classifying before triaging is
what separated them. The headline would have been buried in a per-mutant list:

* **The seam that made the module testable discarded the one number it calls measured.**
  `_on_call` ends `self._remember_signature(entry, code, self._frames(1))`, over the module's
  sharpest comment: *"THE FRAME IS GRABBED HERE, at depth 1… Asking for it inside the helper
  reads one level too shallow… three different inputs recorded as one signature. Measured, not
  reasoned."* Every test injected `def fake_getframe(depth): return frames["current"]` — a
  stand-in that **accepts the depth and throws it away**. So `_frames(1)` and `_frames(2)` were
  identical to all of them, including the test whose own docstring is about reading one level too
  shallow. **A stub that ignores a parameter does not merely fail to check it; it makes every
  test built on it read as coverage of something none of them can see.** New `_Frames` answers
  for one depth and records every depth asked for. (The product was never unsafe: the module's
  `started is not code` guard means a wrong depth records *nothing* rather than something wrong.)
* **The declared ceilings were never the ones in force.** `MAX_FUNCTIONS = 200` and
  `MAX_SIGNATURES = 32` are argued for at length, and every test overrode them — so *the cap
  honours the number it is given* was tested and *the number it is given when nobody asks is the
  declared one* was not. One surviving mutant set `MAX_SIGNATURES = None`, which makes
  `len(signatures) >= None` a `TypeError`: a default not merely wrong but **unusable**.
* **Three of `VENDORED`'s four members had no test** — only `.venv` was covered. A hole there is
  the failure the module docstring spends a paragraph on: a census that fills with `csv.py`
  internals and stops before recording a single function the author wrote.
* **A truncation counter tested with exactly one increment.** The mutation mangled the *read* in
  `entry.get("signatures_truncated", 0) + 1` while the write target stayed, so the first
  truncation stores `1` either way and only a second distinguishes them.
* **The scope cache's contract was written down twice and checked in neither place** — once in
  `observe.py`, once in a test's own docstring (*"second time: the cached answer, not a
  re-resolve"*) above an assertion true either way. Held now by **counting `Path.resolve` calls**
  and requiring every cached verdict to be a `bool`; deterministic, with no timing assertion.
* **The tool id and its name were invisible**, because the monitoring stub discarded both
  arguments of `use_tool_id`.

**Nine are not findings, and each records why — the most useful part of the exercise.** Three are
a property of the mutation operator: it **wraps** strings rather than replacing them, so
`"XXmode must be one ofXX"` still *contains* `"mode must be one of"` and every substring
assertion survives it. Those assertions are the right shape; pinning exact prose would assert
wording as a contract. Two are type annotations, inert because the module has
`from __future__ import annotations`. One is `TOOL_ID = 3` → `4`: slots 3, 4 and 5 are all free,
so **any** of them satisfies the stated reason, and the new test asserts the property that
matters — *not one of the reserved ids* — rather than the arbitrary pick. Four are the scope
cache, equivalent for correctness and repaired for the contract rather than the score.
**Reporting a score without that classification would overstate the gap by about 16%.**

**And three of the repairs did not work on their first run, which is why each was demonstrated.**
Two guards read the very constant they were testing — `declared = runprov.observe.MAX_FUNCTIONS`
then feeding `declared + 1`, and iterating `VENDORED` to build the directories — so the **test
adapted to the mutation** and three mutants survived the fix. They have hand-written second sides
now (`_OBSERVER_MAX_FUNCTIONS`, `_OBSERVER_VENDORED`), for the reason `_PACKAGE_MODULES` already
gives: where a value's only other source is the code under test, **the hand-written constant is
the instrument.**

### Fixed — `export` emitted `null` for a field the record simply does not carry

**ADR-0009 says, unconditionally:** *"A missing field is **omitted, never emitted as null**: a
validator reads `null` as 'known to be nothing', and a thin history line simply does not know."*
Four per-run fields were written straight from `rec.get(...)`, so a record without one produced
`"endTime": null` — saying *known to have no end time* about a run whose end time is merely not
in the record. In the crate: `startTime`, `endTime`. In PROV: `prov:startTime`, `prov:endTime`,
`runprov:status`, `runprov:run_id`.

**Latent, not live, and that is measured rather than smoothed over.** No record written by any of
the seven released versions omits any of the four — checked across every history line and sidecar
in `tests/corpus/`, excluding the `runprov.start.v1` records this export already leaves out, and
confirmed against a freshly checkpointed sidecar, which stamps both times. But `export` reads a
file the **caller** supplies, so a truncated, hand-edited or third-party record reaches this path,
and a future record shape that dropped a field would have shipped the null in silence. One
`_without_unknowns` for both vocabularies, because one rule in two places is this repository's
most-repaired defect. `"?"` is deliberately untouched: a script this package could not name
renders as `?`, which is a choice about a value known to be absent rather than a claim that
nothing is there. **No decision record is cited for that**, and the guard on `runprov/*.py` is
why: the record that draws the same distinction for the report family deliberately excludes
`export` from its scope, so a citation would claim a governance that does not exist — and
`test_every_accepted_decision_record_declares_what_it_GOVERNS_and_the_targets_resolve` caught
the citation in this very commit's first draft.

**Found by a guard written after a mutation run, not by the mutation run.** `runprov/export.py`:
**225 mutants, 102 killed, 123 survived** — in a module at 100% branch coverage. All 123 were
classified before anything was repaired, and **117 of them are one finding**:

| class | n |
|---|---|
| mangled key name or `.get()` lookup | **59** |
| mangled string value or namespace URI | **29** |
| value replaced by `None` | **18** |
| mangled identifier template or the `"?"` placeholder | **11** |
| control flow | 5 |
| `>` → `>=` | 1 |

**The suite asserted the graph's topology and its omissions, and almost none of its vocabulary.**
So `"@type"` renamed to `"XX@typeXX"` shipped a document that is well-formed JSON and is **not an
RO-Crate**, and the gate was green — which is the failure ADR-0009 names in its own words:
*"harder to catch, because it would be well-formed."* Five new guards:

* **`test_every_TERM_an_export_emits_BELONGS_TO_A_VOCABULARY_and_every_declared_term_is_USED`** —
  both directions in one test, which is the point. Unaccounted terms catch the **writer** side;
  **declared terms that never appear catch the READER side**, the half a term list alone misses:
  `entry.get("sha256")` mangled still emits a valid crate, just one with no checksums, and the
  only symptom is that a promised term is absent. The term tables are hand-written **because the
  authority is an external specification** and the RO-Crate context is a remote document a test
  may not fetch — so the table *is* the instrument, and a derived version would agree with
  `export.py` about a mistake.
* **`test_every_FIELD_an_export_carries_LANDS_WHERE_THE_MAPPING_SAYS`** — position-aware, because
  *"the value appears somewhere in the document"* is satisfied by a mapping that puts
  `started_utc` into `endTime`. A `None` in the mapping table is a declared decision: the crate
  renders `status` as an `actionStatus` URI and has no term for a run id.
* **`test_every_CROSS_REFERENCE_in_an_export_RESOLVES_to_something_that_exists`** — derived, no
  list of identifiers: every `@id` reference and every PROV relation endpoint. **Its limit is
  recorded at the test**: a template renamed *consistently* still resolves, so the mapping test
  is what catches that; verified both ways.
* **`test_neither_export_EMITS_A_NULL_for_anything`** — the rule above, over every leaf of both
  documents and three record shapes. This is the guard that found the defect.
* **`test_the_two_CONFORMANCE_CONSTANTS_are_the_values_their_SPECIFICATIONS_define`** — the four
  strings that say which standard is being followed.

**And a fixture whose ORDER hid a second defect.** `_files` skips a path-less entry with
`continue`; turning that into `break` abandons the rest of the role's entries, and **all 1 262
tests passed**. The cause was one list in
`test_export_describes_a_thin_record_without_inventing_anything`, which put its path-less entry
**last**, where the real entry was already recorded. Swapping the two makes the same assertion
catch it; swapping them back makes it green again. **A fixture that contains the awkward case is
not the same as one that puts it where the code can get it wrong.**

**One unspecified behaviour, now specified.** `_files` keeps the longer description and was
**silent about ties**, which is why `>` → `>=` was unkillable: an unspecified behaviour cannot be
violated. Ties go to the first, so one export of one history does not depend on the order the
runs arrived in.

**Four mutants are declared equivalent, with the grep that justifies it.** `indent=2`→`3` and
`sort_keys=False`→`True` in `render`: nothing in this project claims anything about the export's
formatting, JSON object order is not semantic, and a test pinning `indent=2` would assert a style
choice as though it were a contract.

### Changed — `configure`'s project argument is positional-only

**`configure(proj)` as before; `configure(project=proj)` is now a `TypeError`.** Nothing in this
repository, its tests or any of its four documents ever spelled the keyword form — the project is
passed positionally at every call site, including the example in `configure`'s own source comment
— so this is expected to break nothing. It is listed here because it is a public signature and a
reader of these notes should not have to discover that from a traceback.

**Why, and it is not a style preference.** `configure` forwards `**kwargs` to `Project(**kwargs)`,
so its own parameters share a namespace with every field `Project` has **or will ever gain**. A
named parameter in that namespace is a collision waiting for the field of the same name: the day
`Project` gains one, `configure(<that name>=value)` binds the **parameter** and the field is
**silently never set** — this package's characteristic defect and the one shape it must not ship.
And the guard that exists for exactly this family cannot see it:
`test_configure_refuses_a_project_and_fields_together` raises when a project and fields arrive
together, but a `project=` keyword is consumed by the parameter and **never reaches `kwargs`**, so
"both" is never observed. Positional-only makes the collision unspellable instead of detectable.

**`Project` has no such field today** — measured over `dataclasses.fields` — so this closes a
latent class rather than a live bug, and that is stated rather than dressed up.

**Found by `mypy --strict`, by pointing it at `tools/` for the first time** (see *Fixed*, above).
The error was reported at a call site that **cannot be edited**, because its text is content-
addressed by the corpus manifest; having no repair available there is what sent the search to the
signature, which is where the ambiguity actually lived. New:
`test_no_PARAMETER_of_configure_can_collide_with_a_Project_FIELD_it_forwards`, which quantifies
over every parameter `inspect.signature` reports and requires each to be positional-only or the
`**kwargs` itself, with both populations asserted non-empty. **It exists for the diagnostic as
much as the property**: removing the `/` was already caught, because the scenario file then fails
the type check — but it went red naming *a corpus scenario script*, three inferences from the
cause. The public surface is unchanged: `docs/public-surface.txt` records names, not signatures.

### Fixed — the two commands that measure this package did not measure themselves

**`ci.py lint` ran `mypy runprov/` and nothing else; `ci.py test` gates coverage on `runprov`
only.** So every instrument pointed AT this package — the six `tools/` modules, `ci.py` itself,
both `examples/` — was type-checked by nothing, while `ruff check .` on the line above already
read the whole tree. Two tools in one step disagreeing about what the step's subject is, which
is the one defect class five of the 2026-10-09 council's six lenses found independently: **scope
narrower than its name**, here in the command whose job is to catch it.

**Measured first, and the counts chose the shape.** `mypy --strict` by surface, 2026-10-11:
`runprov/` **0** errors over 24 files, `tools/` **12** over 6, `ci.py` **1**,
`examples/summarise.py` **0**, `tests/conftest.py` **0**,
`examples/format_compatibility.py` **284**, `tests/test_runprov.py` **2 998**. A plan written
before counting would have exempted `tests/` and `examples/` whole and left two already-clean
files unguarded for the sake of two dirty ones. **32 of the 35 tracked `.py` files are checked
now**, and each of the three that are not is named with a reason.

**What the widening buys, demonstrated rather than argued.** A typo'd attribute planted in
`tools/torture.py`'s report loop left `ci.py lint`, `ci.py test` **and** `ci.py build` all green;
`mypy` pointed at the file named it at once. That file measured **0% statement and 0% branch
coverage** — 185 statements, 66 branches, the missing range starting at its first import —
because nothing imports it, `ci.py torture` is not in the default `lint test build`, and no
workflow runs that step. `tools/corpus_scenario.py` is the same at 0%.

* **The scope is derived, and what is written down is the exemptions.** `typecheck` asks
  `git ls-files` for every tracked `.py` and checks all of it but the declared exemptions, so a
  source added anywhere is checked without anybody remembering. It **refuses to answer
  vacuously**: `git ls-files` exits 128 outside a checkout and prints nothing, and an empty
  population would pass having read no file at all. `lint` already needed git for
  `attribution_check`, so this adds no dependency.
* **The exemption list is self-retiring, which is what makes having one safe.** `lint` runs
  `mypy` over each exempt file too and goes **red when one passes cleanly**, naming it and the
  reason recorded for it — so a debt cannot be paid and left declared, and there is no count
  anywhere to go stale. It also refuses an exemption naming a path nothing tracks, because an
  exemption whose subject is gone silently covers nothing. Classified by **return code**: mypy's
  2 is a usage error, not a verdict, and "non-zero means still dirty" would keep an exemption
  alive forever over a path that cannot be checked at all.
* **And a policy on where an exemption may live**, which is the one thing `lint` cannot check
  about itself: `test_every_TYPE_CHECK_EXEMPTION_is_declared_where_one_is_ALLOWED_and_says_why`
  refuses an exemption outside `tests/` or `examples/`, or without a reason. A contributor who
  hits twenty errors in a new `tools/` instrument would otherwise put it back where this entry
  found it, with every control green.
* **Every instrument must now load.**
  `test_every_INSTRUMENT_THIS_REPOSITORY_SHIPS_can_actually_be_LOADED` sweeps `tools/` and
  imports each module, population asserted non-empty first. A module nobody loads cannot report
  its own breakage — the same shape as the guard that could not notice its own absence.
* **Twelve of the 13 errors fixed, and only one of them named a runtime failure mode.**
  `tools/claims.py`
  used `importlib.util.spec_from_file_location` and `spec.loader` unguarded in **two** copies of
  one four-line idiom, and both are `| None`: an absent `examples/format_compatibility.py` did
  not report an absent file, it reported `AttributeError: 'NoneType' object has no attribute
  'loader'` — **a wrong diagnosis, not a crash**, from inside the tool whose purpose is to catch
  confident wrong statements. Now one guarded `_load` that names the path it could not import.
  The other 12 were type-level and the code was correct as written: a loop variable in
  `torture.py` shadowing a `list[Finding]`, an `object` where `_DERIVED`'s callable belongs, a
  `dict[str, object]` splatted into `configure`, and `ci.py`'s own `STEPS` dispatch inferring
  untyped. **Zero suppressions**; the one `typing.Any` is a file loaded as a module, which is
  what that type is for.
* **The thirteenth could not be fixed at its call site, and that pointed at the signature.**
  `tools/corpus_scenario.py` splats a dict of `Project` field names into `configure`, and `**`
  can reach the first parameter, so the dict's value type had to satisfy `Project | None`. The
  annotation that fixes that is one line — but `tools/corpus.py`'s `scenario_digest()` hashes
  **that file's text** and the figure is committed in the corpus `MANIFEST.json`, so **any**
  edit to it reds `test_the_corpus_describes_the_scenario_that_actually_exists` until the whole
  cross-version corpus is rebuilt from seven released wheels. Measured, because the obvious
  escape does not work: an **AST digest with docstrings stripped is not stable across the needed
  edit either**, since the annotation and its `import typing` are both real nodes. A per-module
  `disable_error_code` was rejected after measuring that `--enable-error-code` cannot re-enable
  it — it would have been an exemption `lint` could never retire. So the file was **declared**,
  with the real repair recorded beside it, and the declaration **retired itself one day later**
  when that repair landed: see *Changed* below. `ci.py lint` went red quoting the recorded
  reason back and saying to delete the entry, which is the design working on its first real
  occasion rather than on a planted one.
* **Two stale claims this exposed, both found by doing the work rather than by a check.** The
  source-population diagnostic advised re-reading *"the 8 above"* for a constant that reads 11 —
  a figure left behind when `_PACKAGE_MODULES + 8` became `_NON_PACKAGE_SOURCES`, so the message
  named a number that is not there. And a paragraph said `mypy runprov/` *"does print that figure
  today"* of the gate's own output; **both halves of that have now moved.**

**A coverage ratchet over `tools/` was considered and refused, with the measurement.** `tools/`
sits at **32.8%** branch coverage (statements 343/1003, branches 108/370). These are instruments
run by hand, each with its own controls — `ci.py bench` runs six self-check cases, `torture.py`
has `controls()` — and a percentage over them rises fastest by testing trivia. The never-loaded
module was the defect; the percentage is the symptom that found it.

**The claims ratchet moved, decomposed.** `population 406 -> 407`, both rule digests
**identical**, residue flat at 123 (55 unexamined, 68 historical). So the movement is **+1
population, 0 rule, 0 work**: one line arrived in `CONTRIBUTING.md` and the tool classified it
`dated`, which is an accounted kind. Isolated by restoring each changed file in turn rather than
by reasoning about the diff — the first four candidates were all wrong.

**And widening the scope moved the LINT JOB'S dependencies, which a local gate cannot see.**
`ci.py lint` type-checked `runprov/` alone and needed nothing installed; the derived scope puts
`tests/conftest.py` in it, and that imports `pytest`. Both lint jobs — hosted and self-hosted —
installed **only** `ruff` and `mypy`, so this change would have gone **red in CI while staying
green on every developer machine**: `Cannot find implementation or library stub for module named
"pytest"`. Found by rebuilding the hosted lint job's exact environment locally (a bare venv with
the two pinned tools and nothing else) rather than by reading the workflow — the same method that
found the shallow-clone failure. Both jobs now install `-e ".[test]"` beside the pins, because
**the check's environment has to match the check's scope.**

**One instrument error worth recording, because it inverted a control.** The planted typo was
**masked** by the pre-existing shadowing in the same loop: `mypy` reported **4 errors before and
after**, and only the attribute name in the message differed. Classifying that control by error
count would have read as *"the extended scope does not catch it"*. The shadowing was fixed first,
and the plant then produced exactly one error naming the typo.

### Fixed — two gaps a mutation run found in `_atomic.py`, both in things the module's own prose promises

**The council's highest-value unmade measurement, run 2026-10-10 with mutmut 2.5.1.**
`runprov/_atomic.py` — 41 statements, **21 mutants, 16 killed, 5 survived**. Two of the five are
real, and both are places where a docstring states a contract that nothing checked.

**The score itself is not reported as a fact about this suite.** mutmut 3 generated **73** mutants
for the same file where mutmut 2 generated **21** — same code, different operators — so a
percentage here is as much a property of the tool as of the tests. The survivor list is the
finding.

* **The debris agreement was two facts and only one was guarded.** `_atomic.py` says above
  `TEMP_SUFFIX`: *"`verify` skips it, and it reads that name FROM HERE rather than repeating the
  string: the writer and the reader agreeing about debris is one fact, and one fact in two files
  is this repository's most-repaired defect."* True of the **string**; not of the **shape**.
  `verify.collect` matches `name.endswith(TEMP_SUFFIX)` and `__main__` tells the user debris is
  `(*TEMP_SUFFIX)`, so both readers assume a **terminal** suffix — and the mutant that moves it
  off the end survived. Debris would then stop being counted as debris and start being reported
  as an artifact nobody wrote. New:
  `test_every_temporary_file_THIS_PACKAGE_WRITES_is_counted_as_debris_by_verify`, which patches
  `os.replace` to a no-op so the real writers leave a real half-written file — the on-disk state
  a crash produces — and hands it to the real `verify.collect`. **It spells out no name shape**; a
  test that rebuilt the name would pass on the mutant. It covers **both** writers, because
  `run.py:712` builds the shape independently of `_atomic.py:136`, and asserts those two are
  **all** of them, so a third arrives red.
* **`raises … unchanged` was untested where `open` itself fails.** `_atomic` promises *"raises
  whatever `open` and `os.replace` raise, unchanged and at the same moments, so every caller's
  existing `except OSError` still catches exactly what it caught before."* With
  `missing_ok=False` the cleanup raises `FileNotFoundError` over the real error whenever the temp
  file was never created, and the mutant survived: the only existing test that makes `os.open`
  fail refuses **directories** — the `_sync_dir` path, not this one. **It is a wrong diagnosis
  rather than a crash**, which is why it matters: a caller catching `OSError` catches both and
  the user is told *"no such file"* about a path they never named. New:
  `test_a_write_whose_TEMP_FILE_CANNOT_BE_CREATED_raises_the_ORIGINAL_error`, asserting the errno
  **and** the message, because `FileNotFoundError` IS an `OSError` and `pytest.raises(OSError)`
  passes on the mutant.

**Both demonstrated against the real mutants, with a void control either side, and each is caught
by exactly one of the two tests.** That separation took a repair: the first draft of the
error-fidelity test keyed its `os.open` refusal to `endswith(TEMP_SUFFIX)`, so the name-shape
mutant made it report *"DID NOT RAISE"* — a correct red for the wrong reason. Its predicate is
now independent of the shape.

The other three survivors are filed rather than fixed: the mode literal passed to `os.open` for a
file with no existing destination is asserted nowhere; the length of the random component is not
load-bearing; and the literal `.runprov-tmp` appears in six prose places bound to nothing, which
is the claim surface's class one layer in — it audits shipped markdown and cannot see a literal
quoted in a `.py` comment.

### Fixed — four hand-written requirement-coverage tests become one whose population is derived

**2026-10-09 council, test-2.** No behaviour change. This was a **latent** false green with a
trigger already written into the backlog.

**The scope was correct by coincidence.** Four near-identical tests — for ADR-0013, 0016, 0017
and 0018 — each named one ADR filename, **198 lines between them**. Seven records declare
`**R-n.` requirements and the other three happen to be `Proposed`, so the four copies covered
exactly the accepted set without anything deriving that they did. **T-35 flips ADR-0019 to
Accepted; on that day its seven requirements would have been checked by nothing and the suite
would have stayed green** — *a guard that is uninformed looks exactly like one that is
satisfied*, which is the sentence ADR-0017's own status line exists to record.

One test now computes its population from two independent properties of each record: the status,
read through the **same `_adr_status` helper the status-vocabulary test uses** — so *"is this
record accepted"* has one definition rather than two — and whether it declares any requirement.

Three things the four copies did that are now done better:

* **The union of two bold conventions, measured.** Two copies required a closing `**` and two
  did not. Requiring it finds **14 of ADR-0017's 16** and **10 of ADR-0018's 14**, because
  Taylor's later rulings bold the whole opening sentence — and three of those span two lines.
  The pattern anchors on the number and never on the closing bold.
* **The two hand-written floors are gone.** `len(required) > 10` and `> 14` are the shape
  ADR-0013's copy had already removed for G-11's reason. What they were really guarding — a
  pattern matching only one convention — is now asserted as a **property**: the looser form must
  stay load-bearing, so if every record ever adopts the strict convention the guard says so
  instead of going quietly unexercised.
* **The citation scope is exact instead of accidental.** Each copy did
  `tests.split("def test_every_<x>_requirement")[0]`, which excluded not only the test but
  **everything after it** — for the ADR-0013 copy that blinded its sweep to the last ~13 000
  lines of the file. `inspect.getsource` removes exactly this function's text wherever it sits,
  and the removal is asserted to have happened.

**An unreadable status no longer defers a record silently.** A record that declares requirements
and no recognised status is now red, because the absence of a decision is not a decision — that
assertion is what makes this exhaustive rather than merely wider.

**Demonstrated with eight mutants**, void control green on both sides: ADR-0019 flipped to
Accepted (red, naming all seven requirements); a requirement with no test, **applied to each of
the four accepted records in turn**, so the deletions are shown to lose no per-record detection;
a citation the record no longer states; an unreadable status; and every accepted record adopting
the strict convention. Two of those did not apply as written on the first attempt — the
convention mutation missed the three requirements whose bold spans two lines, and `rc=0` then
read exactly like a surviving mutant.

**Three live references repointed**, and one existing guard earned its keep: deleting the four
names left `docs/adr/0013`, `runprov/resources.py` and a test docstring pointing at functions
that no longer exist, and
`test_every_command_the_documentation_tells_you_to_run_actually_EXISTS` caught all of it —
including three mentions in this file's own released history, which it covers deliberately
(*"a renamed test leaves the CHANGELOG and README pointing at nothing"*). Those three are
reworded to **describe** the guard rather than name it, since the sweep matches the bare
identifier and backticks do not exempt it: a changelog cannot hold the name of a test that no
longer exists.

### Fixed — a guard could not notice its own absence, and the attribution rule had two definitions that disagreed

**2026-10-09 architecture council, mech-1 and the attribution findings.** No behaviour changes.
Both were guards that looked satisfied while guarding nothing.

**MEASURED FIRST, because the finding is a measurement.** In a copied tree:
`git rm --cached .github/workflows/test.yml` plus `rm` the file, then the full suite →
**1254 passed, 7 skipped, rc=0. Nothing noticed.** The repository was green while holding no
cross-platform CI at all, and `ci.py matrix-check` — documented as *"the only thing that looks
at Windows before the tag"* — would have had nothing to read. Every claim the suite made about
CI was a content grep over whichever workflow files happened to be present, so deleting the
matrix left those greps satisfied by the survivors. **The sentence those checks wanted was "CI
enforces this"; the sentence they asserted was "some workflow file contains this string".**

* **Eight sites spelled `if not <path>.is_file(): pytest.skip(...)`**, which conflates two cases:
  the skip is correct in an unpacked sdist, where `.github/` is deliberately absent, and was
  covering a real absence in a checkout. One helper now makes that distinction once —
  `_is_the_repository()` — and the eight sites assert in a checkout and skip only in a tarball.
* **New: `test_every_workflow_is_accounted_for_and_every_referenced_workflow_EXISTS`.** Both
  sides are computed, so neither restates the other: the files come from `git ls-files`, the
  purposes from a `_WORKFLOWS` registry, and the references from scanning every tracked text
  file for a `.github/workflows/<name>` path. An added workflow with no entry is red, a declared
  workflow that is gone is red, and a document naming a workflow that does not exist is red.
  Demonstrated with three verified mutants and a void control on both sides. **The same deletion
  experiment now exits 1 with three tests failing by name.**
* **`ci.py matrix-check` names the real defect first.** Without a local `test.yml` it used to
  reach GitHub, get an empty run list, and advise *"push the commit and let the matrix finish"* —
  advice that can never succeed, about a workflow that does not exist.

### Fixed — one rule, one definition: the refused-trailer rule now covers both families everywhere

**The rule lived twice and the halves guarded different things.** `ci.py` refused
`Co-Authored-By:` naming an assistant. An untracked, hand-written `sh` regex in
`.git/hooks/commit-msg` refused that **and `Claude-Session:`**. So each half covered what the
other missed, and the union existed only on the one machine where both were present.

Three defects, all closed together, because closing them separately leaves a window where the
test asserts a rule the hook no longer shares:

1. **`Claude-Session:` was guarded only by the untracked copy.** `grep` for it across `ci.py`,
   the suite, `tools/` and `CONTRIBUTING.md` returned **nothing**. Both families now come from
   one table, `_REFUSED_TRAILERS`, each entry carrying its own reason.
2. **The decision function had no tests** — while its docstring gave testability as the design
   rationale: *"a pure function so the decision is testable without a repository"*. **A docstring
   that names testability as the reason is not a test.** Now exercised over both families, both
   key spellings, and the cases that must SURVIVE: a subject line about the `.claude/` directory
   is a true statement, and a real person as co-author is legitimate.
3. **Nothing installed the hook.** `grep -rn commit-msg` over tracked files was empty, so a fresh
   clone got neither the hook nor any sign one had existed. It is now a `commit-msg`-stage
   `pre-commit` hook that **calls `ci.py check-commit-msg` rather than restating the pattern**,
   `default_install_hook_types` includes `commit-msg` so `pre-commit install` installs it, and
   `ci.py setup` passes `--install-hooks`.

`attribution_check`'s docstring already argued correctly that the check must exist in CI because
`.git/hooks` is not versioned — **and it had been implemented for one family out of two.** A
rationale that good is what stops anyone re-reading the code beneath it.

Verified with six mutants: dropping a family, restating the pattern in the config instead of
delegating, making the refusal always pass, widening the pattern so a bare `claude` matches,
`pass_filenames: false`, and dropping `commit-msg` from the install types. Five went red on the
first attempt; the widened-pattern mutant took **three** tries — twice it had not applied, and
the second of those reported `rc=1` from a `SyntaxError`, which reads exactly like a catch.

### Fixed — `ci.py claims` quoted the baseline file in a sentence that reads as a measurement

`tools/claims.py` printed *"baseline claims-baseline.txt: residue 123 of 405, and nothing in the
rule has moved"* using **three values read back out of the baseline file**. So the report could
not see its own denominator move: on 2026-10-10 it cleared a tree whose population had gone
**405 → 406**, and only `test_the_unaccounted_claim_count_is_exactly_the_committed_baseline`
caught it. **A report that quotes the file it is comparing against is not a comparison** — and
this one cleared a change it had never examined. It now measures live, prints the recorded and
measured figures together, and names which of the three moved.

### Changed — the claim baseline's population, 405 → 406, and what moved

**Decomposed, because a ratchet whose denominator moves silently is a lie with a number on it.**
Both digests are unchanged — `detection 56cf5a2ef4679db6`, `bindings 1d6bb490ea3f7932` — and the
residue is **flat at 123** (55 unexamined, 68 historical). The whole movement is **one line
arriving**: the correction note added to `CONTRIBUTING.md` above, which carries the date
`2026-10-10` and is classified `dated` by the existing rule. **No work was done and none was
undone:** a figure that carries its own date is the honest form, so the line is accounted for on
arrival rather than being added to the residue.

### Fixed — CONTRIBUTING said `python ci.py` is "exactly what CI runs", and `ci.py` says otherwise

It is the **Linux subset**: one platform and one interpreter against the matrix's eight jobs.
`matrix_check`'s own docstring states this correctly — *"the gate is green and CI is green are
different claims"* — so two files in this repository contradicted each other, and the one a
contributor reads first was the wrong one. The Windows leg was once red for thirteen commits
with the local gate green each time.

### Fixed — three instrument files stated figures and a cost ordering that measurement does not support

**2026-10-09 architecture council, findings F3 and F2/test-3/test-4.** Nothing here changes
behaviour; all three were false claims inside the files that enforce this project's rules, which
is the one place a reader goes when deciding whether a rule still applies.

1. **`tools/torture.py` opened by asserting, in the present tense, a state ADR-0005 had
   falsified** — *"there is no `os.replace`, no `mkstemp`, no `O_EXCL` anywhere in `runprov/`"*.
   `runprov/_atomic.py` holds all three, every provenance write routes through it, and `ci.py`
   already recorded that `torture` exited 1 until exactly that landed. **The sentence survived the fix it
   produced.** Rewritten to quote itself as history with ADR-0005's date, and to name
   `test_every_provenance_write_in_the_package_goes_through_the_atomic_helper` as what holds the
   census instead of repeating it — a second census here would be a second definition.
   *Swept for the shape:* **9 present-tense absence claims across 5 instrument files; this was
   the only false one.** Two others are the same shape and both verified true today
   (`claims.py:609`, `ci.py:235`); six are claims about data formats or runtime diagnostics.

2. **`tests/conftest.py` carried six stale figures**, each written once and relied on since:
   `1 148` test functions (**live 1 159**, and stated three times), `1 250` collected items
   (**live 1 261**), `564` items in `-m unit` (**live 573**), `82` repo tests (**live 95 items**),
   `43 000` lines, and a `2.23 s` collection breakdown. **De-numbered rather than corrected** —
   the item counts are one `--collect-only` command and cannot go stale, so a figure in a
   docstring is a second definition of a derivable value.

3. **The tier cost ordering was wrong, and this comment had now been wrong twice in opposite
   directions.** Version one called the child-process tier "what makes it slow"; version two
   corrected that to `api` and called `subprocess` *"the cheap 2% of the suite"*. **Measured back
   to back in one batch, 2026-10-10: `subprocess` is the MOST expensive tier per item** — 68 items
   at ~359 ms/item against `unit`'s 573 at ~79 ms/item — and it takes **13.9% of wall time off
   5.4% of the items**, so "the cheap 2%" is wrong on both readings. An independent batch the same
   week put it at 463 ms/item and 18.8% of wall time: **the ordering reproduced, no magnitude
   did.** Version two was right that `api` is the largest single block of time and wrong to infer
   from that which tier is expensive.

4. **`pyproject.toml`'s `subprocess` marker description shipped both halves of that error to
   users** — `"(67 items, and NOT the slow tier -- api is)"`, printed by `pytest --markers`. The
   count had grown and the ranking was inverted. Numbers and cost ranking removed from the marker
   strings, with the reason recorded beside them.

**The lesson recorded in the files themselves:** the old instruction was *"do not quote a single
tier's seconds; quote the ratio"*. **The ratio was not reproducible either** — `-m unit` against
the whole suite came back ~4x in one batch and ~2x in another, because this host runs other work
and the whole-suite leg ran last, beside two unrelated test runs. Orderings reproduce here;
ratios do not.

### Fixed — `open_output()` compares the marker it will WRITE, so `comment=None` and a `str`-Enum no longer destroy the artifact

**Audit O, product-1 and product-1b. Two defects in one expression, each of them an unparseable
artifact that `runprov verify` reported as OK, exit 0.** Both are the Newick class, arriving
through the writer-7 repair that closed the Newick class.

1. **`comment=None` routed the pin IN-BAND for every suffix OUTSIDE the allowlist.**
   `PIN_INLINE.get(suffix)` is `None` there, so `comment == known` compared `None` against `None`
   and said yes — inverting the safe default onto exactly the formats nobody had thought of.
   Measured: a `.nwk` holding `(A,B,C);` came out with a first line of
   `Noneprovenance — this artifact and what produced it`, **no sidecar**, a 3-taxon tree reading
   back with 4 taxa, and `runprov verify t.nwk` saying **OK, exit 0**. Reachable from
   `json.loads(cfg).get("comment")` and from an `argparse` default, both of which `mypy --strict`
   passes because both are `Any` — so the `comment: str` annotation was not what held this.
2. **A `str`-Enum marker compared equal and rendered as its own name.**
   `class Marker(str, Enum): HASH = "# "` is `==` to the declared marker on every interpreter, so
   it routed in-band — but `header()` interpolates `f"{comment}"`, and that is `'# '` on 3.10 and
   `'Marker.HASH'` on 3.11, 3.12, 3.13 and 3.14. **Measured on all five.** The `.yaml` became a
   `ScannerError`, with no sidecar and `verify` OK, exit 0 — and the SAME call wrote different
   bytes on different interpreters, which is the rule `newline=""` is non-negotiable for in this
   very method. No annotation and no checker refuses it, because a `str`-Enum **is** a `str`.

**The fix is to compare the RENDERING and to route the rendering onward**, so the value compared
is the value written. It is not a type blocklist: a legitimate `str` subclass equal to `"# "`
renders `"# "` and still pins in-band, measured. An `__eq__`-always-True object is closed by the
same line.

**What changes for a caller.** A caller passing a non-`str` marker — `None`, a `str`-Enum member,
an object whose `__eq__` says yes — now gets the **sidecar** and an untouched artifact, where
before it got a corrupt one. `open_output(p)` and `open_output(p, comment="# ")` are byte-identical
to before. One divergence is NOT closed and is stated rather than hidden: for a `str`-Enum marker,
3.10 still pins in-band (its rendering really is `"# "`) while 3.11+ writes a sidecar. Both
outcomes are correct and both artifacts parse; closing the divergence itself would mean refusing a
marker by type, which this method's own comments refuse for the reason a blocklist always fails.

**Held by a DERIVED guard rather than by the three suffixes that were reported.**
`test_a_suffix_outside_the_allowlist_takes_the_sidecar_whatever_the_marker_renders_as` walks
`(PIN_UNSAFE ∪ PIN_ALTERNATIVE) − PIN_INLINE − PIN_BINARY ∪ {".zzz"}` — **25 suffixes × 10
sentinels = 250 pairs** — because the obvious cheap widening, adding `None` to the existing loop's
marker tuple, is **green over the live defect and cannot fail**: every suffix that loop reaches is
IN the table. The derived set is also the only form that exercises `.svg`, `.html`, `.vcf`,
`.ipynb` and `.fa`, and it is the one that goes red. **Seven released histories unmoved: 84 corpus
rows over 7 trees and 12 recipes, base-against-base 0 of 84 before anything was believed, then
base against this fix 0 of 84.**

### Changed — `open_output()` demands the comment marker the format is known to take, and `comment` is keyword-only

**Audit N, writer-7. This changes what an existing call does, and the change is deliberate.**

Until now `PIN_INLINE` was a set of 17 suffixes, so any string at all was accepted as the pin's
comment marker for them, while `PIN_ALTERNATIVE`'s 7 suffixes demanded the exact marker. The
asymmetry had no reason behind it and it corrupted artifacts. **Measured on one `.yaml`: eight
different second arguments — `'w'`, `'DATA '`, `''`, `'note: '`, `'// '`, `'-- '`, `'%'` and
`';'` — each wrote an in-band pin that left the file unparseable (`ScannerError`), and
`runprov verify` reported all eight as OK, exit 0.** The pin was readable in every case; the
artifact was destroyed. That is the Newick class the allowlist inversion exists to prevent,
arriving through the path advertised as the safe default.

**What changes for a caller.** `PIN_INLINE` is now a mapping of suffix to the marker that suffix
is known to take (`"# "` for all 17 today). A `comment=` that is not that marker gets the
**sidecar**, exactly as an unrecognised suffix does, and the artifact is written untouched. Only
calls that were already producing a corrupt artifact behave differently; `open_output(p)` and
`open_output(p, comment="# ")` are byte-identical to before, and `verify` still reads every
record written by every released version identically (84 corpus rows, 7 trees, unchanged).

**And `comment` is keyword-only, because the signature invited the mistake.**
`open_output(path, comment="# ")` reads like `open(path, mode)`, so `open_output(p, "w")` is now
a `TypeError` at the call site rather than a corrupt file later. Verified by AST over every
tracked `.py` file that **no call anywhere in this repository passed a second positional
argument**; `record_header` follows `comment` and became keyword-only with it, and nothing passed
that positionally either. `header()` keeps its positional marker, because there the marker is the
subject of the call — it is the by-hand escape hatch `open_output`'s own docstring points at.

**Refusing the file modes by name was considered and refused**, and `open_output`'s own comment
had already refused it: *"every round of review found another one nobody had thought of … a guard
whose default is to corrupt is not a guard."* A mode blocklist catches `'w'` and misses the other
seven. **R-9 is not engaged**: no field is renamed, no digest convention moves, and the record's
shape is untouched — what changes is which of two already-documented destinations the pin goes to.

**The note now says which of the two reasons it was.** For a format with no comment line,
*"cannot hold an in-band pin"* is the whole story; for a `.yaml` asked for `'DATA '` it is false,
so the note names the marker and adds *".yaml does take one behind `'# '`."*


### Added — `runprov gate`: a policy, checked against the history that was actually recorded

T-34, ADR-0018. `check` is the static half — *could this code fail to record*. This is the other
half: *did the runs that actually happened meet the rules this project set for itself?* An
accredited laboratory has to show documented controls and evidence they were met; the evidence was
always here and there was no way to state the control, so the control lived in a lab manual, in
prose, checked by a person remembering to look.

```bash
runprov gate --policy policy.json --log runs.jsonl
```

**The rule set is derived from a registry rules register into**, never a hand-typed list in the
parser, the docs and the tests. There are **three checked statements** of it — the registry, the
ADR's table and the README's table — and a test holds each of the other two to the registry.
`--help` builds its rule list from the registry, so that copy cannot disagree at all; the
README's table is checked cell by cell, including that each row's *cannot answer when* is the
first clause of the sentence the rule itself prints, compared by EQUALITY rather than by prefix,
because a prefix was satisfied by an empty cell.

**Seven rules:** `clean_tree`, `no_unregistered_reads`, `outputs_pin_inputs`, `commit_recorded`,
`environment_captured`, `finished_ok` and `inputs_verify` — **prose, and the registry overrides
it.** Nothing reads this list: it is release notes, the fourth statement of the rule set and the
only unchecked one, which is why the entry above says three and not four. `runprov gate --help`
is the derived list a policy's author should read. Every one names what it cannot see, and
two exist mostly to say so: `git_tree_dirty` is `False` both for a clean tree and for a run that
never looked, and `unregistered_reads` is empty both for a run that missed nothing and for one
whose watch hit its cap. A rule reading only the first field of either pair would report an
unexamined run as a pass.

**Three exit codes, and the third is the design.** 0 every rule checked and met, 1 a rule
violated, **2 a rule that could not be checked.** A violation outranks an inability — knowing part
of a list is knowing a breach — and **one unreadable line in the history turns a met gate into
exit 2**, because that line is a run the gate did not examine and a gate that greens on *not
examined* is the shape this package exists to catch. Measured: the same policy over the same
history exits 0, and exits 2 after one appended line that is not JSON.

**The policy file is JSON or TOML, chosen by the suffix, and every rule carries a required
`why`.** JSON parses with nothing installed on every supported version; `.toml` needs `tomllib`
(3.11+) or `pip install runprov[toml]` below it, and `dependencies = []` is unchanged. The `why` is
a field and not a comment because **a comment cannot be checked and does not travel** — it is
printed beside the verdict on the page and in the payload, so an assessor reads why a control
exists next to whether it was met. The file is read strictly: a key this version does not
understand is refused rather than ignored, because a rule under a mistyped name is a control its
author believes is in force and the gate never applies.

**`inputs_verify` is the one rule that leaves the record**, and R-9 was clarified before it was
written: *the source* means source code, not the filesystem. It re-hashes what each run declared,
on the record's own digest key, comparing all 256 bits rather than the 16 characters a pin
carries. A declared input that is gone is `CANNOT_CHECK` naming the path and never a violation —
the file may have been archived, and an accusation cannot be withdrawn from a record.

**`no_unregistered_reads` now names the setting that switches its watch off.**
`warn_unregistered_reads=False` — documented, and recommended for a step that deliberately reads
files it does not want recorded — skips the watch altogether, so such a run records a full
`observation` block and neither field and the rule answers MET over real unregistered reads. The
setting is PROJECT-level, so one step's exemption silences the watch for every run that shares the
project. **The verdict is deliberately unchanged and the limit is written down instead**, in the
sentence the gate prints under `cannot see` and in ADR-0018, whose paragraph presented the watch's
own `except` arm as the only route to that state. The field that would let the rule answer
properly cannot be back-filled: requiring it would turn every clean pre-0.8.0 history from MET to
CANNOT_CHECK for ever, which is worse than the defect, so it gets its own ADR.

**`environment_captured` reads the snapshot the record NAMES, and opens no file.** A run whose
environment snapshot could not be written records `environment_snapshot: {"error": …}` and is
still marked `packages_recorded: "snapshot"` — the mark comes from the key's presence — so a run
that printed *WARNING: could not write environment snapshot* and recorded no package at all
answered MET over `packages: {}`, which this rule's own *cannot see* sentence calls
indistinguishable from nobody having asked. An unwritable snapshot directory in CI turned the
environment control into a no-op for every run after it. The rule now answers CANNOT_CHECK naming
the error, and CANNOT_CHECK when the record marks a snapshot and names no package count in it.
**No snapshot file is opened** — the record attests the count and the digest, and the test deletes
the file and takes the verdict again to prove it. Measured on all seven released histories: no
verdict moves, because every one of them names `n_packages: 2`.

**A breach and an inability are two lists and two words.** Each rule row used to carry one
`reasons` list holding both, and the page printed every member of it under the word `finding` — so
*the run recorded no outputs, so there is nothing to ask* was rendered as an accusation beside a
real breach. A person can tell the two apart by reading them; a consumer cannot, and
`len(reasons)` was 2 where `violated` was 1. `reasons` is now the breaches alone and `blocked`
carries what could not be answered, which is the word `runprov diff` already uses for an
incomparability in its own field. The page prints them under `finding` and `not checked`.

**And the gate's summary no longer loses a run to a breach of the same rule.** `cannot_check` was
`null` over a history where a run was not checked, whenever a violation of the SAME rule outranked
it: measured with one rule `outputs_pin_inputs`, one run with an output and no input, one with no
outputs — the payload carried `not_checked: 1` and `cannot_check: null` together. The sentence is
built from the rows' own counts now rather than from each rule's folded outcome, and **it names
runs**: *not every run was checked against 1 rule(s): outputs_pin_inputs (1 of 2 run(s))*, where
before it counted only rules and said nothing about how many runs each left unanswered. No exit
code moves — measured zero change on all seven released histories.

**A run that started and never ended is named, and never changes the verdict.** `gate` used to
drop every `runprov.start.v1` line before any rule saw it, so a history holding a SIGKILLed run
answered `MET`, exit 0 and `cannot_check: null` — *looked and found nothing missing* — about a run
it never examined, while `runprov log` reported `unfinished: 1` over the same file. The payload
now carries `unfinished` and says so in `cannot_check`. **The exit code deliberately does not
move**: the start line is append-only and `runprov prune` clears markers and not history, so
failing the gate on it would fail a project for ever over one power cut — measured, including
after two further successful runs — and would fail a gate because another job is merely running.
The limit that remains is stated rather than hidden: a consumer keying only on the exit code still
greens over a lost run, and must read `unfinished` or `cannot_check` to see it.

**A history that is there and cannot be read is an answer, not a traceback.** `chmod 000` on a run
log used to raise out of the command: a raw traceback, **zero bytes on stdout and exit 1**, which
is this package's code for *a rule was checked and your controls were violated* — about a file
nothing ever opened a line of — while silence on stdout is its signal for *this command never had
a question*. It now carries the payload with the failure in its own `read_error` field, names it
in `cannot_check`, and exits 2. `found` stays `true`, because the history IS there: *not there*
and *there and unreadable* are different findings. On a project whose data lives on an external
drive this is not hypothetical — an EIO mid-read is an `OSError` on the same path, so a failing
disk reported a policy violation.

**A recorded path is resolved against the RUN'S OWN `cwd`, never the gate process's**, exactly as
`describe`'s own staleness check resolves it, and the per-invocation digest cache is keyed on the
resolved path. `run.input(p)` records the spelling it was handed, so a relative registration is
recorded relative — and this was measured, not reasoned: over a corpus history carrying
`data/m.tsv`, the same records answered `2 met, 1 not checked` from the tree they describe,
`0 met, 0 violated, 3 not checked` from one directory up, and **`0 met, 3 violated` — exit 1,
naming three files the gate never opened** — from an unrelated project holding the same names.
All seven released histories now answer identically from every working directory, and none of
their verdicts moved.

**A declared DIRECTORY is `CANNOT_CHECK` by design, and the sentence now says which tool
re-walks a tree.** `runprov verify` owns the tree comparison, its ordering key and the Windows
casefold precedence; a second implementation inside a policy rule is how the two come to
disagree. Measured: every one of the seven released histories reaches this through `data/refs`,
and before this the guard tested a `kind` the writer has never emitted, so all of them were told
*could not be read: Is a directory* instead.

`runprov gate --format json` carries the same answer, versioned `"schema": "runprov.gate.v1"`,
with each rule's `evaluated`, `met`, `violated` and `not_checked` counts beside its outcome. A
policy that cannot be read prints nothing at all, which is how a consumer tells a gate that could
not conclude from one that never had a question.

### Added — the gate payload carries the policy, and `--emit-policy` answers about the file alone

ADR-0018 R-13 and R-14, both from one ruling by Taylor on an open question, and the question's own
answer shaped the first. **The payload already contained every field of the normalised policy** —
each rule row carries `rule` and `why`, which is exactly what the parser returns — so the key adds
a shape rather than data: the control as a separable object, archivable and diffable without being
reassembled from the verdicts that carry it. It is **projected from those same rows and never
parsed a second time**, so the two views cannot disagree.

`runprov gate --policy <file> --emit-policy` validates a policy and prints its normalised form,
through the same reader the gate uses — so a policy that emits is a policy the gate accepts. It
**opens no history**, proved by exiting 0 with a `--log` that does not exist, and announces that
`--log` was not read rather than accepting a flag and ignoring it. Versioned
`"schema": "runprov.policy.v1"`, deliberately not the gate's, because it carries no verdict, no
count and no run. **Exit 0 usable, 2 not, and there is no 1:** a policy cannot carry a finding.

### Changed — the recommended interpreter is 3.12 or later

ADR-0018 R-12. The floor stays at **3.10** and nothing is withdrawn. `sys.monitoring` (PEP 669)
arrives in 3.12, so automatic step observation is unreachable below it and `steps` is **not
comparable** across that boundary — 3.11 buys `tomllib` in the standard library and nothing else.
Stated in both READMEs with its reason, because a bare version preference is the first thing a
reader discounts.

### Fixed — ADR-0017 said its own feature was not built, through the release that shipped it

T-33's two closing conditions, which 0.7.0 went out without.

**ADR-0017 was still `Proposed — T-33. Specification for a feature that is not built.`** The
feature reaches all ten answering commands and shipped on 2026-10-01. The ADR and the index row
now say `Accepted`.

**And a guard for exactly this already existed, which is the part worth reading.**
`test_every_adr_is_listed_in_the_adr_index` asserts that no ADR is still proposed while code
implements it — and it decides *implements* from a module's **top docstring**, deliberately, so a
passing mention of a future decision in a mid-file comment is not read as an implementation. T-33
cited ADR-0017 in function docstrings and comments across ten commands and in **no module
docstring**, so the guard never had `0017` in its set. It was not wrong; it was uninformed, and a
guard cannot tell that from satisfied. The **ten** modules that define a payload schema now name
it, and **a new test enforces the convention the old guard depends on** — deriving the set from
the parser, so a further answering command is covered the day its schema appears.

> **CORRECTED [L-15]: this said *nine*.** `policy.py` makes ten, and it was already in the tree —
> the same staleness as the sentence above it, in the entry whose whole subject is a count that
> went stale unwatched. **The number beside it was a `>= 9` FLOOR, which is G-11's shape: a floor
> is one below the truth the moment anything is added, and it cannot say so.** The floor is
> replaced by a derivation — every command the parser offers `--format json` must be covered by
> some module's schema constant — so the guard is red the moment a command answers in JSON with
> no schema constant, rather than two commands later.

**ADR-0017 also had no requirement-coverage guard of its own**, which ADR-0013 and ADR-0016
both had and which the backlog named as T-33's own closing condition. All 16 requirements were
cited on the day it was written — which is exactly the state that rots unwatched.

Copying the sibling guard would have been the obvious mistake and it is now asserted against:
ADR-0016's guard matched `**R-n.**`, with the bold closing after the
number. That is ADR-0017's convention for R-1 … R-14 — but **R-15 and R-16, both added by later
audits, bold the whole requirement sentence**. A copied guard would have found 14 of 16 and
passed while ignoring the two newest requirements in the document: the scope pattern, in the
guard written to stop it. The pattern here matches both conventions, and a floor assertion fails
if it ever finds only 14.


### Fixed — six recorded paths were spelled the platform's way, and on Windows nothing joined

Audit L, L-06 and L-07. **This changes VALUES a Windows consumer may already have persisted, and
that is the whole reason it is here rather than silent.** No key is renamed and no schema moves:
R-9 governs the name a consumer looks up, and every name is untouched.

**What was wrong.** `_posix` is this package's one spelling for a recorded path — forward slashes
on every platform, because a record is read on a different machine from the one that wrote it.
Six fields across two modules still used `str()`:

| schema | field | module |
|---|---|---|
| `runprov.verify.v1` | `artifact` (three sites: no pin, gone, and the ordinary result) | `verify.py` |
| `runprov.verify.v1` | `root` | `verify.py` |
| `runprov.run.v1` | `cwd` | `run.py` |
| `runprov.run.v1` | `code.project_root` | `run.py` |

**`artifact` is a DECLARED name collision** — `runprov.verify.v1` and `runprov.report.v1` share it
on purpose, so that a consumer can join the two — and `report` has always spelled its half
`_posix`. Measured on `PureWindowsPath`: `verify` emitted `C:\Users\…`, `report` emitted
`C:/Users/…`, and the join matched **nothing**. The collision was declared, both halves were
checked for the NAME, and nothing asked whether they agreed on the VALUE.

**`cwd` became joined-on during this cycle**, which is why it moved now: `inputs_verify` anchors a
run's declared inputs to the `cwd` the run recorded, so a path a rule resolves against was spelled
one way by the machine that wrote it and another by the machine that checks it.
`code.project_root` is the other half of that pair.

**ON WINDOWS THIS IS A BEHAVIOUR CHANGE, NOT ONLY A REPAIR.** A Windows consumer that stored the
old `artifact`, `root`, `cwd` or `code.project_root` strings and compares them literally will stop
matching: `C:\data\out.tsv` is now `C:/data/out.tsv`. Records written earlier are not rewritten,
so a history spanning this change carries both spellings — compare with `pathlib.PurePath` on both
sides, or re-spell the stored value with `as_posix()`. On POSIX nothing changes at all, which is
exactly why the suite could not see this: `str(PosixPath(...))` and `_posix(...)` are the same
string, so no content assertion on Linux distinguishes the repair from its absence. The guard is
structural instead — `test_no_recorded_path_is_spelled_with_a_bare_str` now derives its scope
rather than matching names that end in `path`, and the six sites are inside it.

**And five assertions in the suite moved in the same commit**, comparing these fields against the
platform's native spelling. Leaving them would have reproduced `df4964b` exactly: seven jobs
green, Windows red, and a local gate that structurally cannot see the class.


### Fixed — a SEVENTH recorded path was spelled the platform's way, and the guard could not see it

Audit M, `guard-1` and `guard-2`. **Three parts, and every two-of-three combination was measured
RED, so they land in one commit.** No key is renamed, no digest convention moves, and R-9 is not
engaged — this is L-06's disposition applied to the field next door.

**`code.script_file` (`runprov.run.v1`, `run.py`) used `str()`**, twenty-two lines below the
`code.project_root` L-07 repaired in the same `"code"` dict and in no list this package keeps. On
Windows one record carried `C:/Users/lab` for `project_root` beside `C:\Users\lab\scripts\align.py`
for `script_file`. The ground for the repair is `_posix`'s own docstring — *the one spelling every
recorded path uses, forward slashes on every platform* — and the permanence of a history line, **not
a consumer:** derived by AST, **no comparison anywhere in the package reads this field**, and the
only one in the suite is a membership test for v1 records. So by L-27's rule the spelling was free
to change, which is what made it safe rather than what made it necessary.

**On Windows this moves a value where the field is absolute**, which is the `_caller_file` route; a
caller that passes `script_path=` records what it was given, unresolved, and that is unchanged.
Records written earlier are not rewritten. **Measured on the seven released histories: nothing
moves** — all seven record `script_file` relative (`corpus_scenario.py`), and twelve commands over
each of the seven trees are byte-identical before and after.

**And the guard was blind to the SHAPE as well as to the name.**
`test_no_recorded_path_is_spelled_with_a_bare_str` tested the TOP node of a keyed value: measured,
`verify.py`'s `_posix(path)` reverted to `str(path)` is RED naming the site, and the identical
revert written `str(path) if path else ""` left the **whole suite** at exit 0 — which is exactly the
shape `script_file` had. The scan now unwraps the arms of a conditional expression and the operands
of a boolean value before it looks for the call, with **one probe line per arm** so the widening
cannot become a no-op. A deeper walk of the value was measured and rejected: it reports the
legitimate `_posix(str(...))` inside `hashing.py`'s `onerror` as an offender and names
`script_file` under the wrong key, which is a report that misnames its own finding.

**The offender arm cannot be the demonstration for a single-site field, and the guard now says so.**
Its scope is the declared table united with the names the package actually spells `_posix`, and the
declared table is held equal to the derived one — so reverting the one site such a field has takes
the name off the derived side in the same stroke, and the EQUALITY assert fails first. Verified on
`project_root`: the revert is red accusing the table, and it never names the line. On POSIX
`str(PosixPath(...))` and `_posix(...)` are the same string, so no content assertion on this
platform distinguishes any of this from its absence; the hosted matrix is the instrument, exactly as
for L-06 and L-07.

**Six stale `file.py:line` citations are replaced by names** — four pointing at the `cwd` string
equality, which the commit that wrote *line 2165* is the commit that moved to 2178, and two in
`diff.py` pointing thirteen and twenty-six lines wide of the history projection's own fields. They
now name `Run._anchor` and `Run._append_history`. C-03 already decided this class: a line number in
a comment can be held by nothing, a function name can.


### Fixed — `symlink_target` was the fourth undocumented recorded path, inside the funnel itself

Audit M, M-01. `hashing.describe` records `os.readlink`'s answer, and `os.readlink` answers in the
platform's spelling: on Windows one record carried `out/link.tsv` for `path` and
`..\real\target.tsv` for `symlink_target`, **six lines apart, in the function whose docstring is
the invariant** — *`_posix` … applied here, at `describe`, because every input and every output goes
through it; one funnel, one rule, and no list of call sites to keep extending.* It is now
`_posix(link_target)`. No key is renamed and R-9 is not engaged. The one reader in the tree takes
`pathlib.Path(...).name` of it, which both spellings answer the same way.

**No released history can move:** none of the seven corpus trees registers a symlink, so no record
any released wheel wrote carries this field at all — which is also why the cross-version harness
could not have caught it.

**Both existing guards missed it, for two different reasons, and that is the part worth reading.**
The scope guard missed it because the name was in no list and the recorded value contains **no
`Call` node at all** to test. `test_inside_describe_every_str_is_wrapped_in_posix` missed it because
there is no `str(...)` here to find — its own docstring asserts that `describe` contains exactly
**one** `str(` call, which is true, and is exactly why asking *is there a bare `str`* harder could
never have found this.

**So the new guard asks about the VALUE instead, and derives what a path is from the operating
system.** `_posix` is replaced by a marking version, `describe` is run over a real file, a real
symlink and a real directory, and **every recorded string that names something on disk must carry
the mark.** There is no list of path-producing functions in it, so the next value that arrives from
a call nobody here has heard of is caught on the day it is recorded rather than in the audit after
it. It is also the only guard in this family that can fail on Linux: a mark is not a separator.
Measured — dropping `_posix` from `symlink_target` is red naming the field, while the two existing
guards stay green on that mutation.


### Fixed — `show` called a status-less record `ok` while the gate could not check it

Audit M, the second row the field-comparison table surfaced. Five readers spelled
`record.get("status", "ok")` — `show <target>`'s view, the artifact block, `render_yaml`'s entry,
`show`'s per-script counters and `log`'s text page — while `policy._finished_ok` spelled
`record.get("status")` and answered CANNOT_CHECK. **One history gave a reader two answers,
chosen by which command they typed.**

**The gate's default is the right one, and it is the one that stayed.** ADR-0018 R-3: an
unevaluable rule is never a pass. `_finished_ok`'s own docstring states the other half — *A
MISSING STATUS IS NOT A FAILURE* — and `diff._status` reaches the same answer in its own words,
*a missing `status` BLOCKS rather than compares*. So absence is neither verdict, and
`show.status_of` is where that third state is now named. `show.py` already stated the principle
four lines above the line that broke it, about the field next door: *a run that PREDATES the field
does not know the answer, and rendering "clean" for it would be the reassuring lie the flag exists
to stop.*

**Two of the five sites had nowhere to put a third state, and routing them naively would have
turned the lie into an accusation** — which is the part worth reading, because it is what the row
as filed would have produced:

* `log`'s page marks `!!` for anything that is not `ok` and then prints `FAILED <type>:
  <message>` thirty lines below. A status-less record would have been accused of failing with an
  empty message. It now prints `status  NOT RECORDED` instead, and only a RECORDED non-ok status
  reaches the failure clause.
* `show --format json`'s per-script tally has two buckets. An unknown status now increments
  **neither**, and `runs` beside them is what says so — `runs: 1, ok: 0, failed: 0`. **This adds no
  key to `runprov.show.v1`,** and it makes the tally agree with `log --format json`'s own `failed`,
  which has always counted explicit failures only.

**Behaviour change, stated:** for a record carrying no `status`, `show <target>` and `show
--format json` now report `unknown` rather than `ok`; the per-script `ok` count no longer includes
it; and `log`'s page marks it `!!` with a `NOT RECORDED` line. A record this package wrote is
unaffected — the only status-less line it writes is `runprov.start.v1`, which every reader drops
by name before any of this. No released history moves: twelve commands over each of the seven
corpus trees are byte-identical.

**And `export.py`'s RO-Crate `actionStatus` is the opposite invention and is NOT changed here.** It
is `CompletedActionStatus if rec.get("status") == "ok" else FailedActionStatus`, so a status-less
record is exported as an accusation — in a published interchange format, two paragraphs above the
same function's honest `runprov:status: null`. It is named in the guard's docstring so a reader does
not take the green as covering it; changing a field a third party reads is a decision of its own.

**The guard derives the permitted default from the writer rather than listing sites**: the module
that ASSIGNS `status` is found by AST, its verdict vocabulary with it, and no other module may
supply one of those words as a `.get` default. `run.py`'s history projection keeps its default and
is the one exemption, with the reason at the line — a KeyError raised in the writer loses the
record to protect it. Five mutations, each red and each naming its site, including the gate itself
defaulting to a pass.


### Fixed — five more renderers forged lines on the page a person reads

Audit M, escape-1/2/3 and two the seven findings did not name. K-21 escaped two renderers and
L-03 escaped five more at their emission points; **the hand-written list of renderers has now
been wrong four times**, and this is the fourth. The five that were still forgeable:

* **`verify.render_report`** — the artifact's **own filename, read off the disk**. A newline in
  it prints a standalone `OK           out/clean.tsv` verdict line inside a page whose real
  verdict is `STALE` and whose exit code is 1. Reproduced. **This is the page the shipped
  action prints:** `action.yml` runs `python -m runprov verify $root` inside
  `echo "::group::runprov verify"`, and `.pre-commit-hooks.yaml` runs it too. The other three
  channels the row named are not live — `inputs[].name` is already escaped at write time by
  `run._safe_for_pin`, and `via` and `scripts` go through `{!r}`.
* **`check.render`** — a `.py` file whose NAME carries a newline forges this page's own
  all-clear sentence, *no entry point opens files without recording them*, as a standalone line
  while the page is reporting a finding and exiting 1. The forged name must **end** in `.py` or
  the walk never sees it.
* **`impact.render`** — through **`step.script`**, not `outputs[].path`. `script` is a
  caller-supplied string needing no file to exist, so of the three this is the only one that
  reaches the page on **every** platform; the other two need a filename POSIX allows and NTFS
  does not. A forged line in a rebuild order is an instruction to rebuild something that was
  never recorded.
* **`chain.render`** — in **none** of the findings, and the most reachable route in the family:
  its first line is `# chain — {path}`, interpolating **one `sys.argv` argument**, so it forges a
  bare line on **stdout** with no record, no history and no file, on every platform. Escaped at
  each of its three returns, because there is no single join to escape at.
* **`__main__._render_lineage`** — every edge line interpolates a script name.

**The payload side is untouched, measured rather than asserted.** Seven released corpus trees
× fifteen recipes — every `--format json`, `yaml`, the export and the twelve text pages — are
**byte-identical**, 105 of 105 rows unmoved, after the instrument itself was fixed: the `chain`
rows are digests over a history that records the tree's own absolute path, so a per-run temporary
directory made them disagree on the **baseline**.

**Escaping is not censoring:** in all five the forged text still reaches the reader as
`\nGATE: MET (exit 0)\n` on the line it belongs to. Only its power to start a new line is gone.


### Fixed — stderr is escaped too, in three different shapes, because one would not do

Audit M, escape-4. L-23 escaped `gate`'s four stderr diagnostics and `_diag`'s docstring
declared that narrow scope deliberately — *a package-wide stderr transform is a different
decision*. This is that decision, taken in the three shapes the sites actually need. **The
package-wide `printable(message)` it was first filed as does not work, three ways:**

1. **It does not import.** `_report` is the one stderr emission point, and `terminal` imports
   `_report`, so `_report` importing `terminal` raised `ImportError: cannot import name
   'diagnostic' from partially initialized module 'runprov._report'` and the package did not
   come up at all. So `printable` and `printable_lines` **moved to `_report`**, down the import
   graph to the module that imports nothing from the package. Every module that needs them
   imports them from there; `terminal.py` keeps the comment saying why they left.

   > **CORRECTED [Audit O, product-5]: this said *nine modules*.** It was already wrong when
   > this entry was written, wrong again and differently when an audit measured it, and a later
   > commit changed the answer a third time -- and this was the copy a USER reads, surviving the
   > two sweeps that removed the same sentence from `_report.py` and `terminal.py`. **No number
   > belongs here at all**, which is the part worth keeping:
   > `test_the_transform_is_imported_from_one_place` asserts the PROPERTY -- that every user
   > imports it from `_report` and none from anywhere else -- and never a count, so the count
   > was never the claim this entry was making. **It does NOT assert the other half of its own
   > sentence**: a SECOND definition of `printable` elsewhere in the package is green, which is
   > an open row [Audit O, guards-11] and not something this entry should claim is held.
2. **It collapses every multi-line diagnostic.** A four-line `AUTO-DETECTED project:` note came
   out as one line of `\n` literals, and at least eight `diagnostic()` callers pass embedded
   newlines on purpose — which is exactly what `printable_lines`'s own docstring names as *the
   one way to get this wrong*.
3. **The whole suite was GREEN with that regression installed**, so the suite was no evidence of
   safety here.

**The three shapes:**

* **`_report._write`, per line.** Every `diagnostic()` call in `run.py` (27) and `sinks.py` (3)
  and every `summary()` line arrive here; each is split on its own separator and each line
  escaped. `\r`, `\x1b[2K` and stray control bytes are gone from the whole writer-side stderr
  surface. **A NEWLINE IS NOT CLOSED HERE AND CANNOT BE**, and the docstring says so: by this
  point the message is one string, and a forged separator is indistinguishable from a
  deliberate one. Multi-line notes still arrive as multiple lines — measured.
* **`run.py`'s `UNREGISTERED READ` warning, per field.** It names paths the run actually opened,
  and a newline is legal in one on POSIX. Reproduced: an unregistered read of
  `data/sneak.csv\nGATE: MET (exit 0)\nx` put a bare `GATE: MET (exit 0)` on stderr **from the
  writer, with no CLI involved**. Escaping `shown` at the site is the only place that half can
  be closed.
* **`__main__`'s in-flight banner, per line of the list it already joins.** Its `script` comes
  from a `.incomplete/*.json` marker **or from a `runprov.start.v1` line in the history with no
  marker file at all** — reproduced, platform-neutral, and invisible to both escaping oracles:
  the property guard's `_acted_on` whitelists `\n` by construction, and no corpus recipe
  produces an unfinished run.

**The other 51 `print(..., file=sys.stderr)` sites in `__main__` are NOT routed through one
transform.** Several are deliberately multi-line, and a single transform over them is the
regression above in a second place. 105 of 105 released-corpus rows are byte-identical.


### Fixed — the renderer set is DERIVED now, and the derivation found a fifth missed renderer

Audit M, escape-5, escalated to high. L-03 wrote a property test to retire the hand-written
list of renderers and then **attacked it through a declared list of record FIELDS**, so the list
moved out of the production code and into the probe. Six renderers stayed forgeable behind a
green suite, and **two of the test's own legs were refusal pages** — `verify` 255 bytes and
`check` 194 bytes, with `carries=False` — so reverting either renderer's escaping was green.

**The derivation.** `test_every_page_main_prints_reaches_an_escaping_chokepoint` reads
`__main__`'s own syntax: every expression reaching `print`, a `sys.stdout`/`sys.stderr` write or
a `for` loop that prints its target, resolved through `"\n".join(...)`, `+ "\n"`, a
comprehension and one local assignment. The payload side excludes itself — an expression whose
subtree calls `.dumps` is not a page — and the only names typed are the six **serialisers**
(RO-Crate/PROV, the Kubernetes manifest, the sbatch header, the YAML document and its banner),
each **held by equality against the derivation**, so an exemption that stops naming a printed
function is red too. Twenty-one renderers, fifteen of them text.

**And it immediately found the fifth miss: `prune.render`**, in none of Audit M's seven
findings, in no hand list, and as reachable as `chain` —
`prune --log 'prov\nGATE: MET (exit 0)\nx/history.jsonl' --dry-run` forges a bare line on
stderr with no marker, no history and no file, on every platform. It is also the renderer no
behavioural leg may ever reach, because `prune` DELETES; the structural half is the only thing
that can hold it.

**A newline-aware oracle, which is the one thing `_acted_on` cannot be.** `_acted_on`'s test is
`not (c.isprintable() or c in " \n")` — **`\n` is whitelisted by construction**, because it is
the page's own separator — so every newline-only forgery in this family reported `acted_on: []`.
The second oracle counts lines at the chokepoint: a line handed to `printable_lines` that
contains a newline is a line the page emits and the renderer did not count. It records them
**per renderer**, and three floors hold the legs' own liveness: twelve carriers, no carrier
without a renderer, and five named renderers that must each be reached.

**Three channels the fixture had none of**, two needing no file and so running everywhere: a
forged `script` on a run `impact` and `lineage` both print; an orphan `runprov.start.v1` line
with no record and no marker, which is the in-flight banner's only channel; and an artifact
FILENAME plus a `.py` filename carrying the forgery, behind a **probe** (not `sys.platform`) with
the reason stated — on a host whose names cannot hold a control character the defect cannot
exist.

**Nine mutations, each red and each naming its own site**, including the two vacuity
regressions: write the forged artifact without a pin and the guard names `verify <tree>` as a leg
that asserts nothing; take the orphan start line out and it names
`runprov.__main__.report`. And **the docstring's `THE PROPERTY NEEDS NO EXEMPTIONS` is
withdrawn**: it has three, and they are now written down.

**Two of the row's claims did not reproduce, and both are recorded rather than quietly dropped.**
The *under-detecting oracle* — `_FORGED_LINE not in splitlines()` never fires for a mid-line
forgery — is wrong: `str.splitlines` splits on `\r` too, so the clause goes red for all five
reverted renderers. The stronger position-independent form was added in front of it anyway. And
the artifact-FILENAME leg needs the **newline alone**: with the full four-line forgery in the
name, the sidecar's `provenance for:` line pushes `PIN_ANCHOR` past `PIN_STARTS_WITHIN` and
`verify` reports NO PIN, which would have made the leg vacuous in a new way.


### Fixed — `--format yaml` wrote surrogate escapes, which are legal JSON and illegal YAML

Audit M, escape-6, escalated to high: **the only one of the escaping family that was a wrong
record ON DISK.** `show._q` called `json.dumps` at the default `ensure_ascii=True` while its
sibling `_structure` twenty lines below passed `ensure_ascii=False` — **the only `ensure_ascii`
in the whole tree** — so one module rendered the same data two ways at the character level,
against ADR-0017 R-1.

**Above the BMP, `ensure_ascii=True` emits a surrogate pair, and a surrogate escape is legal
JSON and illegal YAML.** Measured end to end: `yaml.CSafeLoader` raises `ScannerError: found
invalid Unicode character escape code`, and `yaml.SafeLoader` returns a string that **does not
equal the record**. So `log --format yaml`, `show --format yaml` and the on-disk
`prov/*.prov.yml` and `prov/transformation_log.yml` carried a path that is not the path, and
libyaml refused the file outright. **No reprint fixes that once the original filename is gone**
— it is the precise failure the README blames the predecessor's log for. `ensure_ascii=False`
now on every arm of the YAML path: `_q`, `render_yaml`'s keys and its deep-nesting fallback, and
all three arms of `_scalar`.

**And it was held by nothing, in two independent ways.** `_q`'s docstring named
`test_rendered_yaml_parses_with_nasty_values` as holding the line. That test calls
`yaml.safe_load` — the **pure-Python** loader, which never raises on a surrogate escape and
silently hands back lone surrogates — and `NASTY`'s highest character was `é`, which is **inside
the BMP** and escapes to `\u00e9`, a form YAML accepts. A fixture that could not reach the case
and a loader that could not refuse it. `NASTY` now carries U+1F9AC, folded into an existing row
rather than added as a fourth because two sibling tests read its length, and the new guard
asserts the loaded value **equals** the record's string through `yaml.CSafeLoader`, skipped with
its reason where libyaml is absent. *It parsed* is the assertion that was green over this for a
whole release.

Three mutations, each red: `_q` back to the default, `_scalar`'s string arm back to the default,
and `NASTY` back to `é` — the last one failing with the reason rather than a `StopIteration`.
**No released history moves:** seven corpus trees × fifteen recipes, 105 of 105 rows
byte-identical. The README's pinned `hcv_genotyping/transformation_log.yml` is the
**predecessor's** hand-written log and nothing in `show.py` can move it.


### Fixed — WHY.md's deleted statement split is guarded by its own deletion notice

Audit M, guard-3. L-08 deleted three hand-typed size figures from WHY.md and left a
**literal-string tripwire on one of them**, so the split returns freely with fresh numbers and
the suite stays green. **The filed remedy — L-26's shape, a regex — is refuted three ways, each
measured:**

* `about ([\d,]+) (record|statement)` matches **README.md's `about 5,500 statements`**, which is
  the one gated figure in this tree and the one `ci.py` asserts against coverage's own totals. It
  also matches plausible future prose: *a history of about 3,000 records*.
* it misses a reworded return — *roughly 3,400 lines that record* is the same claim and the same
  drift, and no pattern tight enough to avoid the false positive above catches it.
* **L-26's instrument transplanted literally is RED AT HEAD.** `[\d,]+ (?:statements|branches)`
  finds `**514 statements**`, which WHY.md keeps on purpose as a dated fact about 2026-08-18 and
  explains in the same paragraph. A regex cannot tell a live claim from a dated historical one,
  and WHY.md legitimately holds one of each.

**So the guard is the positive form.** WHY.md documents its own deletion — *THE STATEMENT SPLIT
THAT STOOD HERE IS DELETED [L-08]* — and that paragraph was guarded by nothing. Its presence can
pass, cannot false-positive on prose, and fails exactly when somebody rewrites the bullet, which
is the only route the split can return by. **It is a tripwire and not an instrument**, and the
test says so: it measures no figure. Measured red by rewriting the bullet with fresh numbers —
the mutation the old literal tripwire stays green for.

### Changed — `printable`'s docstring now says the non-breaking spaces are escaped, and why

Audit M, escape-7, **REFUSED as a code change.** `printable` escapes U+00A0 and U+202F, which
French typography puts before `:` `;` `!` `?` and which Word and LibreOffice insert
automatically, so a French laboratory's policy `why` renders `contrôle\xa0: chaque run`. Every
measurement in the row reproduces and **none of them is a defect**: the contract is *a space
survives and nothing else non-printable does*, and the accented letters, CJK and em dash the
docstring promises all pass.

**The remedy — widen the survivor set to `unicodedata.category(c) == "Zs"` — has a coupling it
did not mention.** The escaping guard's oracle is `c.isprintable() or c in " \n"`, so letting
the Zs category survive in production would make the first `why` a French laboratory writes with
a non-breaking space turn that guard **RED over a legitimate character**. Today the suite is
green only because no corpus page contains one. Widening the set means widening the oracle in the
same commit, and neither is worth a legible space. The docstring now records the behaviour, the
reason, and the coupling; the code is unchanged.


### Tooling — `build` 1.6.0 → 1.6.1, by hand across all four pin sites

**Applied by hand rather than by merging Dependabot's pull request**, which is this project's
settled practice and the reason is unchanged since 0.2.0: Dependabot edits `pyproject.toml` alone,
and the version is pinned in **four** places — the `dev` extra plus a `pip install` line in each
of `test.yml`, `publish.yml` and `selfhosted.yml`. Dependabot does not read workflow `run:` lines.

**Two guards said so, which is why the half-done bump could not be merged quietly.** Its pull
request went red on six of eight legs:
`test_every_pinned_tool_in_a_workflow_matches_the_dev_extra` reported *"a workflow installs a
version pyproject does not name"* and named all three files, and
`test_every_pinned_tool_version_agrees_across_pyproject_and_the_workflows` added the reason —
*"so the gate CI runs is not the gate you run"*.

**Bumping only the workflows would have been the same defect mirrored.** `pyproject.toml` on `main`
still said 1.6.0, so the four have to move together or `main` goes red in the other direction.

Verified before the pins moved, because `publish.yml`'s copy of this pin builds the artifact that
is uploaded to PyPI and a PyPI file can never be replaced: `build==1.6.1` installed, then
`ci.py build` — `release-check`, the build, `twine check --strict` and the wheel installed into a
clean venv where it must record a run — **rc=0**. Nothing new was reported.

### Tooling — `ruff` 0.16.6 → 0.16.10, by hand, across a DIFFERENT four pin sites

**"Four sites" is not a constant; it is per tool.** `build` lives in the `dev` extra plus a
`pip install` line in each of `test.yml`, `publish.yml` and `selfhosted.yml`. `ruff` lives in the
`dev` extra, `test.yml`, `selfhosted.yml` — `publish.yml` does not lint — and in
`.pre-commit-config.yaml` as `rev: v0.16.10`, **spelled with a `v` the others lack and therefore
invisible to a `name==version` search**. Both counts are four and neither set is the other.

**A formatter is a moving specification, so this bump was verified before the pins moved rather
than after.** `test.yml` carries the reason in a comment: the lint gate once went red *without a
commit*, on ruff 0.16.2, for a construct 0.15.15 had accepted, on a push that touched neither.
`.ruff.toml` selects eleven rule families (`E F I N UP ANN S B C4 PT RUF`), so a patch release has
room to add a rule.

Measured at 0.16.10, in a throwaway virtualenv **beside** the repository so the gate stayed
runnable at 0.16.6 if the new version had anything to say:

| check | result |
|---|---|
| `ruff check .` | All checks passed |
| `ruff format --check --diff .` | 78 files already formatted |
| `ci.py lint` (ruff ×2, `mypy` 2.3.1, attribution-check) | rc=0, 552 commits |

**Nothing new was reported, so no code changed** — the pins moved alone. The 78 is the whole tree:
it read 75 before `tools/bench.py`, `tools/claims.py` and `tests/conftest.py` were added this week,
and that arithmetic is the evidence the probe swept everything rather than a subdirectory.

**One thing no test can see, checked by hand: that the `rev:` tag exists.**
`test_the_pre_commit_ruff_matches_the_one_the_gate_enforces` compares two *strings*, so it is
equally satisfied by a tag that was never published — and a `rev:` naming a nonexistent tag breaks
`pre-commit` for every contributor while the suite stays green. `git ls-remote --tags
astral-sh/ruff-pre-commit` reports `refs/tags/v0.16.10`.

**Three guards, demonstrated in copied trees rather than asserted:**

| tree | result |
|---|---|
| all four at 0.16.10 | 3 passed |
| `test.yml` behind | 2 failed — *"test.yml pins ruff==0.16.6, dev extra says 0.16.10"* |
| `.pre-commit-config.yaml` behind | 1 failed — *"pre-commit runs ruff 0.16.6 while the gate enforces 0.16.10"* |
| `pyproject.toml` behind | 3 failed — naming **both** workflows and the hook |

Dependabot's pull request proposed 0.16.10 from a branch still named `ruff-0.16.9`: it re-targeted
the branch in place, so the branch name is not the version and only the diff says what is offered.

Also removed a drifting literal this bump would have falsified: the docstring of
`test_every_pinned_tool_version_agrees_across_pyproject_and_the_workflows` explained its own blind
spot by quoting `rev: v0.16.6`, the then-current value. It now names the *spelling* instead of the
version, which is what the sentence was always about.


### Fixed — `pre-commit` could rewrite the frozen corpus, which `.gitattributes` already forbade from the other direction

**`end-of-file-fixer` appended a newline to 21 files under `tests/corpus/`** — every
`prov/*.prov.json` record, which are the only files of the corpus's 149 without one, because that
is how every released wheel wrote the sidecar. Confirmed against today's package, whose record
still ends `}`. So the corpus was **faithful**, and the hook would have made it assert a byte no
released version ever wrote. `tools/corpus.py` already has the sentence: *a corpus that had to be
edited to be moved would be measuring the editor.*

**The rule was already written down, in the other direction.** `.gitattributes` marks
`tests/corpus/**` and `tests/fixtures/**` as `-text` because their bytes are the subject, and a
test asks `git check-attr` so a third such directory cannot arrive unprotected. That stops **git**
rewriting them on checkout. Nothing stopped a **hook** rewriting them on commit, and
`.pre-commit-config.yaml` carried no `exclude:` at all. The scope pattern again: a rule that was
right, and a second place it never reached.

**It was silent, which is why the comment was not enough.** With all 21 records rewritten the suite
reported **1 247 passed, 5 skipped — identical to the baseline**, same five named skips, in a copied
tree that included `.git` so no check was merely absent. No assertion anywhere reads those bytes.

**And the exposure was not hypothetical.** `ci.py setup` runs `pre_commit install` and
`CONTRIBUTING.md` tells every contributor to run it; nothing in CI or the suite runs the hooks, so
their redness was invisible to the gate. The sharp case is a release: the corpus is regenerated by
hand when a version ships, which is exactly when those files are staged — so the next captured
version would have carried a newline the wheel never wrote and read as a **record-format change in
the package**, the one thing the corpus exists to detect.

Found by **running** `pre-commit run --all-files`, not by reading the config. It had never been
green: it also rewrote one trailing space at `README.md:826`, now gone.

**THE GUARD:** `test_every_byte_asserted_directory_is_excluded_from_every_hook_that_rewrites_files`
— the hooks are read from the config, the protected directories are asked of **git**, and the only
list is an eight-line registry saying which hooks WRITE and why, held to the config by an
**equality** so neither an unclassified hook nor a dead entry can survive. Demonstrated red four
ways in copied trees: one `exclude` removed, a new writing hook with none, a hook nobody
classified, and — the informative one — **`tests/corpus/** -text` deleted, where it goes quietly
GREEN** because its subject is derived from `.gitattributes`. That case is caught by the
line-ending test beside it, which quantifies over every file under `tests/` instead. Neither is
total alone; the pair is, and the docstring says so.

The ruff hooks are excluded too, though no `.py` lives under either directory today: a
digest-asserted `.py` fixture must not be reformatted either, and the exclusion has to be in place
before that file arrives rather than after.


### Fixed — `open_output` refuses **40** binary suffixes, not 15, and the README said 15 in a heading the claim report had exempted

**The second shipped false claim this tool has found.** `README.md`'s heading read *"refuses 15
formats and gives 23 a sidecar"*, and two bullets below it said the same. 15 was right about a
design the code had left: it counted the binary suffixes inside `PIN_UNSAFE`, and the refusal is
keyed off **`PIN_BINARY`**, which holds **40**. `run.py` documents the move in a comment — *"25 of
the 40 binary suffixes are not in that table"* — and 15 + 25 = 40.

*"Gives 23 a sidecar"* was wrong in kind as well. 23 is a real figure (`PIN_UNSAFE` minus the
binary ones) but the sidecar is the **default for any suffix outside the allowlist**, not a closed
set: the question asked is *is this format known to take a `#`*. The heading now says what the
code does, and `PIN_BINARY` 40, `PIN_INLINE` 17 and `PIN_UNSAFE` 38 are all read live on every run.

**And `tools/claims.py` had exempted that heading as an illustration.** Its `example` rule treated
a leading `#` as a shell comment, so **every `##` Markdown heading** was classified *not a claim* —
including the one carrying a false claim. A heading is the most-read line of a section. The
alternative was never needed: fenced blocks are skipped entirely and an indented transcript is
caught by the four-space alternative. Measured before removing it: exactly two lines matched `#`
and nothing else, both headings.

### Added — the claim-count RATCHET, with the rule's digest beside the number

`docs/claims-baseline.txt`, written by `python ci.py claims-baseline` and held by
`test_the_unaccounted_claim_count_is_exactly_the_committed_baseline`, **in the default gate**. The
report's LIST stays out of the gate because it is red on arrival; its COUNT is green the day it is
written. Report, then ratchet, then gate — all three now exist.

**An equality, not a ceiling.** `<=` lets the committed number rot upward while real work goes
unrecorded, and a ratchet that never tightens is not a ratchet. A fall is as red as a rise and the
message says which: down means regenerate, up means a claim arrived that nothing accounts for.

**THE DIGEST IS WHY THIS IS NOT A LIE WITH A NUMBER ON IT.** The count is a property of the
detection rule as much as of the document, so the baseline stores a sha256 of `NUMBER`, the
`_KINDS` patterns, `_SUPERSEDED_DECLARES` and the `_BOUND` registry — not the kinds' prose reasons,
which change no verdict. On a rule change the test **refuses to compare** rather than banking a
fall nobody earned. Demonstrated: tightening one `_KINDS` pattern moves the digest to
`a579f782…` and the test says the committed 126 *"is NOT comparable with today's count"*.

Red five ways in copied trees: a number added to the README (**up**), an unaccounted line removed
(**down**), the rule tightened (**not comparable**), the baseline deleted (**nothing holds the
count**), and a baseline of 0 (**the rule has stopped finding anything**, which reads exactly like
a clean document). The test also asserts the step its own messages name actually exists, and that
it is **not** a default step — a step that rewrites the baseline inside the gate would make every
rise green by overwriting the number meant to refuse it.

### Fixed — the claim report counted its own strongest verdict as its weakest

`classify()` knew only about `_KINDS`, so a line whose number is BOUND fell through to
`unaccounted` — **five of the six did**. The denominator was wrong in the one direction that
matters: *binding a claim did not reduce it*, so a ratchet built on it would have been insensitive
to exactly the work it exists to encourage. A line is credited only if it carries **one** number,
checked rather than assumed, because a line holding a bound number beside an unbound one would be
credited whole and `resolved` is the weak verdict.

A `superseded` kind joins it: figures quoted inside a correction note that withdrew them, which
**must not** resolve. Eleven lines were unaccounted purely for sitting in one, seven written before
this tool existed — so making a claim honest *raised* the count of claims nothing accounts for, a
ratchet pushing the wrong way. The block must declare itself (`CORRECTED`, `superseded`, *"An
earlier version"*, …); an undeclared blockquote stays unaccounted, because a blockquote is also how
this document writes an aside and an aside can make a live claim.

**The movement, decomposed, because a baseline whose denominator moved silently is worthless:**

| | unaccounted | |
|---|---|---|
| the figure reported on 2026-10-08 | **139** | |
| bound lines credited | 134 | −5 **rule** |
| `superseded` kind added | 127 | −7 **rule** |
| the false heading corrected | 129 | +2 **work** |
| four suffix-map bindings | **126** | −3 **work** |

So **−12 of the 13 was the rule moving and −1 was work.** The baseline is committed at 126 under
rule `a8c1ec0d…`, and the first thing it records is that most of its own improvement was not
earned.

Two drifting literals went with it: `ci.py claims()`'s docstring said *"139 lines"* and so did two
test docstrings — a stale number inside the description of the tool that exists to find stale
numbers. Replaced with the baseline's name, not an updated figure.


### Fixed — the README's `PIN_UNSAFE` table listed 34 of 38 suffixes, and nothing was holding it to the constant

The four it omitted were `.bgz` `.bz2` `.hdf5` `.npz`, **all from the binary row** — so the table
under-reported what `open_output` refuses, in the same section whose heading over-reported it by a
different error. Two drifts in one section, in opposite directions, neither visible to a reader
who trusted either.

**THE GUARD:** `test_the_readme_pin_unsafe_table_is_the_constant_and_says_which_rows_RAISE`.
`test_the_readme_documents_the_in_band_allowlist_exactly` already bound the format table's in-band
row to `PIN_INLINE`; this is that rule reaching the second table, which is the scope pattern the
first one was filed for.

**Two assertions, because a suffix can be present and in the wrong place.** The set of suffixes
catches an omission; the **disposition** — which rows say `raises` — catches the worse case, a
suffix documented as getting a sidecar while `open_output` raises on it. A reader checks the
column, not the row count. The `raises` test reads the LAST COLUMN rather than the whole row, so a
reason mentioning the word cannot promote a sidecar row.

**`raises` is `PIN_UNSAFE & PIN_BINARY`, not `PIN_BINARY`**, and that subtlety is in the docstring:
`PIN_BINARY` holds 40, this table is the map of *reasons*, and a binary suffix needs no reason
recorded because the text handle settles it first. So the table is held to the refusals it
documents, and the 40 is bound separately by `tools/claims.py` against the heading that states it.

Red four ways in copied trees: a suffix dropped, a suffix invented (`.rtf`), a refused suffix
documented as a sidecar, and the table's own header renamed — which fails with *"the README no
longer has a `| suffix | why ...` table to read"* rather than passing over an empty set. The table
is located by that header and not by a line number, because every README edit moves lines.

### Changed — `.pre-commit-config.yaml` runs `ruff-check`, not the deprecated `ruff` alias

`pre-commit` printed **`ruff (legacy alias)`** on every run — a deprecation notice nothing was
reading. Upstream renamed the hook and kept `ruff` as a documented `# Legacy alias` whose `entry`
and `types_or` are byte-identical, so this changes no behaviour; that was read out of
`ruff-pre-commit`'s own `.pre-commit-hooks.yaml` at the pinned rev rather than assumed. An id that
upstream later drops fails for every contributor at once.

**No test can see a bad hook id, and that limit is worth stating.** A hook id is validated only by
*running* `pre-commit`, which no CI job does. What the suite does hold is the agreement between the
config and the guard's registry: `test_every_byte_asserted_directory_is_excluded_from_every_hook_
that_rewrites_files` compares them as an **equality**, so reverting the config to `ruff` fails with
*"unclassified in this file: ['ruff']; named here but no longer in the config: ['ruff-check']"* —
in both directions. Verified by running all eight hooks: green, the tree untouched, and the
`(legacy alias)` line gone.


### Changed — the claim baseline carries TWO digests, so a move attributes itself [RULE: 126 → 115]

**One digest could not tell work from the rule, and that is what the ratchet is for.** Both kinds
of change move the count and they mean opposite things: tightening a `_KINDS` pattern lowers it
with **no work done at all**, while adding a binding lowers it *because somebody bound a claim*.
The single digest fired *"not comparable"* on both — so honest work tripped the alarm meant for a
fall nobody earned, and **an alarm that fires on good news is one people learn to silence.**

Now `detection` (`NUMBER`, the `_KINDS` patterns, `_SUPERSEDED_DECLARES`) makes the gate **refuse
to compare**, and `bindings` (`_BOUND` plus `ci.py`'s `_SCALE_FIGURES`) only changes which sentence
the failure prints. The failure now states the attribution instead of asking for it:

| what moved | what the gate says |
|---|---|
| the detection rule | *"NOT comparable with today's count … record the move as RULE"* |
| the bindings, count down | *"this fall is WORK: claims were bound"* |
| nothing, count down | *"the README itself lost a number"* |
| nothing, count up | *"a number arrived that nothing measures"* |

### Fixed — three kinds of line were counted as claims nothing accounts for [RULE: −11]

* **`exit-code` was far too narrow (−7).** `\bexit code\b` cannot match *"Three exit codes"*, and
  the outcome-word list named four of the dozen phrasings this document uses — so eight lines
  saying nothing but *which exit status means what* sat in the denominator. Widened to the plural,
  `exit status`, `--exit-code`, and the real outcome phrasings.
* **A `file-descriptor` kind (−3).** `0`, `1` and `2` as POSIX descriptor numbers are identifiers,
  not measurements. Placed **last**, so it can only take lines from `unaccounted` and never from a
  kind above it.
* **`ci.py`'s `_SCALE_FIGURES` lines were uncredited (−1).** Two README figures are bound and
  gated already, by `scale_drift` against the coverage JSON. The claim report did not know that
  registry existed — **the same defect as `classify()` not knowing about `_BOUND`, in the second
  registry.** They are reported as `elsewhere` rather than `bound`, because this tool has no
  coverage data and so cannot verify them; what it can do is stop calling a line *accounted for by
  nothing* when something holds it. The patterns are **imported from `ci.py`**, never copied.

**What was deliberately NOT widened.** A bare `[012] in the` would have absorbed one more line —
1762, whose `exits` sits on the **previous** line, a wrapped sentence under a line-based tool. That
line stays in the denominator rather than buying it with a phrase that would exempt any
`1 in the …` anywhere in the document. **An over-absorbing kind is worse than the gap it closes,
because the gap is visible and the exemption is not.**

**Every line of this entry is RULE, none of it work: 126 → 115 with no claim bound.** The baseline
records it as such, and the three failure directions were demonstrated in copied trees. The fourth
— a fall attributed to WORK — is demonstrated by the next entry, which earns one.


### Added — three README figures bound to derivations over this repository [WORK: 115 → 113]

**And the baseline proves it was work rather than asserting it.** The `detection` digest is
byte-identical to the previous entry's (`a9b8aa3f…`) while `bindings` moved
(`67c15e6c…` → `b893d676…`), so the fall cannot have come from a loosened rule. The gate said so
itself before the baseline was regenerated — *"The BINDINGS moved and the detection rule did not,
so this fall is WORK: claims were bound"* — which is the fourth attribution message, demonstrated
for real here because the mutant written for it in the previous commit was badly chosen.

A **second registry**, `_DERIVED`, because these are derivations and not constants: `_BOUND` reads
a module attribute, and no attribute holds *how many tests there are*. The split keeps the rule
intact — the registry holds the **pair**, a sentence and how to compute it, and still never holds
the value.

| the sentence | derived from | tolerance |
|---|---|---|
| *"about 1,200 tests"* | `^def test` in the suite's one module (**1 153**) | 10% |
| *"about 4,300 uses of `tmp_path`"` | the README's own `grep -oE` (**4 386**) | 10% |
| *"60 formats, 0 failures"* | `len(CASES)` in the format matrix (**60**) | exact |

**The tolerance is the document's own convention, not a convenience.** The README states it beside
these figures and `ci.py`'s `SCALE_TOLERANCE` is the same 10% with the same argument — *a number 5%
out still conveys the scale; one 17% out does not*. An exact binding on *"about 1,200 tests"* would
be red on the next test added, and a guard that is red on correct work is one that gets deleted.
The slack is measured against the **live** value, never the stated one: dividing by the document's
own figure would let a drifting number widen its own window.

**`len(CASES)` is LOADED, not pattern-counted.** `^CASE(` gives **57** and the module builds
**60** — three calls are indented, one in a loop and one inside a docstring. A pattern count would
have bound the sentence to a number the program never produces: wrong in the same way the claim
was. Safe to load, and measured rather than hoped — every optional library the matrix uses
(`h5py`, `anndata`, `zarr`, `pyarrow`, `torch`, `openpyxl`, `pyreadr`, `onnx`, `safetensors`) is
**absent** from the gate's virtualenv and the module still builds its 60 cases, because
`requires=` defers all of them.

**One of the three adds a check without moving the denominator, and the tool says so.** Line 1370
carries *"60 formats, **0** failures"* — two numbers, and the second is a measured run result that
nothing can re-derive. The one-number safeguard therefore refuses to credit the line, which stays
unaccounted while the 60 is now compared live on every run. **The count is not the only measure of
progress**, and a tool that silently credited the whole line would have traded a real check for a
smaller number.

Red four ways: beyond tolerance (*"says 2000 and the code says 1153, DRIFTED beyond 10%, 73.5%
out"*), **within** tolerance (passes — the slack is real, not decoration), the sentence removed
(`VACUOUS`), and the exact binding off by one (*"says 59 and the code says 60, DRIFTED beyond 0%"*).

**A note on how these three were chosen: by hand, because the automated search does not work.**
A sweep over all 142 module-level constants looking for their values in unaccounted lines returned
**113 hits, essentially all coincidence** — small integers appear everywhere in prose, and with no
scoping the base rate swamps the signal. Worse, its most plausible hit proposed binding *"60
formats"* to `verify.FIELD_SHOWN`, which is 60 and has nothing whatever to do with formats, and
**that binding would have passed.** Which is the argument this file already made in its own
docstring: nothing in a sentence's text says which constant it is about; a human decides, and the
registry is where that decision is written down so the next reader can disagree with it.


### Fixed — three detection defects, and the POPULATION is ratcheted too [RULE: 113 → 84 of 267]

**`UTF-8` was a measurement (−7, and −17 from the population).** `NUMBER`'s lookbehind forbade a
digit after a word character or a dot, but not after a **hyphen** — so `UTF-8`, `PEP-639`,
`pre-PEP-639`, `kill -9` and `exit-2` all read as measurement-shaped literals. A digit after a
hyphen is a name's own character; a digit after a space still counts, so *"a 3-taxon tree"* remains
measured and `UTF-8` is not.

**An alternative that could never fire (−3).** The widened `exit-code` kind added
`` \b`[012]` (?:against|family)\b `` — and a word boundary needs a word character on one side,
which a backtick is not, so that alternative was **incapable of matching anything at all**. It was
written in the same commit that widened the kind and nothing tested it. Three lines stayed in the
denominator behind it. `when` joined the outcome list in the same pass.

**A `code-literal` kind (−19).** A line whose every number sits inside inline `` `code` `` makes no
numeric claim in prose: `configure(heartbeat=0)`, `os.kill(pid, 0)`, `SystemExit(0)`,
`df.shape[0]`, `kill -9`, `records_fetched: 41920`, `fetch-depth: 0`. All nineteen were read
individually before the kind was accepted — **an over-absorbing kind is worse than the gap it
closes** — and it is applied **last, after every pattern kind**, so a more specific reason always
wins: *"the one that matters is `1` against `2`"* is now an exit-code line, not a code literal.

### Added — the baseline records the POPULATION, not just the numerator

**The unaccounted figure is a numerator, and a numerator alone is the floor shape this repository
keeps finding.** Tightening `NUMBER` drops lines out of the population entirely: the numerator
falls while *nothing was accounted for*. Measured on the way in — **113 → 84 came with 284 → 267**,
so **seven of those twenty-nine lines simply stopped carrying a number.** Without the population
beside it that reads exactly like work.

| | before | after |
|---|---|---|
| lines carrying a number | 284 | **267** |
| of which accounted for by nothing | 113 | **84** |
| share unaccounted | 39.8% | **31.5%** |

Both are now equalities in the gate, and the two failure routes were demonstrated separately: a
population move **without** a rule change fails with *"the DENOMINATOR moved, so a change in the
figure below is not comparable even if the digests match"*; a population move **because** the rule
changed is refused earlier, by the detection digest. The non-vacuity assertion now also requires
`population > live`, because a population no larger than its own numerator means the rule has
stopped classifying anything.

**Every line of this is RULE: 113 → 84 with no claim bound**, and the baseline proves it — the
`bindings` digest is byte-identical to the previous entry's while `detection` moved.


### Added — `log --limit` is asserted to be a view, which nothing had ever checked

The README says *"`--limit` is a view, never a trim … asking for the last five shows five and
leaves the other 99,995 exactly where they were — verified by sha256 before and after"*, and **no
test existed**. Found while auditing the claim surface rather than while reading the suite:
`tools/claims.py` reported the sentence as accounted for by nothing, and the search for what might
account for it turned up nothing at all.

`test_log_limit_is_a_view_and_never_writes_to_the_history` builds a thousand-run history, takes its
sha256, runs `log --limit 5`, and asserts the **bytes** are identical afterwards. The bytes rather
than the record count, because a reader's fear is specific: a command that reads a hundred thousand
records and prints five might have rewritten the file to the five it kept.

### Added — two more README figures bound [WORK: 84 → 82]

`bounded at 200 characters` → `__main__.UNREADABLE_SHOWN`, and `fewer suffixes than the 40 above`
→ `run.PIN_BINARY`. `detection` is unchanged while `bindings` moved, so the gate attributed the
fall itself before the baseline was regenerated.

**Both were found by reading the code, and that is the point.** A sweep of all **142** module-level
constants for their values in unaccounted lines returned **113 hits, essentially all coincidence** —
small integers are everywhere in prose. A scoped version requiring the constant's *name* to share a
word with the sentence returned **one** hit, and **missed `UNREADABLE_SHOWN` entirely**, because
that name contains neither *bounded* nor *characters*. No heuristic finds these; a person reads the
sentence and then the code.

### The measured-once residue is not a backlog of unharnessed measurements

Measured before building anything, because the obvious remedy — a harness that re-measures each
figure and retains the result — turns out to have almost nothing to hold:

| candidate | verdict |
|---|---|
| *"two identical runs both report 80 artifacts CHANGED"* | measured a **bug since fixed**; the condition cannot be recreated |
| *"a sweep that parsed 647 files is a clean bill"* | a **hypothetical illustration**, not a measurement |
| *"`hatchling` emits 2.5"* | needs the build backend, which is deliberately **not installed**, so it needs network and these gates are offline |
| *"leaves the other 99,995 exactly where they were"* | a **behavioural claim** — the remedy is a test, which is the entry above |
| *"a desktop session at 8 138 MiB"*, *"392 MB"*, *"3.1 s → 4.9 s"* | this host, at that moment |
| *"295 entries"*, *"2,453 records"*, *"17,149 entries"* | another tree, or a file appended to daily |

So the category splits three ways and only one of them wants a harness: **unguarded behavioural
claims want a test**, **permanently historical observations want a registry entry saying why they
can never be re-measured**, and only a genuinely re-runnable deterministic measurement wants a
retained artifact — of which the residue holds approximately one.

**The preventative mechanism is therefore the ratchet that already exists**, whose default is
`unaccounted`: a new figure that binds to nothing stays visible and reds the gate on arrival. What
is still missing is the historical registry, so the residue becomes a work list with reasons rather
than an anonymous number.


### Added — the historical registry: the residue is 82 either way, but 45 of it now says WHY

**The residue did not fall and that is the point.** 82 lines, now **37 nobody has examined** and
**45 examined and found permanently unverifiable**. Recording a reason is **not a check gained**, so
the two are counted apart, both are ratcheted, and **the sum is asserted as well** — moving a line
from one to the other lowers a number and raises another by the same one, and a reader watching
only the first would read bookkeeping as progress. Only a binding, a test or a deleted sentence
moves the sum.

Each entry carries a category *and* a specific subject, because a category alone is an excuse with
a label on it:

| category | why it can never be re-measured | n |
|---|---|---|
| `other-tree` | measured on a file or repository that is not this one | 14 |
| `this-host` | a timing, memory or platform fact of one machine at one moment | 13 |
| `third-party` | needs a library or tool this project deliberately does not install | 8 |
| `illustration` | a hypothetical figure chosen to make a point, measuring nothing | 5 |
| `interpreter` | a property of one CPython version, and four are supported | 3 |
| `fixed` | measured a defect since repaired, so the condition cannot be recreated | 2 |
| `ci-history` | a point-in-time query of the hosted CI, which moves on every push | 2 |

**What is deliberately absent, and this is the load-bearing part.** A figure that *could* be checked
does not belong here however inconvenient it is to check. *"it reports an edit to line 3 as line 4
breaking"*, *"`ambiguous` is 0 by construction"* and *"digests `True` as the integer 1"* are
behavioural claims about live code: they stay in `unaccounted` until somebody writes the test. **A
registry that absorbed those would be the exemption list this one exists not to be.**

**Three guards, each demonstrated red in a copied tree:**

* **a dead entry** — an exemption whose README sentence has gone *"is an excuse with no subject"*;
  this file has already shipped one decoration that checked nothing.
* **an idle entry** — one landing on a line something else already accounts for *"lower[s] the
  residue without examining anything"*. Checked by asking what the line would be **without** the
  registry; the mutant aimed an entry at the bound `PIN_BINARY` heading and it named line 2733.
* **a removed entry** — `historical` 45 → 44 is red even though the **sum** is unchanged, because
  each number is held separately.

Every pattern must match **exactly one** line: zero is a dead entry and two is an entry that cannot
say which sentence it explains.


### Added — every command the documentation tells you to run must exist

**This project has shipped an instruction that did not run.** `docs/public-surface.txt` told a
reader to `python -c "import tests.surface"`, which is not a thing; `ci.py surface`'s docstring
records the lesson — *an instruction that does not run is worse than none, because the reader tries
it before disbelieving it* — and nothing stopped the next one.

**It is a release concern, not tidiness.** `CONTRIBUTING.md` carries *"Cutting a release, in
order"*, the sequence a human follows on tag day. A renamed step leaves that sequence naming a
command that does nothing, and the step it would silently skip — `ci.py matrix-check` — is the only
one that looks at **Windows** before a tag. Discovering that afterwards means a published version
that can never be replaced. Demonstrated: renaming `matrix-check` to `check-matrix` fails naming
`CONTRIBUTING.md` and listing the steps that do exist.

Derived from both sides — the commands come from the documents by pattern, the answers from
`ci.py`'s own `STEPS` and the filesystem — so a step added or renamed tomorrow is covered without
editing the test. Only the two spellings a reader can type are read: `ci.py <step>` and
`tools/<script>.py`. A `runprov <subcommand>` is already held by `CORPUS_RECIPES`, and a bare grep
for one matches prose like *"runprov directly"*.

**AND THE FIRST VERSION OF THIS GUARD HAD THE FLOOR SHAPE IT WAS WRITTEN TO CATCH.** It kept one
total of commands seen and asserted `>= 5` — a floor over a **mixed** population, so breaking the
`ci.py` pattern left the `tools/` matches carrying the count and the test passed. Found by mutating
the pattern to `ci\.pyZZ` and watching it go green. Counted per pattern now, with **both** required
to be non-zero: *an exhaustiveness assertion is only as total as the primitive it quantifies over.*
Both blind-pattern mutants are red.


### Added — the README's DOI example is held to the version `CITATION.cff` declares

**A post-release step with no guard.** After a tag: capture the corpus, record the new DOI in
`CITATION.cff` **and in the README's version example**, open a fresh `[Unreleased]`. The corpus half
has a guard with a one-release grace; the DOI half had none — so the README would go on citing the
previous release's version DOI, silently, **in the file that goes to PyPI**, beside a sentence
telling a reader to cite it.

Both sides derived, so no figure is written down twice: `CITATION.cff` is parsed as YAML and the
pairing is already in it — each identifier's description names its version *permanently* — and the
README is read for the two DOIs it states. The test names no version and no DOI.

**What it does at the next release is the point:** the moment `CITATION.cff` is bumped to 0.8.0 with
its new identifier, this fails until the README's example follows. Both edits belong in the same
post-release commit, and now one cannot land without the other.

Red four ways: the release happened and the README is stale (*"the example is for 0.7.0 and
CITATION.cff declares 0.8.0"*), the concept DOI disagrees between the two files, the right version
paired with the wrong DOI, and the pairing `CITATION.cff` carries made unreadable — which fails on
the non-vacuity assertion rather than passing over an empty map.


### Fixed — the claim surface audited `README.md` while this project ships six documents

**The sharp instance.** `README-pypi.md` states `observe.MAX_CALLS` in its own words — *"the
observer stops itself after 50 000 calls"* — and nothing bound it. Change that constant and
`README.md` reds the gate while **the PyPI page ships the wrong number**, in a file PyPI can never
replace, and which the suite itself calls *"frozen into the wheel at upload and the ONLY page most
people who find this project will read"*. The scope pattern again: a rule that was right, reaching
one of the places it applies.

Demonstrated closed — `MAX_CALLS` → 25 000 now fails naming **both** pages; a number added to
`SECURITY.md` is caught; a newly tracked `ROADMAP.md` is caught.

| | before | after |
|---|---|---|
| documents audited | 1 | **6** |
| lines carrying a number | 267 | **403** |
| unexamined / historical | 37 / 45 | **85 / 46** |

**The residue rose because the subject grew, not because anything regressed** — which is exactly
what the `population` field was added for, and the detection digest moved so the gate refused the
old baseline rather than quietly accepting a new number. `README.md` itself held at **37
throughout**, which is how the refactor is known not to have disturbed what was already audited.

**Three defects found while building it:**

* **The derivation audited a file that does not ship.** `ROOT.glob("*.md")` picked up an
  untracked draft at the repository root, absent from the sdist — so the surface would have
  audited a page no reader receives, and adopted any stray `.md` left there. (Naming that draft
  here is what `test_the_internal_drafts_are_not_packaged_and_not_linked` refused, correctly: a
  shipped document must not cite a file the reader does not have, and this entry tried to.) It asks `git ls-files` now and falls back
  to the glob only where there is no `.git`: an unpacked sdist, whose tree contains nothing but
  shipped files, so each method is right exactly where the other is unavailable.
* **A shadowed variable gave the tool a confident wrong exit code.** `rows` was reused inside the
  historical-printing loop, so the exit check filtered **strings** by `r[1]` — the second
  *character* of a line, not a tuple field. No error: it reported *"2 bound claim(s) no longer
  hold"* while every binding held, and the 2 was the size of the last category printed. Found only
  by asking **which two**; the filter now unpacks, so a shape change cannot be silent again.
* **`ordinal` missed `## Step N`.** Its pattern needs a digit immediately after the hashes, so
  `GETTING-STARTED.md`'s eight step headings and its back-references read as measurements — 21 of
  its numbers, now 9. Widened narrowly (`\bstep \d+\b`), so *"Steps are capped at 1 000 per run"*
  and *"32 of 55 steps covered"* are untouched.

`CHANGELOG.md` and `CODE_OF_CONDUCT.md` are excluded **with their reasons** — a log of the past
whose figures are historical by construction and whose correction notes quote superseded ones on
purpose, and adopted text that is not this project's claims. Those exclusions are in the detection
digest, because excusing a document lowers the count exactly as loosening a pattern does. The
derived document list deliberately is **not**: a new page should move the POPULATION and say so,
not make the gate refuse to compare.


### Added — three guards from an audit pass whose findings were swept for other instances

A second audit pass, run under a new standing rule: **every finding is restated as a shape, swept
for its other instances with a denominator, turned into a guard over the derived population, and
written into the specification.** The sweeps and their results:

| finding's shape | swept over | result |
|---|---|---|
| a regex branch incapable of matching anything | every branch of 3 registries, 3 958 non-fenced lines | **0 further** — 4 capable-but-unexercised, now declared |
| prose naming something that must resolve | 30 `test_` citations across 32 documents | **0 missing** — and nothing held it |
| a decision record that stopped describing the build | 21 records | all have a status; **2 of 21 declare what they govern** |
| an escape sequence Python warns about and lint does not | every `.py` in the tree | **1** — introduced minutes earlier |

**`unexercised_branches()`** — a branch of any `_KINDS` pattern that matches nothing must be
declared in `_FIRES_NOWHERE_TODAY` with its reason. An *incapable* branch fires nowhere by
construction, so this is red on arrival: it is the preventative half of the `exit-code` finding,
where ``\b`[012]` `` could never have matched and nothing noticed.

**Cited test names** join `ci.py <step>` and `tools/<script>.py` in
`test_every_command_the_documentation_tells_you_to_run_actually_EXISTS` — the same shape, so the
same guard, now counting three primitives separately. A citation is resolved as a prefix too,
because a long name wraps across a line in prose.

**`test_every_decision_record_declares_a_status_this_project_recognises`** — the floor under
ADR rot, which this project has already suffered: ADR-0017's own status line records that it read
*"proposed — a feature that is not built"* **through the release that shipped it**, and that the
guard which should have caught it *"had nothing to check"*. Format-agnostic because the corpus
states its status three different ways, and a sweep written for one of them reported thirteen
records as statusless — twice, in two different wrong ways.

### Changed — `W` joins the lint selection, measured first

`ruff check` passed on a file Python itself warned about at import — `SyntaxWarning: invalid escape
sequence` — because `W605` was never selected. **A warning nobody reads is a check nobody has.**
Enabling the whole `W` family flagged exactly **one** line in the tree, so it cost nothing.

### Filed, not fixed — 19 of 21 decision records do not declare what they govern

Only `0001` and `0002` carry an `Applies to:` field naming the files they decide about, and for
those two every target resolves. Without the field there is nothing to resolve, so no guard can ask
whether an `accepted` record still describes the build. Writing the other nineteen is a judgement
per record rather than a sweep, which is why it is recorded here rather than done in this commit.


### Added — every accepted decision record declares what it GOVERNS, and the targets resolve

**This project has shipped a record that stopped being true.** ADR-0017's own status line says it
read *"proposed — a feature that is not built"* **through the release that shipped it**, and that
the guard which should have caught it *"had nothing to check"* because no module named the ADR.
Status alone is a floor. What makes the question answerable is a record declaring **what it
governs** — then every target can be resolved, which the guard rules call the strongest check a
decision record allows.

**Fifteen `Applies to:` fields written**, 2 → 17 of 21. A judgement per record, not a derivation:
each was based on the modules whose **own docstrings name that ADR**, so the document's claim
matches the code's claim rather than being invented beside it. Where a title named a mechanism the
docstrings did not — `0004`'s `Run.input` after the pin is rendered, `0008`'s audit hook in
`watch.py` — the decision text was read and the target verified.

**The four that declare nothing are exactly the four `proposed` records**, and the status is what
licenses the exemption: a specification for a feature that is not built governs nothing, and a
field naming files that do not exist yet would be dangling by construction. The exemption is read
from the document, not from a list in the test — so promoting a record to `accepted` without
declaring its targets fails, demonstrated.

**THE PROPERTY THAT CANNOT BE FAKED is the two-way agreement**: a module's top docstring naming
`ADR-NNNN` is the code's claim about which decision it implements, the record's field is the
document's, and **both sides are derived**, so neither can be satisfied by editing the other. It
holds today with **0 gaps** across every module that names an ADR.

Red four ways, each with the mutation proved applied first: the field removed from an accepted
record; a target named that was never written (*"governs `runprov/rerun.py`, which does not
exist"*); a module naming an ADR the record does not list (*"runprov/export.py names ADR-0009,
which does not list it"*); and a `proposed` record promoted to `accepted` without declaring
anything.

Read **format-agnostically**, which is a finding rather than laziness: the corpus writes these
fields three ways — a `- **bullet**`, a `**bold:** line`, and inline after a `·` — and a line-start
anchor missed the two bullet records five separate times while this was being written.


### Changed — every decision record now has ONE header shape, and a guard keeps it

Three shapes had grown up side by side, each new record copying whichever neighbour was open: a
`- **bullet**` list, a `**bold:**` line, and everything packed inline after a `·`. **The cost was
not aesthetic.** A line-start anchor missed two of them **five separate times** while guards were
being written for this corpus, every failure in the direction of a false verdict — thirteen records
read as having no status at all, twice, for two different reasons.

Canonical: `- **Field:** value`, one field per line. Chosen because a wrapped value is then an
unambiguous list continuation, and a new field can be added without touching the others. Twenty
records rewritten; the fields in use are `Status` (21), `Applies to` (17), `Date` (15), `Ledger`
(13), `Decided by` (6) and `Raised by` (2) — the last promoted from a trailing *"Decided by the
author, not the applier"* annotation that the inline shape had no room for.

**Nothing was discarded, and the converter refused rather than guessed:** it aborts if a record's
status cannot be parsed, if any field value fails to survive the rewrite, or if a single byte of
the body after the header block changes.

### Fixed — a field had been inserted INTO the middle of a wrapped status sentence

ADR-0018's status spans two lines, and the `Applies to:` field added in the previous commit went
between them. The record read *"… **not yet released** (`[Unreleased]`). Depends on"*, then the
target list, then *"ADR-0017 for its machine-readable form…"*. **Both tolerant guards were
satisfied** — they found a status and a target set, because they were written to read either field
anywhere on any line, which they had to be while three shapes existed.

Found by reading the normaliser's output instead of its exit code.

**THE GUARD:** `test_every_decision_record_uses_the_one_header_shape` — every metadata line must be
a canonical bullet, no field may appear outside the list, and **no bare line may follow a bullet
without a blank line or an indent**, because that is a value that has wrapped out of the list and
whatever reads the field above it will read half a sentence.

**That third assertion was missing from the first version of this guard while its docstring claimed
it.** Three of four mutants went red — the inline shape, the bold shape — and the one rebuilding
the exact ADR-0018 arrangement **passed**. The orphan rule exists because the demonstration was
run, not because the design was reviewed.


### Added — `CONTRIBUTING.md` states how this project knows things, and names what enforces each rule

The five product principles were already written down. The **verification** rules were not: they
lived in docstrings, in an audit ledger outside this repository, and in habit. Now they are stated
— *delete the list where the subject is enumerable; a floor says how much was read while an
exhaustiveness assertion says the subject was accounted for; stop stating a number, derive it or
state the property; a docstring is not a contract until something checks it; a demonstration is the
specification; classify by return code; a guard that is uninformed looks exactly like one that is
satisfied; an instruction that does not run is worse than none; a warning nobody reads is a check
nobody has; the subject is what ships, not what is on disk* — **each naming the guard that enforces
it, because a rule with nothing behind it is a hope.**

A closing section lists the rules with **nothing behind them yet**, so the gap is visible rather
than implied. And the section adds no unbound claims of its own: the `pytest` exit codes it quotes
are marked up as the literals they are, which the `code-literal` kind already covers.

### Changed — the claim residue, decomposed [RULE −7, WORK −1, and 22 explained]

| | before | after |
|---|---|---|
| nobody has examined | 85 | **55** |
| examined, permanently unverifiable | 46 | **68** |
| **residue** | 131 | **123** |

**`WHY.md` is now at zero unexamined.** Its argument is a comparison against the system this
package replaced and against other tools, so its figures are evidence about *them*: nineteen
entries name the predecessor's call sites and transformation log, another institution's artifact
corpus, two competing tools' dependency counts and released versions, and this machine's parse
times — including one the document already labels *"the same file, smaller, on a different
machine"*.

**RULE (−7).** Two kinds were narrower than their own stated reasons. `version` says *a version of
this or another tool* but required a tool NAME adjacent, so this package's own release series —
*"until 0.1.0 nothing said so"*, *"added after 0.6.0"* — read as measurements; `0.N.0` is the whole
release history and matches no measurement in any audited document. And `ordinal` gained
`property N` beside `step N`, the same positional shape.

**WORK (−1).** `WHY.md` says *"the quickstart uses two of the 18 exported names"* and adds that a
test asserts the set against `runprov.__all__` — while the **count** beside it was bound by
nothing. A claim stated once and relied on in two places is two unguarded claims.

### Fixed — a guard that could be turned red by ordinary prose

`test_every_statement_of_the_repair_script_count_agrees` holds every statement of the
predecessor's repair-script count to one value — a fact this repository cites as its reason to
exist and cannot verify, so it is at least not allowed to contradict itself. It captured **any**
word before the phrase, so a sentence reading *"and the repair scripts written for it"* registered
`the` as a second value and turned the guard red over nothing.

**A pattern that matches legitimate content is a check that cannot pass, and that is worse than one
that cannot fail: it teaches its audience to ignore it.** The subject is a count, so only a count
is a statement of it now. The three values this guard exists for — `eleven`, `nine`, `eight` — are
all inside the bound set. Demonstrated: prose using the phrase passes, and a genuine `eight`
against `nine` still fails naming both.

### Fixed — two defects in the guards that hold the registry, both found by using them

**The idle-entry check quantified over the wrong thing.** Its claim is *an entry must be explaining
something*; it asserted *every line an entry matches must be otherwise unaccounted*. Different
sentences. Widening a pattern to cover both documents made it also match a table row that `example`
already owns — redundant there, not idle anywhere, and `example` wins on precedence so no credit is
taken. It now quantifies per entry, which is what the claim says. Write the claim in one sentence
and the quantification in one sentence, and check they are the same sentence.

**And the dead-entry check used a different unit from the thing it checks.** It searched whole
documents while `historical_lines` matches line by line, so an anchored pattern — `^| **…` for a
table row — could never match there and would be reported dead for ever while working perfectly
where it is applied. No entry is anchored today, which is the only reason it had not fired; the
inconsistency was the defect. Both checks are now demonstrated separately: one entry matching
nothing anywhere, one matching only a line something else owns.

**And three existing entries were widened rather than duplicated**, because the same claim appears
in two documents in different words — *"both report 80 artifacts CHANGED"* and *"both reported
**80**"*. One reason now covers every copy, which is the rule this repository applies to lists
applied to its own registry.


## [0.7.0] — 2026-10-01

### Added — `runprov report --format json`, and `report` gained a structure to serialise

ADR-0017, the first row of T-33. `report` was the only one of the seven answering commands
with nothing to serialise: `Page` was `lines: list[str]` and a status, so its facts became
prose inside the builder. It is now a builder returning a `Report` and a renderer turning that
into the page, with the payload and the page both derived from it — one builder, two
renderings, which is the whole point: this project has shipped two renderings of one answer
disagreeing twice in one audit, once as a cause the text asserted and the JSON did not carry,
once as two findings the text dropped while the JSON reported them.

The payload carries what the page could not check, not only what it found: `bytes_differ`,
`observation.unregistered_watch_truncated`, the full `unregistered_reads` list, and
`limits.run_not_found`. A null is *looked and found none* and an absent key is *this did not
look* — with no run record there is no method, input or observation section on the page, and
none in the payload. Fields keep the record's own names (`started_utc`, not the page's
`started` label), and the `?` a reader sees for a fact the record does not carry is supplied by
the renderer rather than stored, so a consumer can never mistake an absence for a script named
`?`. The exit code is unchanged by the format.

Measured: the text is byte-identical over 26 fixtures covering every branch of the page, with
one asserted exception — a record carrying an explicit JSON `null` for a scalar field printed
the word `None` and now prints `?`. A test walks the payload's own leaves and asserts each one
moves the page when it changes, so a field can no longer reach one rendering and not the other.

### Added — `runprov diff --format json`, the option ADR-0014 specified and never got

ADR-0017, the second row of T-33. ADR-0014's own sketch promised `[--format text|json]` for this
command; neither that nor `--only` was built, and a reviewer later found the `DIMENSIONS`
constant sitting in `diff.py` with no reader — and **wrong**, because `status` had been added to
the comparison and never added to it.

`compare()` already returned the whole answer, so this row is a wrapper rather than the refactor
`report` needed: `Comparison(a, b, dimensions)` adds the four facts the table's header states, in
the record's own names, and the exit code is now read off it instead of folded beside the
renderer. `DIMENSIONS` holds the reading order, which it had only claimed to; a dimension it does
not name raises rather than being silently dropped.

The payload carries what the comparison could not support, not only what moved: `blocked` is why
a dimension cannot support the word *unchanged*, `examined` is the scope it was looked at over,
and `verdict` and `settled` are on every dimension. **A payload with only `differences` would
hand a consumer an empty list for a dimension that could not be compared at all**, which reads as
*nothing changed* — the defect ADR-0014 exists to prevent, delivered to the readers least able to
notice it. Nothing in this payload is ever absent: unlike `report`, `diff` answers every dimension
for every pair of records, so `blocked: null` has exactly one meaning. The `?` a reader sees for a
fact the record does not carry is supplied by the renderer, so a consumer cannot mistake it for a
script named `?`. The exit code is unchanged by the format, over a settled comparison, a changed
one and a blocked one.

Measured: the table is byte-identical across the refactor over 20 record pairs covering every
branch of the renderer, 520 of 521 lines, with one asserted exception — a record carrying an
explicit JSON `null` for `script`, `run_id` or `started_utc` printed the word `None` in the header
and now prints `?`. A guard walks the structure's own leaves in both directions and asserts each
one moves the table when it changes; the one place a rendering says less than the structure holds
is `examined` on a row that does not claim `unchanged`, and that asymmetry is asserted as a set
rather than left to be found.

**Sixteen mutations derived from this row's production diff, one per hunk, and one survived.**
M04 swapped `record.get("started_utc")` for `record.get("finished_utc")` in `_side` and the whole
suite stayed green. It is not an equivalent mutant: the mutated header prints
`A  s.py  r1  2026-01-01T23:59:59Z` where the true one prints `00:00:00Z`, and the payload emits
that finish time **under the key `started_utc`**. It survived because **not one `diff` fixture in
the suite carried `finished_utc`** — the mutated read returned `None` for every record the tests
build, so the header printed `?` either way, and the only assertion on `Side` was the all-`None`
case where the two keys cannot differ by construction. Against a record this package actually
writes — `report`, `show` and `export` all read `finished_utc` — every dimension would compare
correctly, every verdict would be right, and the line above them would be false. **That is the
defect class Audit H exists to catch, and no assertion about a verdict can see it.** Closed by a
test that fixes the fixture shape as much as the read: a record carrying both stamps, different,
with the start reaching the header and the payload and the finish reaching neither.

### Added — `runprov impact --format json`, and a blind spot of zero says so

ADR-0017, the third row of T-33. R-12 already named this command's builder, and it was accurate:
`Chain(digest, seeds, steps, unregistered, runs_examined, watch_drops)` with
`Step(depth, address, script, outputs)` was there to be serialised, so this row is a wrapper
rather than the refactor `report` needed. `payload()` derives from `Chain._asdict()`, so a field
added to the structure reaches it without anyone remembering; what wants guarding is somebody
reinstating a hand-written list.

**One defect found while scoping it, and it was already shipped.** The truncation predicate was
written twice — `not chain.steps and chain.seeds` in `render` to choose the sentence, and
`chain.seeds and not chain.steps` in `__main__` to choose the exit code: the same question, the
operands reversed, in two files. A-09 and C-07 were that one defect found twice and fixed twice
where each was found, which is how the second copy came to exist. They agreed, nothing held them
together, and this row's payload would have been the third. It is now `Chain.truncated`, derived
once and read by all three.

**The page and the payload differ in four places, every one an abbreviation in the safe
direction** — the machine reader is told more than the person, never less. `seeds` reaches the
page as a count, because a person rebuilding needs how many runs read the bytes and a consumer
needs which ones. `steps[].address` is on no page in any state, because depth and script are what
a person rebuilds by while the address is what `runprov show` takes. `runs_examined` is quoted
only inside a blind-spot sentence, so with both counters zero the scope leaves with the lines that
cited it, while the payload keeps it — nothing missed over nothing examined is not a clean bill.
And the page prints `digest[:16]`. **Naming those four as a set is what makes a fifth fail a test
instead of reaching a consumer.**

Measured: 15 mutations derived from this row's production diff, one per hunk, with the no-op
control surviving. The derived guard was controlled in both directions — dropping `watch_drops`
from the payload fails the payload-completeness half naming `watch_drops`, and dropping `depth`
from the page's step line fails the page-completeness half naming `depth`. Exit codes are
identical across formats over all three states, not only the one that answers.

**The digest asymmetry needed its own test, and that is the finding worth recording.** The guard
marks a field as stated when some change to it moves the page, and every substitute the
perturbation draws differs from the first character — so `digest` was reported as stated,
correctly, while 48 of its 64 characters reach no page at all. **A perturbation that changes the
front of a string cannot detect a rendering that shows only the front.** That is the scope pattern
one level in: not the guard's logic, but the range its substitutions cover, failing to reach what
it reports on.

### Changed — ADR-0017 states what silence means for a path that is not there

The open question Audit J closed with, ruled by Taylor on 2026-10-01 against the measurement
rather than a reading of the rule. R-15 says silence on stdout means the invocation was wrong,
and could not settle one case on its own: a command told to read a path that does not exist —
has it answered, or was it mis-invoked?

Measured across every command that takes a path, the package was doing three things, and **two
were already ruled**:

| the absent path is | behaviour | commands | ruled by |
|---|---|---|---|
| the **history** | answer | all nine that read one | R-15 / I-21, 2026-09-29 |
| the **single subject** (`nargs=1` or `?`) | silence | `report`, `impact`, `check`, `export` | the `silent_by_design` bucket |
| a member of a **list** (`nargs="*"`) | answer, naming the absent | `verify` | J-24, 2026-10-01 |

**Only `check` versus `verify` was open** — both are *the tree I was told to scan is not there*,
and they behaved oppositely. The ruling is the arity, not taste: `verify <paths>` takes a list,
so `verify good.tsv typo.tsv` is partly answerable and J-24 requires a gate to see the absent
member; a command that must answer in the mixed case cannot sensibly fall silent when the list
happens to hold one absent path. `check <root>` takes one root and has no mixed case — with
nothing to walk it never started, which is the distinction the README already drew for it:
*"how a consumer tells a sweep that could not conclude from a command that could not start."*

**The cost is stated rather than hidden: a consumer must know a command's arity to predict
whether stdout will parse.** That was weighed against changing released output — giving `check` a
payload, or reversing J-24 — and an arity is at least discoverable from `--help` and stable,
where the alternatives move behaviour somebody may already depend on.

Nothing in the package changed. What changed is that the rule is written down and checked: a
test declares each command's path subject (a judgement), reads its arity from the parser (a
fact), and asserts the behaviour the two predict — so a command whose `nargs` changes is held to
the other clause of the rule on the day it changes. It also asserts the half that is not about
stdout at all: **every one of these names the path on one channel or the other.** Silence is a
signal to a consumer and never a reason to tell the person nothing, which is I-16's row.

Two of the five controls measured nothing on their first run and were rewritten. One mutated an
exit-code branch to try to silence `verify`, but `_verify` writes its payload at the top of the
function, unconditionally — so that clause is structural for `verify` and no branch change can
break it. The other hardcoded today's arities in place of reading the parser, which is a no-op;
changing the parser's `nargs` is what proves the expectation follows it.

### Fixed — one name meant two things across the commands, and now a check says so

Audit J, J-36 — the cross-command guard the audit closed by naming as the next thing to write.
Nine of its thirty-five rows were one command's vocabulary drifting from its sibling's, and
every one was fixed per command. This is the check that notices the class.

**It found five collisions on its first run, four with incompatible types** — a consumer
deserialising generically breaks on each:

| key | commands | types |
|---|---|---|
| `matched` | `log` / `show <target>` | **bool** vs **int** |
| `artifacts` | `impact` / `verify` | int vs list |
| `ok` | `check` / `verify` | bool vs int |
| `runs` | `lineage` / `show <target>` | int vs list |
| `unreadable` | six commands / `chain` | int vs list |

**`matched` was the one defect and it is gone.** It was the only collision *invented by both
payload builders* rather than owned by a structure, so R-9 bound neither side: `log`'s tri-state
*did a named target hit anything* is `matched_any`, and `show`'s count is `matching` — `log`'s
own word for the same number. Both were unreleased.

The other four are **declared, with reasons, and not defects.** R-12 makes each payload its
command's own structure and R-9 forbids renaming a field on the way out, so where two structures
legitimately own the same word the collision is a consequence of two rules this project chose:
`impact.Chain.artifacts` and `check.Report.ok` are `@property`, `lineage`'s `runs` is one of the
join's own counters, and `chain` *names* the unreadable lines because it walks them while every
other command can only count them. What the guard refuses is an **undeclared** one — a new field
quietly making a third meaning for a name a consumer has already learned.

It also carries the checkable half of the scope vocabulary, which is J-12 and J-14 as an
invariant rather than two fixes: **`shown` and `matching` are one pair.** A payload that reports
a window must report what it narrowed from, so a third command growing `--limit` is held to it on
the day it does.

Stated limits: two fields with the same type and different meanings pass — type disagreement is
the mechanically checkable half, and the table carries the other half as prose.

One line was deleted from the guard because a control refuted the comment beside it. The comment
called `isinstance(value, bool)` *"the single most consequential line"*, reasoning that `bool` is
a subclass of `int`; true of `isinstance`, irrelevant here, because `type(True).__name__` is
already `"bool"`. Removing it failed nothing. The judgement that *is* load-bearing — a `null` is
an answer and not a type — now has the control.

### Fixed — `runprov resources --margin` is accepted and ignored in silence no longer

Audit J, J-16. `--margin` scales a REQUEST for a scheduler. `--format slurm` and `--format k8s`
apply it and print the multiplier on the line it was applied to; `tsv`, `json` and the default
page report the MEASUREMENT, and passing it there changed nothing and said nothing — output
byte-identical with and without the flag. **The row named two formats; the default text view
ignores it too, which makes three.**

The treatment is the one `verify` gives `--log`: accepted for uniformity and *said* to be
ignored, naming the two formats where it does apply. `log --unreadable` is refused instead, and
the difference is whether an honest "ignored" semantics exists — here it does, because the margin
applies to a request and these formats are not one.

`--margin` now defaults to `None`, which is the mechanism rather than a detail: with
`default=1.5` there is no way to tell *not asked* from *asked for 1.5*, so the note would have to
print on every `--format json` invocation or on none of them. `_log_selectors` states the same
rule for `log`'s flags — a default is a value, and absence is what says nobody asked. The
multiplier applied when nobody asks is still 1.5, asserted.

### Fixed — `verify`'s in-process dicts are guarded against carrying a published schema

Audit J, J-28, and the reviewer's own measurement is the finding: they added `"schema": SCHEMA`
inside `verify()` and **the mutation survived the full suite at rc 0**, with the published payload
byte-identical — `payload` spreads the report after its own `schema` key, so the duplicate
collapses onto the same value. Sound reasoning, defended by nothing.

**And the reasoning as written was wrong twice, which this row found while building the guard.**
The docstring said putting `schema` in the return value "would have handed it to every caller
that never emits JSON, including `report`, which reads this result". Measured: `verify()` has
exactly **one** caller, `__main__._verify`, and that caller is the JSON emitter — so the stated
harm had no instance. And `report` does not read that result at all; it reads `verify_artifact`,
whose dict is `artifact`, `inputs`, `status`.

The property is right and now names its real subject: the cross-command consumer is
`verify_artifact`'s dict, which `report` folds into an answer versioned `runprov.report.v1`, so a
`runprov.verify.v1` key inside would claim a shape `report` does not promise. Both dicts are
guarded, and the harm is asserted at the consumer — `runprov.verify.v1` appears nowhere in
`report`'s answer.

### Fixed — ADR-0017's R-15 and R-16 now state `export`'s exclusion

Audit J, J-26. R-3's table excludes `export` with a reason — *"two standard vocabularies
already, and this would be a third"* — and R-15 and R-16, written later, did not mention it,
though R-15's scope reads *whenever THIS PACKAGE answers*. Read literally that required a
`runprov.export.v1` object on the stdout of the one command whose purpose is to speak RO-Crate
and PROV: a scope gap rather than a violation, and the kind that is resolved by whoever reads it
next rather than by the rule.

The exclusion is stated in all three places now, and the test side needed no change — which is
the point. `_cli_json_commands()` reads the parsers, so `export` is absent by construction rather
than by anyone remembering. A ratchet asserts that, and it is not a tautology: it fails the day
`export` is given a `json` format, which is exactly when the exclusion has to be re-read. The
reason the ADR gives is checked too, against `EXPORT_FORMATS` itself.

### Fixed — `runprov log --limit N` reported "nothing failed" over a history with a failure

Audit J, J-14. `failed` sat beside `total` and was counted inside `emit`, which runs once per
record that survives `--limit`. Over four runs whose oldest failed:

    $ runprov log --limit 2
    # 2 of 4 run(s) from runs.jsonl          <- no FAILED clause at all
    payload: shown 2, total 4, failed 0

A truncation answered *nothing failed* about a history with a failure in it — and because the
clause is conditional, the reader was not even shown a zero to doubt.

**`total` is not the right denominator either, and that is why `matching` exists.** `total` is
the history's size, and it has to be: it is the only thing separating *your selector matched
nothing* from *the history is empty*, which `_log_answer`'s own docstring argues for. Scoping
`failed` to it would report another script's failure to someone who asked about this one —
measured, `log --script other` over a history whose `build` failed would say `1 FAILED`.

So `failed` is scoped to the SELECTION: past the selectors, before the limit. Nothing in the
payload stated that number, so a consumer could not tell what `failed` was out of; `matching`
states it, and the page names it in the FAILED clause — `1 FAILED of 3 matching` — only when it
differs from `shown`, so an ordinary page prints the clause it has printed since 0.6.0.

This is the gap J-12 closed in `show` an hour earlier with `matched` beside `shown`: the same
command family, the same flag, three scopes and two names. `log` now states all three — `total`
for the history, `matching` for the selection, `shown` for the window.

### Fixed — `runprov show <target> --limit N` reported the narrowed count as the whole answer

Audit J, J-12. `payload_runs` set `matched` to `len(views)` — the list **after** `--limit`
truncated it — and nothing named the truncation: no `limit`, no `shown`, no `selectors`. `log`'s
sibling payload, built the same week behind the same flag, gets this right with `shown` +
`total` + `selectors.limit`.

**The text was wrong too, which the row did not claim.** Measured against the v0.6.0 tag itself,
five runs of one script:

    $ runprov show build --limit 2
    # 2 run(s) matching 'build'

A person reads that as a script that ran twice. So this is a false statement about somebody's
project in **released** output, and the tag is the oracle for it rather than the suite. The page
now says `# 2 of 5 run(s) matching 'build'` when the two differ, and prints the 0.6.0 sentence
byte for byte when they do not.

**The count had to come out of `select`, because `--limit` destroys it:** each bucket is a
`deque(maxlen=limit)`, so a run that matched and fell off the front is gone before the caller
sees the list. It travels in an out-counter — this module's own idiom, the way
`_counted(path, bad)` accumulates — and deliberately **not** as a named-tuple return:
`len(select(...))` appears in five existing assertions and a two-field tuple has `len() == 2`, so
the assertion expecting two matches would have gone on passing for an entirely different reason.
A silent false pass is worse than a break.

The counter is **per bucket**, not a sum over the four. The resolution is an `elif` chain, so a
target that is both a script name on one run and a `run_id` on another fills two buckets while
only the higher-priority one is the answer; summing would report both.

**And the guard that should have caught this did not read the wrapper.** `show`'s R-2 guard
perturbs the view of one run and reads `render_run`, so every field of `payload_runs` outside
`runs[]` was unguarded and `matched` could carry the wrong number with the whole suite green.
`log`'s guard covers its wrapper. One command was fixed and its sibling left, because the fix was
written per command rather than per class — which is the asymmetry this audit keeps finding. The
wrapper's fields are now asserted as a set, so a new one refuses until someone classifies it.

### Fixed — `runprov log` could not tell an empty history from one holding only a start

Audit J, J-13. `_log_answer`'s docstring argues for `shown` beside `total` because *"an empty
`records` list means one thing after a selector that matched nothing and another over a history
with nothing in it"*. There is a third state, and it was the one the payload could not express.
Over a history holding one start line and no record, against an **empty** history:

    total 0, shown 0, failed 0, unreadable 0, records [], matched null, cannot_check null

Equal in every content field — only `path` differed, and `path` echoes the argument. So *nothing
has ever run here* and *a run began and never came back* were one answer. `show` tells the same
two files apart, so this was a per-command gap rather than a missing capability.

The payload carries `unfinished` now, and the stderr tally names it too — conditionally, beside
the existing `FAILED` and `unreadable line(s) skipped` clauses, so a history with nothing
unfinished prints exactly the line it always has.

**It is paired, not counted, and that is the substance of the fix.** Every run leaves a start
line **and** a record — measured: two completed runs give a four-line history — so a raw count
of start lines is the number of runs that *began*, and over a healthy three-run project it would
have read `3`. The counter retires a start when its `run_uid`'s record goes past. That costs
almost nothing in the one reader whose design forbids materialising, because a run's start and
its record are appended adjacently: the pending set holds one uid at a time in the ordinary case,
and only grows for runs that are genuinely unfinished. It holds uids, never records.

**A count and not a list**, deliberately. `show`'s `in_flight` carries each run with its liveness
because it reads the `.incomplete` markers as well; `log` reads the history and nothing else, so
what it can honestly report is how many runs have no ending **on record** — permanent,
append-only evidence that says nothing about whether a process is still alive. Naming it
`in_flight` would have promised the half it cannot see.

### Fixed — `runprov resources --format json` said "nothing was unavailable" where nothing was asked

Audit J, J-11. `payload`'s own docstring states the rule: *"`null` against a figure here means
nothing measured it"*. Every field obeyed it except `unavailable`, which was `[]` — so it was
the one field needing a special case in a consumer, and the one whose value was a true statement
about a **different** state: a run that *was* measured and had nothing unavailable.

**The row's premise was wrong and is recorded as wrong.** It said the no-measurement payload was
*"byte-identical to a cluster run where every mechanism answered"*. Built and measured, those two
differ in **twelve** fields — every figure, `script`, `run_id`, `mean_cores`, `source` and
`cannot_check`. The defect was never a collision between two payloads; it was one field inside
one payload disagreeing with the rule the other eleven follow.

**The row's second half is refuted.** It said `source: null` duplicates what `Measurement`'s
closed vocabulary already spells `"none"`. They are two facts: `"none"` is a run that *was*
measured and whose mechanisms all declined — `wall_seconds` present, `cannot_check` null — and
`null` is a run nothing measured at all. Both states are built and asserted, so the refutation
rests on a measurement rather than on a reading.

One existing assertion moved with it, and the line above it was already the argument: it pinned
`unavailable == []` directly beneath *"every figure null, so nothing here can be read as a
measurement of zero"* — the same exemption the payload made, repeated in the test that should
have caught it.

### Changed — `runprov verify` names a path that is not there, and no longer passes over it

Audit J, J-24. **The exit code moves, 0 to 2, and that is the point of the entry.** `verify`
takes any number of paths, and with one good path beside a mistyped one it reported `1 OK` and
exited **0**, naming the missing file on neither channel:

    $ runprov verify out.tsv typo.tsv --root .
    # 1 pinned artifact(s) of 1 file(s) under .: 1 OK, 0 STALE, 0 GONE, 0 UNVERIFIABLE
    OK           out.tsv  ['r']
    rc=0

The README endorses `verify results/` as a CI step, so a pipeline that silently stopped
producing an artifact passed its own gate. `collect` dropped the path with a bare `continue` —
absent from the file list, from every count, and from both channels — against its own
docstring: *"Asking about one by name is an answerable question and it gets answered."*

A-17 is the same defect one category over, for a directory that could not be listed, and its
comment is the description: *"A pinned artifact inside it simply did not exist as far as the
report was concerned, and the run exited 0."*

It now exits 2 and says which paths it could not examine, in `paths_absent` and on the page,
with its own headline — *NOT CHECKED*, because *NOTHING CHECKED* would overstate it when an
artifact was verified. **A finding still outranks it:** `STALE`, `GONE` or `ALTERED` keeps exit
1, since something checked and wrong is a stronger statement than something not looked at.

The filed row was the narrower half — that a mistyped path and an empty directory produced
**byte-identical output on both channels**. They no longer do, and route 1's own sentence is
asserted rather than assumed, because the first version of this fix deleted that clause while
reordering the verdict and an empty directory fell through to route 2's sentence instead. A
direct measurement of the four states caught that; the suite did not.

`collect` returns a `Collected` named tuple now. Five tests broke on the old 4-tuple's arity
and none on the meaning of the change, which is what positional unpacking costs a call site
that does not care; the next category added costs nothing.

A dangling symlink named on the command line is one of these, deliberately and in one category:
the link is there and the artifact is not, the repair is the same either way, and a broken link
the walk merely came across is still not something the caller asked about.

**Two statements of the exit-1 family were wrong and are corrected.** README's `report`
paragraph still said *"1 when one is `STALE` or `GONE`"* — the fourth copy of that list, missed
yesterday because J-19's guard was scoped by hand to the exit-code table's row alone, inside the
fix for a defect caused by a hand-written scope. The guard now reads both statements, located
by what they claim rather than by position.

### Changed — `runprov report` exits 2 for `NO PIN` and `UNVERIFIABLE`, matching `verify`

**A behaviour change on a documented path, and deliberately so** — Audit I, I-10, decided by
Taylor. `report` folded five verdicts into two codes (`0 if result.ok else 1`), so `NO PIN` and
`UNVERIFIABLE` came back as **1** — *checked and wrong* — while `verify` reported **2** for the
same artifact in the same second. Measured, back to back on one file: `verify nopin.tsv` exited 2
with *"NOTHING CHECKED … this is 'we could not look', not 'nothing is wrong'"*, and
`report nopin.tsv` exited 1.

ADR-0007 was written to refuse exactly this: *"Collapsing them turns 'your provenance is not
running at all' into 'your results are stale', and sends somebody to re-run a pipeline over a
problem that re-running cannot touch."* `check` was brought into line in A-08 — "three outcomes,
three codes" — and this command was missed, **though its own docstring already promised 2 for an
absent artifact**. So the third code was already this command's contract, applied to one state out
of the three that deserve it.

**What moves:** `NO PIN` and `UNVERIFIABLE`, from 1 to 2. `OK` stays 0 and `STALE`/`GONE` stay 1.
A gate written `runprov report x || abort` is unaffected — both codes are non-zero. A gate written
`if rc == 1` will stop treating *could not check* as *checked and wrong*, which is the correction.

**Derived, not enumerated.** The mapping reads `verify.OK` and `verify.FAILING` — the package's own
name for *checked and wrong* — so a verdict that is neither falls to 2. A sixth verdict added to
`verify` therefore defaults to the safe answer rather than being folded silently into "wrong", and
the test asserts the same expression rather than a second copy of the list.

Measured over all four verdicts an artifact can have, `report` and `verify` now return the same
code for the same file: OK 0/0, STALE 1/1, UNVERIFIABLE 2/2, NO PIN 2/2.

### Changed — `report` exits 1 for an `ALTERED` artifact, matching `verify`

Audit J, J-19. Measured across every state `verify` has a word for, before the fix:

| state | `report` | `verify` |
|---|---|---|
| `OK` | 0 | 0 |
| `STALE` | 1 | 1 |
| `GONE` | 1 | 1 |
| **`ALTERED`** | **2** | **1** |
| `NO PIN` | 2 | 2 |
| `UNVERIFIABLE` | 2 | 2 |

`report` said **2, could not check** about a file whose body digest had been compared and did
not match — the strongest finding this checker makes, reported as an inability. Two commands
answering about one artifact in the same second with different codes is what ADR-0007 exists to
refuse, and it is J-18's defect in the other direction.

**The cause was one incomplete tuple.** `FAILING = (STALE, GONE)` is the package's own name for
*checked and something IS wrong*, and `report` derives its exit code from it deliberately, so
that a verdict nobody anticipated falls to the safe answer instead of being folded into "wrong".
`ALTERED` is not an unanticipated verdict; it is decided before any input is consulted, and it
was missing. Widening the tuple fixes it in one line and cannot disturb `verify_artifact`, whose
`FAILING` branch reads INPUT statuses — and an input entry carries only `OK`, `STALE`, `GONE` or
`UNVERIFIABLE`, which a test now asserts rather than assumes.

**The same list was written three times and only the copy with no claim to be the contract was
right.** `verify.FAILING` said two states; the README's exit-code table said *"a stale or gone
artifact"*; `_verify`'s own exit-1 branch said `stale or gone or altered`. The README row now
names all three, and a guard reads the branch's condition out of the source and compares it with
the tuple, so the two cannot drift apart again. `ALTERED` had been missed by an enumeration
before: Audit B found it absent from `verify.STATES` after it was added.

**And the test that should have caught it was green, for a reason its own docstring described.**
It claimed to be *"DERIVED FROM `verify`'s OWN VOCABULARY, NOT A HAND-WRITTEN MAP"* — and the
map was derived while the state space was four fixture names in a loop, with no `ALTERED` among
them. A derived expectation over a hand-listed set of states is the scope pattern wearing the
words of its remedy. The state space is now `verify.STATES`, so a seventh verdict fails by name.

### Fixed — `runprov show --format json` said no run was unfinished while its own text named one

Audit J, J-06. Over a history that is not there, with a marker beside it, one invocation
reported two contradictory things in the same second:

    stderr   # 1 run(s) STARTED with no ending recorded:
             #   INTERRUPTED  long-job  2026-10-01T12:14:46Z  pid 2314806
    stdout   "in_flight": []

The branch calls `_report_in_flight` six lines before building the payload, precisely because a
marker beside a missing history is not *nothing recorded* — it is a run that started and never
got to write one, which is the more alarming of the two findings and the reason the scan is
there at all. The scan was then discarded, because `payload_no_history` had `in_flight` wired
to `[]` and no parameter to take it.

`[]` is not a neutral default here. Per the README's rule, `null` is *looked and found none* and
an absent key is *this page did not look*; `[]` is the list-shaped form of the first. This page
had looked and found one. **So the most alarming state the command has was the one its JSON
reported as clean**, while the text — correct since A-15 — said otherwise directly above it.

Both liveness states are covered, not only the alarming one: a marker whose process is still
alive reads RUNNING and one whose process is gone reads INTERRUPTED, and the payload said `[]`
for both. `log` and `lineage` share that lookup and take the scan without using it, because
`in_flight` is the project page's own fact and a join over `run_uid` has no such field in any
state.

### Fixed — one history named two ways read as two destinations

Audit J, J-35, found while reproducing J-06 in the six lines above it. The same branch compared
a marker's recorded history with the path it was asked about **as strings**, so one file
answered differently depending on how it was typed:

    --log /abs/dir/runs.jsonl   "Nothing has been recorded here yet"
    --log runs.jsonl            "A MARKER BESIDE THIS PATH SAYS OTHERWISE: the run that left it
                                 recorded to /abs/dir/runs.jsonl"
    --log ./runs.jsonl          the same, a third spelling of the same file

The last two tell the operator the records went somewhere else, name the path they just passed,
and advise *"If that names a file, pass it to --log"*. The marker always stores an absolute path
and a relative `--log` is the ordinary way to type one, so the misleading answer was the one a
person was most likely to get.

The comparison resolves both sides now, which also makes a symlinked results directory — the
ordinary case on a cluster — read as the one file it is. The message itself is untouched and
asserted intact for the two states it exists for: a run that really did record to a different
file, and one that recorded to a `sink` that is not a path at all. A fix that silenced it would
have been worse than the defect, because for a `sink=` project no other output of this command
reveals where the records went.

### Fixed — `runprov verify --format json` carried the counters and not the conclusion

Audit J, J-18. ADR-0017's R-16 table told a consumer to read *could not check* off a count
relationship — `artifacts_seen > 0` with `artifacts_pinned = 0`. Measured, that is **false in
three of the four states this command exits 2 in**, twice from the other side of the inequality:

| state | `artifacts_seen` | `artifacts_pinned` | R-16 as written |
|---|---|---|---|
| a file carrying no pin | > 0 | 0 | holds |
| an empty directory | 0 | 0 | fails `> 0` |
| a path that is not there | 0 | 0 | fails `> 0` |
| every pin UNVERIFIABLE | > 0 | > 0 | fails both |

A consumer applying it literally read *verify could check* in three states out of four. The ADR
called this entry *"the weakest of the five"*; it was not weak, it was wrong in the majority of
its states, and the fourth route — every pin unreadable — it did not describe at all.

**The true relationship was not something to document instead**, which is why this is a field.
It is two clauses over five counters whose order matters: a report with one STALE artifact has
`ok == 0` as well, so a consumer testing `ok == 0` reports a FINDING as an inability — the
inversion the rule exists to prevent — and the precedence that stops it lived in the CLI's
branch order where nothing published it. `verify.cannot_check()` is now that fold, the payload
carries its result, and both of the command's *NOTHING CHECKED* sentences are printed from it
instead of composed beside it.

Additive: every counter keeps its name, its value and its place, `cannot_check` is appended, and
both pages are byte-identical. Four controls; dropping the exit-1 clause, silencing the second
route, dropping the key and letting the page recompose its sentence are each caught, and two of
them by the derived R-15 and R-16 checks without an edit to those tests.

Two statements about this command were also corrected rather than quietly dropped: the test
suite's copy of R-16 said `verify`'s vocabulary was `verdict: "NO PIN"` — a key its payload has
never had — while the table six hundred lines below carried the count pair.

### Fixed — `runprov chain`'s page and its JSON named different routes to one verdict

Audit J, J-04. The page and the payload agreed on the verdict and disagreed on its reason.
`render` decided its headline from `lines == 0`, then from nothing being chained, then from the
status; the fold behind `status` and `cannot_check` tested the edge statuses and a lost
terminator FIRST. Over a history with nothing chained **and** a damaged line both applied, and
one report was described two ways — the page saying *"2 line(s), none of them chained."* while
`--format json` said *"a line lost its terminator and merged with the next"*. Reachable from a
single truncated byte, and from a torn first line in front of a pre-chain history.

J-01 unified `status` with `cannot_check` and left the renderer as an unreconciled third fold.
The order is now the renderer's — if nothing is chained there are no claims to check, so the
edge statuses are consequences — and the page PRINTS the fold's reason rather than composing
its own copy of the sentence.

Measured: `status` moved in **0 of 18,432** constructed states (every subset of the seven edge
statuses x four line counts x four `chained_from` values x three `merged` x three `unreadable`),
because every route under `BROKEN` returns `CANNOT_CHECK` — so only which reason is named
changed, and `cannot_check` has not been released. The page is byte-identical over all eight
real histories in the test's corpus, including the two that disagreed.

`BROKEN` keeps its precedence, and a `BROKEN` verdict cannot appear under a *CANNOT CHECK*
headline for a reason the table proves rather than the fixture: all 88 of R-25's `BROKEN`
outcomes require a claim, and the first line carrying one sets `chained_from`.

**One reason's wording moved, in the payload only.** `cannot_check` for an absent or empty
history read *"there is no history to read"* and now reads *"no history to read"* — the page's
own wording, taken up by the fold because the page is output 0.6.0 shipped and this field is
not. Single-sourcing means a reword here now rewords the page, so both released sentences are
pinned by a test; before this fix nothing anywhere pinned *"CANNOT CHECK: no history to read."*

### Fixed — `runprov report --log <a path that is not there>` said nothing at all

Audit I, I-16. Measured across the five commands that read a history: `impact`, `diff` and `log`
exit 2 and name the path on stderr, `chain` prints *"CANNOT CHECK: no history to read"* as its
verdict — and `report` said **nothing on either stream**. It printed a page reading *"NOT FOUND in
the run history supplied"*, which a reader takes as *there is no such run* rather than *the file
you named is not there*.

It now says so, naming the path and what it is reporting from instead: the artifact's pin.

**The exit code is deliberately NOT moved, and the sibling comparison that suggests moving it is
unfair.** `impact`, `diff`, `log` and `chain` cannot answer without a history — it is their
subject. `report` can: the pin is self-contained and travels with the file, which is ADR-0007's
second hook and the reason the command works on a copy someone emailed you. `limits.run_not_found`
already carries the absence as a fact, and a test demonstrates R-8's null-versus-absent rule
through exactly this route. Exiting 2 would remove a documented capability to fix a silence.

Whether the code should move as well is a behaviour change on a documented path, and is recorded
as open rather than taken.

### Fixed — `runprov chain` describes a claimless line by who wrote it, not by where it sits

Audit H, H1-1/H1-2/H1-3. R-25's rule 4 decides `UNCHAINED` by POSITION, so every claimless
line at the front of a file was described as predating the chain whatever wrote it. An append
that could not take the file lock writes no claim by design (ADR-0016 R-22), so a project whose
early runs landed on NFS, CIFS or a container without `flock` has such a block written by the
CURRENT release. Measured: one unlocked run then one locked one printed `2 line(s) predate the
chain` over two lines stating `0.6.0`, on an `INTACT`, exit 0 page.

Those lines now get a sentence that says what is true of them — a release that can chain wrote
no claim, which the lock explains and a hand-inserted line would too — and the early return
that says *"written before the chain existed; the next run to append will anchor it"* now fires
only where the whole of its stated precondition holds. It also **stopped discarding
`unreadable` and `merged`**: a destroyed record boundary was reported by `--format json` and
invisible in the text. Verdicts and exit codes are unchanged everywhere, and a genuine
pre-chain history reads exactly as it did.

### Fixed — a break says where to look, and stops naming a cause the file cannot know

Audit H, H1-4. `BROKEN` printed *"LINE N-1 IS WHAT CHANGED"*, in capitals, over a mid-file
**deletion** and over a **reorder** — naming a line that is byte-for-byte what the original
held. Measured on a six-line history: delete line 3 and it accused line 2; swap lines 3 and 4
and it accused lines 2, 3 and 4 in turn. Deletion and reordering are two of the three threats
the feature names, and both take the same path an edit takes, so nothing distinguished them.

The sentence keeps the part a reader acts on — the discrepancy is at the boundary **below** the
named line, not in it — and drops the choice of cause, which an edit, a deletion, a reorder and
an insertion all leave looking identical. Both digests are still printed whole, and an in-place
edit is still named as a possible cause.

### Fixed — the `UNCLAIMED` sentence offers only the causes the record cannot exclude

Audit H, H1-10, against ADR-0016 R-32 as amended. The sentence offered *"a run still in flight
has not written its completion record yet"* unconditionally. Measured on a real 0.6.0 run killed
mid-flight: **it writes a chained start line**, so over a line naming a chain-capable release
that explanation is ruled out by the file's own bytes. The clause is now printed only where the
line names no version and none resolves from its run — G-05's case, which is the one it is true
of. Verdict and exit code unchanged; what changes is a reader no longer chasing something the
record denies.

### Fixed — a coverage gap names the version it was judged by

Audit H, H1-6. The `GAP` sentence resolved the writer's version a second time, from the line's
raw `tool.version` alone, while the judgement had already resolved it from the run (ADR-0016
R-29). A record whose own version field is not a string was judged on `0.5.0` and reported as
*"1 line(s) written by runprov 12345"*, and `Link.wrote` — annotated `str | None`, and published
by `--format json` — held the integer. One expression answers both now.

Also removed, both unreachable and both noted by the same pass: *"a version it does not name"*,
which a `GAP` edge can never print because rule 5 fires only once a version has resolved, and
`Link.detail`'s non-`BROKEN` arm, whose only caller iterates the `BROKEN` edges. `_findings`'s
docstring no longer claims its sentences come out in ADR-0016 R-25's order; they come out
weakest-claim-first, and it now says so.

### Fixed — `show --format json` shipped the page's display values, and said `state` two ways

Audit J, J-07, J-08 and J-09. Three defects in one command's payload, all of them R-8 or R-9.

**Display values had leaked into the payload.** `run_view` held a 12-character `run_uid` where
`log --format json` carries all 32 for the same record; a 16-character digest where the record has
64, **with the key it came from computed and then discarded** — so a consumer could not tell a
`content_sha256` prefix from a `sha256` or `sha256_tree` one, which is the distinction I-27 exists
for; and the strings `"-"` and `"none"` where the record says `null`, both truthy.
`_recorded`'s own docstring records a filed defect caused by comparing against that dash, and the
payload was shipping it to every consumer at once.

The abbreviations now live in the renderers and the view holds facts, which is R-1's shape: one
builder, two renderings, the renderings free to say less. **The staleness comparison is untouched**
— `_recorded_pair` still truncates, because that is what the comparison and the eye both use, and
both of its sides truncate.

**`state` meant one thing in two spellings.** It was `null` on the project page when nobody asked
and the key was ABSENT on a target page, which also had not asked — two readings of R-8 for one
key, ten lines apart in one module, each cited in an assertion. R-8 already assigns *this page did
not look* to an absent key, so the null said nothing new; and `--stale` over a project with no
artifacts yields `{}`, so *asked, and found none* had its own encoding already. `state` is absent
unless asked.

**AND A DRIFT IN RELEASED OUTPUT WAS CAUGHT BEFORE IT SHIPPED, by diffing against the tag.**
`--format yaml` renders the same view and shipped in 0.6.0. Moving the truncations out of that view
rewrote it — uid 12 → 32, `"none"` → `null`, digest 16 → 64, a key added — and **every one of
`show`'s tests passed.** A second pass then showed it still differed by KEY ORDER, two lines per
entry, because the entry dict was built digest-first where 0.6.0 put `path` first. R-3's amendment
is what settles the design — *"`show --format yaml` … is a rendering of a page, not an answer"* — so
the yaml renders through a display view and is byte-identical to 0.6.0's. A test now pins that,
because nothing did.

### Changed — `runprov diff` exits 1 for a named address that matched nothing, as L-81 says

Audit J, J-25. **`diff` contradicted a contract this package had already ratified.** L-81, decided
2026-09-01 and quoted at the top of `__main__.py`, puts *"a named target or filter that matched
nothing"* in the **1** family — *checked, and something IS wrong* — and reserves **2** for *could
not check*. `show <target>` and `log --script` both implemented it. `diff` returned 2, so a
consumer reading L-81 got the wrong answer for one of the ten commands.

This is a behaviour change on a documented path and Taylor ruled it on 2026-09-30, on the evidence
that L-81 already answered it rather than on a preference between conventions.

**`diff`'s other three refusals stay at 2**, and the line is L-81's own: an address naming a single
run, two addresses resolving to one run, and no history at all are all cases where no comparison
could be FORMED. **Matching one run is not matching nothing** — that distinction is the whole of
L-81's sentence.

**And nothing asserted what `diff`'s four refusals SAY.** An Audit J reviewer replaced all four
reasons with the literal `"could not check"`, left stderr untouched so the page still named the
route, and the entire suite stayed green — J-01's finding one command over, since `chain` gained a
reason and a test naming each of its four routes while `diff` had the same shape and nothing
equivalent. The four are now asserted as a distinct set, and each is asserted to name its own
route, because four unique strings all saying the wrong thing would satisfy a set check.

A test asserts the three target-taking commands agree on L-81's 1 family together, so the
agreement is the assertion rather than three facts that happen to line up.

### Fixed — a truncated `impact` walk exits 2 and now says so in the payload

Audit J, J-20. `impact --depth 0` empties `steps` while `seeds` stays non-empty, and C-07 is the
row that made that exit 2 rather than 0 — *"a pre-overwrite guard written as `runprov impact ref.fa
--depth 0 || abort` goes green and the reference is overwritten"*. The payload did not follow: it
was built ABOVE the fold that decides the exit code, so it printed `truncated: true` beside
`cannot_check: null` and exited 2. A payload asserting nothing went wrong, attached to a code
saying something did — which R-15's own guard calls worse than no payload at all.

**Two defects, and the second is the one worth recording.** `impact.payload` accepted a
`cannot_check` argument and **hardcoded `None` on the path where a chain exists**, so the reason was
honoured only in the no-walk state it was added for. A caller could pass one on this path and be
silently ignored, and the call site read as correct. A parameter accepted and dropped is worse than
one not offered.

The reason is read off `chain.truncated` — the same property the exit code reads twelve lines
below — because two expressions for one fact is H1-6, and here the fact is the verdict.

**And R-15's guard has stopped hand-listing what it checks.** This state was in neither of its
buckets, which is why it hid: `impact` had two entries and a third exit-2 state nobody had
enumerated. The guard's reason-check was also scoped by a name prefix with a hand-written count
beside it, and **that count broke the moment this row added a sixth state** — the stale-list
pattern inside the check written to avoid it. The scope is derived from R-16's table now, which
widens the reason assertion from **two commands to seven**: `chain`, `log`, `lineage`, `resources`
and `show` were unchecked for content and are not now.

### Fixed — `lineage --format json` said nothing about lines it could not read, and its two shapes differed

Audit J, J-21. Two defects in a payload that **shipped in 0.6.0**, fixed together on Taylor's
ruling of 2026-09-30. Both additive: `path` and `unreadable` are added, `schema` and `cannot_check`
keep the places they took since the tag, and the join's own six counters keep their names and their
order.

**A history where NOT ONE line parses was byte-identical to an empty one.** The count of lines the
reader could not use reached **stderr alone**, and R-4 tells a caller that stdout is the payload and
nothing else — so a consumer obeying the rules read a wholly corrupt history as a history with
nothing in it. Measured: three unreadable lines now give `unreadable: 3` where an empty file gives
`0`. **`show` was fixed for exactly this the day before and `lineage` was not**, which is what
fixing a defect per command costs when the commands share it.

**And the two shapes differed by `path`**, present only when the command could NOT answer — so key
presence depended on whether it succeeded, which is the inference R-8 exists to remove, and the
answered payload could not say which history it described. `lineage` was the only one of the three
commands sharing the missing-history guard whose no-history answer was **hand-written as a second
dict** instead of calling the answered path's builder; `log` and `show` both share theirs, and
`lineage` drifted within one commit. There is one builder now.

**A guard covers all of them, not two.** `test_a_cannot_check_payload_has_the_same_keys_as_a_real_one`
asserted this for `impact` and `diff` while its docstring claimed one shape per command; the new
test derives the command list from the parser, so a command cannot join the family and be skipped.
`report` and `verify` are excluded by measurement rather than omission — neither has a
cannot-check state with a different shape, because for a verdict command the inability IS the
answer (R-16).

### Added — `chain`'s payload names which route reached `CANNOT_CHECK`

Audit J, J-01. `chain --format json` said `status: "CANNOT_CHECK"` and nothing more, though it
reaches that verdict by four routes with different fixes: an edge that is `UNCHECKABLE`, `GAP` or
`UNCLAIMED`; a line that lost its terminator and merged with the next (G-03); a history with
nothing chained in it; and no history to read. The text page names each in words. `cannot_check`
now carries it, and is `null` for every other verdict.

**ADDITIVE ON A PAYLOAD THAT SHIPPED in 0.6.0** — the key SET, which is what a consumer reads
by. `cannot_check` is appended last and nothing is renamed or removed.

**CORRECTED 2026-09-30 by Audit J (J-02).** This entry first said *"every key 0.6.0 emitted keeps
its place, nothing reordered"*. That is false: measured against the tag, **8 of `chain`'s 10 keys
have moved** since 0.6.0 — `status` 2→8, `lines` 3→2, `attested` 4→9, `chained_from` 5→4,
`translated` 6→5, `merged` 7→6, `unreadable` 8→7, `edges` 9→3. The reorder is `abeff47`'s, not this
commit's, and **the I-24 entry below already records it with these exact two lists** — so this
section contradicted itself 190 lines apart and the newer statement was the wrong one. The reorder
is unreleased, so no consumer has met it; both statements would have shipped together.

The test cited as proof asserts the CURRENT order, which is a useful drift ratchet going forward
but is not what its comment claimed; its wording is corrected too. `chain.payload`'s own docstring
was honest about this all along — *"Key ORDER differs from the hand-written version and nothing
depends on it"* — so the code and this entry disagreed, and the code was right.

**The row as filed was wrong, and the correction is the part worth keeping.** It said the payload
"distinguishes none of" the four routes. Measured, it distinguishes **all** of them — `lines`,
`chained_from`, `merged` and the edge statuses all travel, and each route is a different
combination. Unlike I-08, no input is private. What was missing is the **conclusion**: naming the
route means reimplementing the verdict's fold including its precedence, and the precedence is the
part that cannot be derived, because when two routes apply at once only the fold's order decides
which is reported. That is I-08's shape one level up — the inputs travelled and the conclusion
did not.

**One fold, two readers.** `status` and `cannot_check` are both read off a single `_verdict`
property rather than computed separately. The precedence is the fact here, so two folds in the
same order would be two chances to get it wrong with no way to notice — H1-6 is the row where one
fact resolved a second way disagreed with the first. A test asserts the order directly, including
that `BROKEN` still beats everything so a reason never appears beside an accusation.

### Changed — every exit-2 state that is an ANSWER now carries its payload

ADR-0017 R-15, decided 2026-09-29, applied to the commands that predated it. Five states where a
command formed its question, read what it was given, and could not answer now serialise instead
of printing to stderr alone: `impact` with no history, and `diff` with no history, with one
address naming fewer than two runs, with a named address matching nothing, and with two addresses
resolving to the same run. Each carries `cannot_check` with the reason, and `diff` carries
`settled: false` beside it — the same fact its exit code carries, so a consumer keying on
`settled` needs no special case.

**Three states deliberately stay silent, and the test now says so rather than leaving it to
look like an omission.** `report` with an artifact that is not there, `impact` with a target that
is neither a file nor a digest, and `diff` with an empty run address are all cases where the
command could not FORM its question. R-15 reserves an empty stdout for exactly that, and it is
the only signal separating *I could not answer* from *you mistyped this*. `check` with a
directory that does not exist established the precedent when it shipped.

**The ratchet that tracked this work was wrong in both directions, and that is worth recording.**
It named four states; two of those were already correct, and three of `diff`'s five were missing
from it entirely. A hand-written list of states goes stale exactly as a hand-written list of
fields does, and the enumeration it was standing in for lives in the code.

**`impact` and `diff` both promise in their own docstrings that nothing is absent from their
payloads.** A `cannot_check` object that dropped a field would break that where a consumer can
least cope — the run where something already went wrong — so a test compares the two shapes' key
sets. It caught `Chain.unreadable` missing from the new branch on the first attempt: I-01's
field, added to the structure long after, invisible to every other test because nothing built
that branch.

### Added — `runprov show --format json`, and T-33 is complete

ADR-0017, the seventh and last row of T-33. **All ten commands that answer a question now offer
`--format json`**, which is R-3 satisfied rather than scheduled; the test that tracked the
remaining work has counted down to zero and now asserts the rule outright.

**The shape was decided by R-3's amendment, not chosen.** *"`json` under R-5 is an ANSWER … The
same holds for `show --format yaml`, which is a rendering of a page, not an answer."* So this is
not the YAML view with a schema bolted on, and the difference is worth two facts: `unreadable`
and `in_flight` previously reached **stderr only**. A consumer obeying R-4 — stdout is the
payload and nothing else — could reach neither, and would read a page assembled from a torn
history as complete, or one describing a run that is still writing as finished. `in_flight` is a
list rather than a count, because the question it answers is *which*.

**Two shapes, and the absences are R-8.** With no target, `target` is `null` and the object
carries `project`, `state` and `in_flight`. With a target it carries `matched` and `runs`, and
those three keys are absent rather than null: a target page never builds the artifact index,
never computes staleness — the flags are refused with a note — and never scans for markers. An
absent key is *this page did not look*; `null` would claim it looked at three things and found
nothing in them.

**The payload embeds the view the renderer is given rather than re-deriving it**, which is a
stronger guarantee than the perturbation guards its siblings carry: those assert that two
renderings agree, and this leaves no second expression that could drift.

**Both non-zero exits carry the payload.** A target that matched nothing exits 1, and a missing
history exits 2; each is an answer, and R-15 requires both to serialise. The first was found by
measuring rather than reasoning — it exited 1 with empty stdout, which under R-15 is the signal
for *the invocation was wrong*, and the invocation was fine. This row also supplies the entry
that removes a deliberate `KeyError` from the shared missing-history guard, left there when
`log` was built because it was unreachable until `show` gained this flag.

### Added — `runprov resources --format json`, the measurement rather than a request

ADR-0017, the sixth row of T-33. R-12 named this command's builder and was right twice over:
`Measurement` existed, and it already carried `source` and `unavailable` — the two things R-7
requires to travel with a number were here before the rendering was.

**`source` is the field that matters.** ADR-0013 R-5 is the row establishing that a cgroup peak
and a `getrusage` peak are different quantities; a figure without its source is one a consumer
can compare wrongly and never know it. `unavailable` lists what could not be obtained and why,
in the same object as what could.

**`--margin` is deliberately absent.** It scales a REQUEST for a scheduler, and this payload is
the measurement; a consumer applying its own headroom needs the number that was measured, not
one already multiplied by somebody's default. `--format slurm` and `--format k8s` remain the
renderings that produce requests.

**Both exit-2 states serialise, and they are different answers.** A history that is not there,
and a history that was read and holds no run carrying the block. Each gives every figure `null`
with `cannot_check` saying which — never a shape that could be read as a measurement of zero,
because this handler's own docstring says a renderer printing a request from no measurement
"would be the worst possible output, because it looks exactly like a measured one".

**Four page/payload asymmetries, named as a set** — more than any sibling has. `max_vms_bytes`,
`io_read_bytes`, `io_write_bytes` and `io_self_only` reach the payload and no state of the text
view: a person sizing a job reads peak RSS, since virtual size counts address space a process
reserved and never touched. All four are the safe direction, and naming them as a set is what
makes a fifth fail a test rather than be discovered by a consumer.

### Added — `runprov log --format json`, the ANSWER rather than the records

ADR-0017, the fifth row of T-33. R-3's amendment already drew the line this implements:
`--format jsonl` is the RECORDS, one per line, as stored, and `json` is a single object
carrying the schema, the question's result, and what could not be established. A consumer
asking *what did this command find* and one asking *give me the records* are asking different
things, and only the first has anywhere to put a qualification.

It carries `shown` beside `total`, because an empty `records` list means one thing after a
`--script` that matched nothing and another over a history with nothing in it — the same
distinction `check.examined` exists for. `matched` is a **tri-state**: `true`, `false`, or
`null` when nothing was NAMED, since `--script` and `--run-id` name a record while `--failed`
selects a class and no failed runs is the good answer. `selectors` normalises argparse's own
defaults, which are values rather than absences — `--script` defaults to `""` and `--limit` to
`0`, and a payload saying `"script": ""` claims a script named empty string.

**This is the one format that materialises, by construction.** An answer is a single object, so
it cannot be written until the last record has gone past; `jsonl`, `yaml` and `text` still write
each record as it streams and remain what a 100,000-run history should be read with. The
docstring and the README both say so rather than leaving it to be found on a large file.

**`lineage` gained R-15 compliance from the same line.** `log`, `show` and `lineage` share one
missing-history guard, and it was the guard that was silent rather than the commands: a named
history that is not there is an ANSWER, and both now say so in JSON with `cannot_check` carrying
the reason. `lineage`'s ordinary payload gained `cannot_check: null` in the same pass, because a
key present at exit 2 and absent at exit 0 forces exactly the inference R-8 exists to remove.

### Added — `runprov check --format json`, and a sweep that scanned nothing says so

ADR-0017, the fourth row of T-33. R-12 already named this command's builder and it was
accurate: `check.Report(examined, entry_points, flagged, unparseable)` existed and only the
rendering was missing. `check` is the command a CI job runs, so it is the one whose answer is
most often read by something that is not a person — and until now that something had to parse
the prose of a page whose wording this file has changed more than once.

**`examined` is the field that matters and it is why R-12 named it.** A sweep that parsed no
Python and a sweep that parsed 647 files and found nothing produce the *same empty* `flagged`
list, and A-08 is the row where that produced a green gate over a CI typo. The payload carries
`examined`, `entry_points`, `ok` and `examined_nothing` — the last a REASON in words rather
than a flag, because "no Python file was found here" and "files parsed, none is an entry point"
are different mistakes with different fixes. `null` there means the sweep did check something,
which is R-8's *looked and found none* rather than *this did not look*.

**Exit 2 carries the payload, and a missing directory does not.** This is the first command
built under R-15, decided the same day: a sweep that could not conclude is an ANSWER and
serialises; a directory that is not there means the command could not start, so stdout stays
empty. Both exit 2, and that difference is the only thing separating them for a consumer —
which is the whole of why R-15 exists, `argparse` having taken exit 2 for usage errors first.

The exit code is unchanged by the format. A guard walks the payload's own leaves and asserts
each one moves the page when it changes, so a field cannot reach one rendering and not the
other, and the two ratchets that count the remaining `--format json` work both shrink by one.

### Fixed — `verify` and `lineage` say which shape their JSON is, as the other four already did

Audit I, I-18. ADR-0017 R-5 requires every JSON payload to carry
`"schema": "runprov.<command>.v1"`, so a consumer can tell which shape it has without inferring
it from which keys happen to be present. `verify --format json` and `lineage --format json`
shipped in 0.6.0 emitting a raw dict with no such key, while `report`, `diff`, `impact` and
`chain` have carried one since they were written.

**R-3's own amendment lists both commands as done, which is how it went unnoticed.** The rule
was applied from a list of the commands that answered in JSON when it was written, and two more
grew the format afterwards — the scope pattern in a rule rather than in a check. Both sides are
now derived instead: a test reads the commands that offer `--format json` out of the parser by
AST, reads the commands whose schema is actually asserted out of the test file's own
`runprov.<name>.v1` literals, and fails naming any command in the first set and not the second.
A seventh JSON command fails it on the day it is added. `export` is outside R-5 and not by
omission — its formats are `ro-crate` and `prov`, which carry their own schemas.

**Additive on a payload that has shipped.** Nothing is renamed, reordered or removed; one key is
added at the front of each object, so a consumer parsing 0.6.0's output keeps working. `verify`'s
key is added by a `payload()` wrapper rather than inside `verify()` itself, because the dict that
function returns is an in-process result other code reads — including `report`, which has a
schema of its own — and only the published shape needs to say which shape it is.

### Changed — `runprov chain --format json`: two changes to a payload that had already shipped

Audit I, I-24, and the row is about the CHANGELOG rather than about the code. `chain --format
json` shipped in 0.6.0 on 2026-09-23. **Three** commits changed its output afterwards and none
said so here — the only released output this project has modified without an entry, which is
exactly what a changelog exists to stop.

**CORRECTED 2026-09-30 by Audit J (J-27): this entry said TWO, and its own enumeration was the
stale list.** The one it missed is the earliest and the only one that changed a VALUE rather than a
shape: **`7354671` (2026-09-24) moved `edges[].wrote` from `null` to a version string** on every
`UNCHAINED` edge, and on `UNCLAIMED` edges. Measured with the tagged module loaded by path:
`v0.6.0` gives `wrote = None` on all six edges of the 0.5.0 corpus history, HEAD gives `'0.5.0'` —
**18 value changes across the cross-version corpus**, on the 0.3.0, 0.4.0 and 0.5.0 histories,
type `NoneType -> str`.

`7354671`'s commit message disclosed it; its CHANGELOG entry did not, and closed *"a genuine
pre-chain history reads exactly as it did"* — the three genuine pre-chain corpus histories are
precisely the ones whose JSON moved. **No schema bump is needed**: `Link.wrote` is declared
`str | None` and documented as *"the runprov that wrote it, when the line says so"*, so 0.6.0 was
under-populating against its own stated meaning and HEAD populates it correctly. The defect was the
silence, and this row existed to end exactly that.

**And the lesson is about this row's own shape.** I-24 enumerated the changes as a hand-written
list and it went stale in six days — the failure mode this project's entries call out for
hand-written FIELD lists, now met for a list of commits. Audit J found the same shape four times in
two days: a list of fields, of states, of guards, and of commits.

**Key order moved** (`abeff47`, 2026-09-24). The payload was hand-written in `__main__.py` and
is now derived from the `Report` structure, so the keys come out in the structure's order:

```
0.6.0    schema, path, status, lines, attested, chained_from, translated, merged, unreadable, edges
now      schema, path, lines, edges, chained_from, translated, merged, unreadable, status, attested
```

**The key SET is identical** — measured, nothing added and nothing removed by that commit — and
a JSON object is unordered, so no conforming consumer can notice. It is recorded anyway: a
reader comparing two files byte for byte sees a difference, and "you should not have depended on
that" is a thing to be able to look up rather than to be told.

**`edges[].could_chain` added** (`a0a48ab`). A boolean on every edge, saying whether that line
could have carried a `prev` claim at all. Without it the page's diagnosis reached no consumer:
two histories differing only in a version string print opposite pages — *"written before the
chain existed"* against *"they do NOT predate the chain"* — and produced payloads identical but
for `edges[].wrote`, because the threshold that separates them is private, in no document, and
`null` on every 0.1.0 record. **Additive**: nothing renamed, reordered or removed, so a consumer
parsing 0.6.0's output keeps working.

Both are `runprov.chain.v1` still, and correctly: R-11 versions the MEANING of a field, and no
field changed meaning. The README now documents this command, which it did not before — see
I-23.

## [0.6.0] — 2026-09-23

### Added

* **`runprov chain` — has the run history been edited since it was written?** (T-32, ADR-0016.)
  Every history line now carries `prev`, the sha256 of the line before it, so an edit — or a
  deletion or reordering anywhere but the very end — breaks the link that vouches for it.
  Nothing detected that before: change line 40 and `log`, `show`, `diff`, `impact` and
  `report` all repeat the new value with no sign anything moved.

  **The newest line is attested by nothing until the next run appends**, because a line cannot
  contain its own digest, and for the same reason a truncation of the tail cannot be seen from
  the file alone. The report says both, every time, rather than printing a coverage figure it
  cannot support.

  **Tamper-evident, not tamper-proof, and the command says so.** Each digest is public, so
  whoever can edit the file can also append a forged line or rewrite from a point and re-chain.
  What this catches is retroactive editing by someone who did not re-chain — the realistic case,
  where a number looks wrong and someone opens the history in an editor to fix a "typo".

  **Checkable with `sha256sum` and nothing else.** That is why `prev` is a plain top-level
  string and why the digest is over the line's bytes as written rather than any canonical form.
  The nine-line shell recipe is in the ADR and in the suite: it agrees with the package, and it
  reports an edit to line 3 as line 4 breaking — the line *after* the one that changed, which
  is the counter-intuitive part the report states outright.

  A history written before the chain is **anchored by the next append**, not left behind: one
  run is enough to make editing the last pre-chain line detectable. The report always states
  how many links it checked against how many lines exist, because "INTACT" over a file whose
  chain covers three of nine hundred lines would be the vacuous pass this project keeps fixing.
  A torn or corrupt line is `COULD NOT CHECK`, never an accusation.

  **The verdict is per EDGE, not per line, and that is what makes it trustworthy.** A line
  carries two separate facts — *is my claim about my predecessor correct*, and *are my own bytes
  attested by my successor* — and every wrong answer this feature produced came from conflating
  them. The unit is the adjacent pair, each pair resolved through a decision table over four
  enumerated inputs, and the file's verdict is the worst edge and nothing else. **Measured: flip
  any single byte the report says is attested and the chain never stays silent — 2 152 positions
  over four shapes (intact, torn mid-write, mixed-version, written before the chain existed),
  every one of the 255 possible substitutions at each, 548 760 cases, zero escapes.**
  `attested` is a count of edges that hold, so it can never exceed the lines it had.

  **That sentence used to read "3 192 cases … zero escapes" and it was not true, which is worth
  recording rather than quietly restating.** The gate that produced it skipped every `\n` byte,
  and the one escape that existed was at a `\n`: overwrite the terminator between two attested
  lines and the two records merge into a single unreadable line while the verdict stayed
  `INTACT` and the exit code stayed 0 — both runs gone from `log`, `show` and `report`, every
  byte of both still on disk. Two of its four shapes were also already non-`INTACT` before any
  flip, so nothing could escape them and the assertion held for free. **A destroyed record
  terminator is now `COULD NOT CHECK`, exit 2, named on both renderings** — and the page says
  *this is not evidence of an edit*, because what the two merged records used to say cannot be
  read back, and because an `fsck` zero-filling a block it cannot recover joins two lines
  exactly as a hand edit would. What the report states is the narrow claim it can stand behind:
  a truncating crash cannot produce this. An honest crash is untouched and still costs a
  project nothing.

  Three consequences a reader will meet. A CRLF translation is a **per-line** fact, so one stray
  carriage return from a `core.autocrlf=true` checkout no longer discards every finding in the
  file. The version that wrote a line is resolved from the **run**, not the line, because no
  released version writes a `tool` block into a start line — half of every history. And a line
  whose predecessor is unreadable answers `COULD NOT CHECK` rather than `BROKEN`: a tear that
  happened later cannot be told from an edit, and saying so is the honest answer.

  **A line that made no chain claim is reported `UNCLAIMED`, never as tampering.** It is
  decisive — exit 2, so it can never be read as a clean bill — and it is named on the report
  with the causes it cannot tell apart: an append that could not take the file lock writes no
  claim by design, a run still in flight has not written its completion record yet, and so
  would a line inserted by hand. Both innocent cases produce files in which every record is
  present and every byte is as written, and nothing in this package can clear a finding, so
  calling them a break made the only remedy *editing the history*. What this gives up is
  stated rather than hidden: a line appended at the very end by someone who did not compute
  `prev` is now exit 2 instead of exit 1. A splice anywhere else still breaks the chain at the
  next link, and no history that was `BROKEN` becomes `INTACT`.

  **`chain --format json` — the payload, named here because nothing else names it.** It is the
  package's only output carrying a `schema` key, `runprov.chain.v1`, and its shape changed
  twice while this entry was being written — gaining `merged` and then `unreadable` — with no
  published description of any of it. Nothing breaks: the command is unreleased and ADR-0017
  R-11 states the payload is not a stable API on its first release. But a versioned string with
  nothing written under it invites one round of "v1 meant something else last month", so:

  | key | what it is |
  |---|---|
  | `schema` | `runprov.chain.v1` |
  | `path` | the history read, always POSIX-spelled so a Windows record reads the same |
  | `status` | `INTACT`, `BROKEN` or `CANNOT_CHECK` — the file's verdict, the worst edge |
  | `lines` | lines in the file |
  | `attested` | edges that `HOLDS`; never negative, never more than `lines` |
  | `chained_from` | the first line carrying a claim, or `null` if none does |
  | `translated` | how many lines have a CRLF-translated terminator |
  | `merged` | lines whose record boundary was destroyed, so two records read as one |
  | `unreadable` | lines that carry no readable record |
  | `edges` | one object per edge: `line`, `status`, `claimed`, `computed`, `wrote` |

  **`edges` carries every edge, not a selection.** It replaced four hand-picked buckets, and
  three mutations of those survived the suite because the only test of them used a clean file
  where every bucket was empty. An edge's `status` is one of `HOLDS`, `HOLDS_TRIVIAL`,
  `UNCHAINED`, `GAP`, `UNCHECKABLE` or `UNCLAIMED`; `claimed` is the digest that line claims
  for its predecessor and `computed` the digest of the predecessor's bytes as they sit, so a
  reader can run `sha256sum` against the two without parsing a sentence. `status` and the exit
  code say the same thing: **0** `INTACT`, **1** `BROKEN`, **2** `CANNOT_CHECK`. A missing
  history still emits a well-formed payload — `"lines": 0`, `"edges": []`, exit 2.


### Fixed

* **The source distribution no longer carries the path of the machine that built it.**
  `tests/corpus/` holds records from real runs of every released version, and 40 of those files
  named this repository's absolute path in `command`, `argv[0]` and `code.script_file` —
  `_normalise` rewrote the corpus tree's own root but never the scenario script's, which lives
  outside the tree it normalises. One test also carried the build host's name in a sample of
  expected output. **The wheel was never affected**: it contains package code and nothing else.

  **0.5.0's sdist on PyPI carries both and cannot be replaced** — 32 files with the path, one
  with the hostname. Nothing else leaked: no username, no credentials, no data.

  The scanner that should have caught it matched a hand-written list of prefixes — `/home/`,
  `/Users/`, `/tmp/` and three more — and this repository lives under `/mnt/`. It now asks
  whether a path is **absolute at all**, which is a property of the string rather than a guess
  about where people keep their code. A second check sweeps every tracked file for the
  repository's own resolved path and the running host's name, both read off the machine at test
  time, because both of these leaks sat outside the corpus trees the first scanner walks.

## [0.5.0] — 2026-09-17

### Added

* **`runprov impact <file>` — what was derived from these bytes, and in what order it rebuilds
  (T-31, ADR-0015).** `verify` answers that per artifact but only for artifacts you already
  thought to name; `lineage` holds the DAG and walks it backwards. This is the forward
  direction, reported with depth because the answer is an **order** — a set of nine filenames
  does not say which to rebuild first.

  **It answers what *did* derive, never what *will* break**, and that gap is the whole of its
  honesty: a script that never imported runprov, a read that bypassed registration, a pruned
  history. **An empty result reads "no recorded run read these bytes", never "nothing depends
  on this"** — one is a fact about the history, the other a claim about the world, and the
  second would be a green light to overwrite a reference. The blind spots print on every
  answer, not only the empty one.

  Connectivity comes from the single walk `lineage` already makes: the digest rule (index on
  `content_sha256`, `sha256` **and** `sha256_tree`, because preferring one and falling back
  compares two different keys and invents orphans) is not copied — `_lineage` fills two
  out-parameters during the passes it already makes, the convention `bad` and `scripts`
  already follow.

* **`runprov diff` — why is today different from last month (T-30, ADR-0014).** The question
  asked most often, and answering it used to mean opening two records side by side. Everything
  needed was already recorded, including the step argument digests ADR-0010 built expressly so
  that *"did this function see the same inputs?"* would be answerable.

  **A difference and an incomparability are not the same answer, and that is the whole design.**
  A run on 3.11 could not see what a run on 3.12 saw; a dirty tree's commit does not name the
  code that ran; a `getrusage` peak and a cgroup peak are different quantities. A diff that does
  not know this reports a change of *interpreter* as five functions appearing. So comparability
  is decided **per dimension**, with three verdicts rather than two, and `unchanged` always
  states what it was examined over.

  **Incomplete is not incomparable either** — a run with an unregistered read can still report
  an input that moved; what it can never support is the word `unchanged`. Exit 0 means
  comparable *and* identical in every dimension.

  `runprov diff align` compares the last two runs of a script; two addresses compare two runs.
  It refuses to compare a run with itself, and never compares a run with its own in-flight
  start marker — which the first version did, reporting that the schema, the packages and the
  observation block all differed, because one of the two was not a finished run.

### Added

* **A cross-version record corpus — the suite can now read records it did not write.** Every
  other test in this project builds a record with the same code that reads it, which leaves one
  failure structurally invisible: **a record written by last year's version that this year's
  version reads differently, or refuses.** `tests/corpus/` closes it. Each released wheel is
  installed from PyPI, one fixed scenario is run under it, and the resulting tree is kept.

  **It is a measurement, not a fixture somebody typed.** The artifacts and the environment
  snapshot are copied byte for byte and never edited — the artifact carries the pin whose body
  digest `verify` re-derives, and the snapshot's filename *is* the digest of its body, so a
  corpus that had to be rewritten to be moved would be measuring the rewriter. Only the record
  files are normalised, and only to replace an absolute root; measured first, not assumed —
  with relative paths the sole absolute values reaching a record are `cwd` and `command`.

  **Verified by reinstating the defect it was built for.** Putting Audit C's C-03 sort key back
  turns the directory-pinning artifact STALE in all four captured versions at once. Seven more
  mutations — the pin's body field, the history schema, the steps shape, `content_digest`, the
  manifest, one artifact byte, and an edit to the scenario itself — are all caught. One of them
  found a real hole while it was being written: `verify` reporting OK does not prove the body
  was *checked*, so `body_checked` is now asserted beside the verdict.

  `data/refs` is a directory whose subdirectory names are chosen rather than illustrative:
  `panel/`, `panel.old/` and `panel-v2/` sort in **opposite** orders under a string key and a
  parts key, because `/` is 0x2f while `.` is 0x2e and `-` is 0x2d. Flat filenames sort
  identically under both, so a corpus built from those would have *looked* like it covered
  C-03 and would not.

  The version list is derived from the directory, the command list from the parser, and a
  released version that is never captured fails the suite one release later — because this
  project's record on remembered rules is seven misses for the scope pattern and three for
  `README-pypi.md`, so the harness may not depend on one.

### Fixed — three smaller ones from the same pass

* **An archived lock file was reused by NAME, not by content.** The name is derived from the
  digest, so an existing file at it is not evidence about its bytes: a torn write from before
  atomic writes leaves a prefix under a name claiming a digest it does not have, and every
  later run sees the name, records `reused: true`, and never rewrites it. The record then
  asserts a `sha256` that does not describe the file it points at. Same defect and same remedy
  as the environment snapshot, one function along, applied there and not here.

* **`runprov report`'s digest fallback counted distinct PATHS, not distinct RUNS.** Two runs
  writing byte-identical bytes to the same recorded path — every re-run of a deterministic
  pipeline — collapsed to one, so the ambiguity guard passed and the newest run was named for
  an artifact found somewhere else. And one run that wrote identical bytes to two paths counted
  as two, so a moved artifact a single run plainly produced was reported NOT FOUND. Wrong in
  both directions from one key; the question is "which run", so runs are counted.

* **`runprov impact` called a sum of per-run counts a floor on paths.** Each run records the
  distinct paths its watch dropped; adding those across runs gives drop EVENTS, and a hundred
  runs dropping the same 2 000 system paths printed "at least 200 000 path(s)". The number is
  fine and the sentence about it was not — the same overstatement removed per-run, arriving
  through the reader added to fix it.

### Fixed — `runprov report` says when the bytes are not the bytes that run recorded

* **A page could pair one run's identity with another run's inputs, and report OK.** The
  path-matching branch of `find_run` assigned unconditionally, so when the named record's own
  recorded digest for that path contradicted the bytes on disk, it had proof the record did not
  describe them and returned it anyway — discarding an unambiguous digest match. The run block
  came from that record and the "inputs it was made from" block from the artifact's own pin,
  i.e. from a different run. Three commands gave three answers for one file: `report` named
  v1, `verify` named v2, `show --stale` said MODIFIED. Reached by publish-by-copy (a staged
  result copied to a stable name) or by restoring a good copy over a bad run.

  **The path match stays the named run and the disagreement is now printed**: *this run
  recorded X for this path; the file now hashes Y; those bytes are the output Z recorded by run
  W*. Both digests are recorded facts and the comparison is the one `show --stale` already
  performs — nothing is inferred. Two alternatives were prototyped and are worse: preferring
  the digest names a run that never touched the path when an interrupted rewrite leaves an
  empty file colliding with some other empty output, and returning no run strips the producer
  from every ALTERED page, which is where "who wrote this" matters most.

  The exit code does not move. `report` exits on `verify`'s verdict, and `verify` is right —
  the pin is internally consistent and its inputs still hash correctly. What is wrong is which
  history record attached to the file, which is a property of the history. The precedent is the
  UNREGISTERED block, the loudest line on the page, which has never moved the exit code either.

### Fixed — `runprov diff` compares the code that ran, not only the commit

* **A changed analysis script passed the gate when the commit did not move.** `git status`
  reports neither a gitignored module nor a script outside the repository, so `git_code_dirty`
  was False, the commits matched, and `code` reported `unchanged` — while the same history line
  carried a different `imported_code.digest`. `run.code()` on an out-of-repo script is the
  documented purpose of that API, and the README says of that digest, in as many words, that it
  answers *did any first-party code change between these two runs*. ADR-0014's own precondition
  table already named `imported_code.omitted`; the implementation was handed the field and did
  not look at it. Reproduced end to end: edit a `run.code()` script between two runs of a clean
  tree and the command exited 0. It exits 1 and names both digests.

  **Exactly one side carrying a digest blocks rather than compares.** `imported_code` entered
  the history without a `HISTORY_SCHEMA` bump, so two records legitimately share
  `runprov.history.v2` and disagree about whether the field exists — and `hash_imported_code`
  can be off on one machine and on elsewhere. Comparing there would report a code change for
  every pair straddling that date. Neither side carrying one is agreement, not a refusal.

  **A truncated digest is a note, not a block.** Past `imported_code_max` the digest covers the
  kept prefix, which the page now states; blocking on it would stop any project with more than
  200 first-party modules from ever exiting 0. `configure(imported_code_max=…)` is there for
  anyone who wants strictness.

### Fixed — cost can fail the gate again, because the noise model was the defect

* **`runprov diff` could never fail on `resources` — including when the two figures were not
  the same quantity.** A `getrusage` peak compared against a cgroup peak printed `NOT
  COMPARABLE — different quantities` and exited **0**, which ADR-0014 clause 4 forbids and
  which that ADR's rejected-alternatives section refuses by name.

  The cause was three attempts at the wrong problem. Every pair of runs differs in cost, so
  letting cost decide the exit code made a gate that could never pass; the fix reached for was
  to declare the whole dimension non-decisive, and that swallowed incomparability along with
  noise. **The defect was the noise model.** Measured over twelve identical runs on one
  machine: `wall_seconds` spreads 111% but only 0.035 s, while `max_rss_bytes` spreads 1%.
  **Time noise is absolute; memory noise is relative** — so a relative band alone could never
  absorb sub-second wall jitter, which is why it kept failing and kept being worked around.

  A difference is now material only when it clears **both** a 5% band and an absolute floor
  (0.5 s, 0.5 s, 8 MiB — roughly 14x and 33x the measured noise). With that, cost settles on
  exactly the same terms as every other dimension: jitter produces no difference at all, a real
  regression exits 1, and an incomparable pair exits non-zero. Nothing is exempt, and ADR-0014
  is amended with the measurement rather than with an exception.

  Two runs that **both** predate the `resources` block are now comparable and agree — they
  measured nothing, in the same sense in which two runs that both declared no steps agree.
  Blocking on absence would have made every history written by 0.1.0–0.3.0 permanently
  non-zero, which is the gate-that-cannot-pass arriving a third time.

* **A zero-step comparison keeps its truncation reason.** `steps` reports `0 vs 0` both for two
  runs that declared none and for a run whose observation was cut off, and the branch that
  distinguishes them could drop that reason with the suite green — `unchanged`, settled, gate
  passed over a census both runs knew was partial.

### Fixed — `runprov diff` says when a run did not finish

* **A run that CRASHED compared `unchanged` against one that succeeded, and exited 0.**
  `compare()` had seven dimensions and none of them read `status` or `failure`, though the
  history carries both deliberately. A script that writes its table and then raises — a
  post-processing step blowing up after the output is already on disk — records identical
  inputs, outputs, parameters, packages and commit to its predecessor, so every dimension
  reported `unchanged` while the traceback sat in the same history line the diff had just
  read, and `runprov log` printed `FAILED RuntimeError: …` from that very line.

  **A bare inequality would not have fixed it:** when both runs crash identically the statuses
  agree, so `runprov diff <script>` reported a clean green comparison **forever**. The new
  `status` dimension therefore emits a per-side evidence line — `B failed: RuntimeError: …` —
  whenever either side did not finish, and `render` marks the header lines `[failed]` so the
  fact is visible at a glance where `show` already puts it.

  An absent `status`, or a `running` one from a mid-run sidecar, BLOCKS rather than compares:
  a run that has not finished cannot be said to match or differ. Poisoning every dimension
  when a run failed was prototyped and rejected — `code`, `parameters` and `packages` are
  recorded at start and fully known for a crashed run, and blanking them would contradict
  ADR-0014's own amendment that incomplete is not incomparable.

### Changed — one recorded digest moves, and only on Windows

* **`sha256_tree` for a directory input pinned by 0.1.0–0.4.0 ON WINDOWS has moved. POSIX
  records are unchanged.** This is the one exception to this project's standing rule that the
  tree hash does not move, and it is written here because the previous two attempts at this
  were not.

  `PurePath.__lt__` compares a **case-folded** key on Windows and only there, so the released
  versions hashed `README.md` and `data/` in one order on Windows and another on Linux — the
  same tree, two digests, which is a digest that cannot answer the only question it is asked.
  Fixing that necessarily moves one platform: **there is no sort key that equals both the
  folded and the unfolded order.** Measured over a real project tree, 69 of 339 directories
  (20%) order differently under the two, which is any tree mixing a capitalised and a
  lowercase entry.

  **`runprov verify` recognises the old order and says so.** A directory pinned that way
  reports `STALE` with the reason *"this matches the tree digest a pre-0.5.0 run recorded ON
  WINDOWS, where the order was case-folded; the contents are unchanged — re-pin"*. Still
  STALE, deliberately: the pin no longer identifies the tree under the digest this version
  computes and re-pinning is required, so `OK` would be a green over a record that needs
  action. A genuinely changed directory still gets a bare `STALE` with no excuse attached.

  The check is not weakened by the fallback. The hashed stream is `name\0digest\0` per file
  with fixed-width digests, so it determines the **ordered** (name, digest) list — a stream
  matching in folded order has the same names and the same file digests as the pinned tree,
  i.e. it is that tree. Both digests come from one walk, so a 40 GB reference directory is not
  re-read to answer a question about its order.

### Fixed

* **Two audits over the same code, 32 distinct defects, and the second was aimed at the
  first's repairs.** Audit B put 30 read-only reviewers over the package and found 21; four
  MORE were then introduced by the fixes themselves, caught only by tests written before them.
  So Audit C put 30 more over the diff of the repairs, each told what a change *claimed* to do:
  11 further defects, three high. The rate is the finding worth recording — a fix is as likely
  to be wrong as the code it fixes, and only a reader who did not write it has caught either.

  **`sha256_tree` moved and nothing said so.** A fix meant to stop the directory digest
  depending on the machine changed it on Linux and macOS instead: `PurePath.__lt__` compares
  part-wise, the sort it replaced compared the rendered string, and `/` competes with `.` and
  `-` there. Every directory input pinned before it verified STALE with nothing on disk
  touched. The digest is back where it was, pinned by its literal value in the suite.

  **Three commands could never exit 0.** `diff` marked `steps` NOT COMPARABLE for every pair
  of history records (the history stores a count, the sidecar stores the list), and smoothed
  every resource figure except `max_rss_bytes` — the one that actually jitters between two
  identical runs. `impact --depth 0` truncated its walk to nothing and exited 0, the code that
  means *checked, and nothing is wrong*, so a pre-overwrite guard went green over a file three
  artifacts derive from. It exits 2 — COULD NOT CHECK — which is what a truncated walk is.

  **`runprov report` named the wrong run.** Matching on content before path meant a
  byte-identical file written later somewhere else did not merely win, it destroyed a correct
  exact-path match. Path wins; a digest match decides only when it is unique.

  **A checkpointed sidecar was left saying `running` on a run that succeeded**, with a
  phantom double-stamped twin beside it holding the real record — because the rule "do not
  re-stamp a name already stamped" was written as a list of one name, and a later change
  routed a second name through it. The exclusion is derived now. That is the third time this
  package has shipped the same shape of defect, and the rule is in the ledger.

  **Bounds that announce themselves, and readers that listen.** The audit-hook watch counted
  open *events* rather than distinct paths, so one reference file read a thousand times past
  the cap recorded a thousand lost files — an overstatement in the permanent record. It counts
  distinct paths, saturating, and says "at least". The field it writes was read by nothing:
  `diff`, `report` and `impact` all still judged completeness from `unregistered_reads` alone,
  which is EMPTY when the watch went blind. All three consult it now, and `diff` refuses
  `unchanged` over a census either run knew was partial.

  Also: drive-RELATIVE names (`C:data/x`) escaped the project root on Windows where
  drive-qualified ones no longer did; a pinned artifact's temporary file sat at the umask
  default for the whole write block, so a result restricted to 0600 was group-readable for as
  long as the run took; and an environment snapshot written by a pre-fix version on Windows
  was reported `reused: true` forever, its recorded sha256 not describing its own bytes.

  Every fix carries a regression test, and each was mutation-checked in a copied tree as a
  positive control: twelve mutations, twelve caught.

## [0.4.0] — 2026-09-16

### Added

* **`resources` — what a run actually consumed, and `runprov resources` to render it (T-29,
  ADR-0013).** To put a pipeline on a cluster you must declare `--mem` and `--time` before you
  have run it there, and `#SBATCH --mem=64G` is a statement of BELIEF — a hand-maintained log
  in a different domain. Every record now carries the measurement; the command renders it as
  Snakemake benchmark columns, a Slurm preamble, or Kubernetes `requests`/`limits`.

  **It is a floor, and it says so.** Slurm and Kubernetes enforce against the **cgroup** —
  every process concurrently, plus page cache — while `RUSAGE_CHILDREN` is the high-water mark
  of the largest **single** child: measured, three children holding ~150 MiB at once report
  162 MiB, not 450. A figure pasted into `--mem=` without that caveat gets the job OOM-killed.
  When the run owns a cgroup (Slurm step, container) it reads `memory.peak`, which **is** the
  enforced quantity, and the record names which mechanism answered. Outside one it refuses the
  ambient group: on a workstation that is the desktop session, 8 138 MiB.

  Units are canonical in the record — bytes and seconds — because the two targets disagree in
  ways that corrupt a number silently: Kubernetes memory in `M` rather than `Mi` is a 4.8%
  error that reads like a typo, and its CPU is a **rate** in millicores, not a core count.

  **The specification is checked, not remembered.** ADR-0013 numbers sixteen requirements and
  its requirement-coverage guard derives that list from the ADR, failing if any
  has no test citing it.

## [0.3.0] — 2026-09-16

### Added

* **`runprov report <artifact>` — one artifact, one page, for a quality file.** The question
  an accreditation assessor asks is not the one `log`, `show` or `verify` are shaped for:
  *for this reported result, show me which data and which version of the method produced it,
  and show me the record could not have drifted.* This joins those three about ONE file, on a
  page that can be printed and filed beside the result. It exits on the verdict, so a quality
  gate can call it.

  A **derived view and nothing more** — every fact is read from the artifact's own pin and the
  run history, and no field exists that `show` and `verify` cannot also produce. **The limits
  are printed on the page**, not left in a manual: what it cannot tell you is not incidental,
  and a quality document that overstates is worse than none because it is the one that gets
  cited.

* **`show` now names the runprov that wrote each run**, completing U-01. The record gained the
  field; no view showed it, so only a reader who already suspected something would find it.
  This also required the `tool` block to travel into the history, which is a whitelist
  projection — a field not named there never reaches `show` or `log`, and "which runs were
  made by which version" is a question about the project over time.

* **`runprov check` — the checker this README promised and this package did not ship (T-27,
  ADR-0011).** It reads source, so it answers the case `watch.py` states it can never see: a
  script that never imports `runprov`, whose code therefore never runs. Exit 1 on a finding so
  it can gate a build, and exit 1 on a file it could not parse, because that file was not
  checked. It never imports or executes your code, so it works on a pipeline that has never
  heard of runprov.

  **Three rules, each forced by a measurement on real pipelines rather than chosen.** Scope is
  derived (without excluding this package, the first prototype flagged seven of runprov's own
  modules). The subject is an **entry point**, found from `if __name__ == "__main__"` rather
  than a path convention — 59 flagged files became 30, because a library function that opens a
  file is called *by* analysis code and is not analysis code. And reaching runprov is resolved
  **transitively** through the project's own modules: 30 became **2**, because a platform
  adopts a library by wrapping it — one real repository has 3 files importing runprov and 96
  reaching it through a single internal `provenance.py`.

### Fixed

* **`observation.steps` never reported `declared+observed`, the value it was introduced for
  (T-26).** It was assigned the literal `"declared"` inside `_add_step` and nothing else ever
  wrote it, so a run with one `@run.step` and five observed calls summarised as `"declared"` —
  and a run with observed calls and no decorated ones reported `"none"`, saying nothing was
  seen inside a script that was watched from start to finish. Nothing was lost, because
  `observed` and `auto_mode` both held the truth; what was wrong is that the one field meant
  to carry the declared-versus-observed distinction was the one field that did not.

  Found by smoke-testing the **published** 0.2.0 wheel, not by the suite. The value is now
  **derived at seal time** from `bool(record["steps"])` and `bool(record["observed"])` rather
  than assigned by whichever code path happened to run, and the enum gains the fourth value
  ADR-0010 never named: `none` | `declared` | `observed` | `declared+observed`.

### Added

* **Every record now names the runprov that wrote it, and says whether that name identifies
  the code (U-01).** A new top-level `tool` block, present with nothing configured:

  ```json
  "tool": {"name": "runprov", "version": "0.2.0", "source": "index", "identifies_code": true}
  ```

  **The package was failing its own thesis, and a consumer found it rather than a reviewer.**
  ~1 000 records said `runprov: 0.1.0` — one string covering every commit the package had —
  so an artifact could not say what produced it. Measured while fixing it, and worse than
  reported: that much appeared only because they had set `tracked_packages=("runprov",)`.
  `packages` is `()` by default, so the ordinary record did not name this package at all.

  `source` is derived from **PEP 610**: no `direct_url.json` means an index install, and a
  PyPI filename is never reused, so name + version is exact; `vcs_info.commit_id` gives the
  commit for a git install; anything else is `local` and identifies nothing. A live checkout
  is asked of git directly and **wins over the metadata**, which goes stale — this
  repository's own `direct_url.json` still names a drive mount that no longer exists. A dirty
  checkout records its commit and `identifies_code: false`, because the files that ran match
  no commit that exists.

  Adding a field needs no schema bump; the format promise already says so.

## [0.2.0] — 2026-09-15

### Added

* **`progress` — the run narrates itself, configured once instead of in every script.** Each
  registered read and each artifact written, with elapsed time, a path relative to the project
  root, and the same short digest the pin carries:

  ```
  [00:00] read  data/m1.tsv  1541e29a8301ba21
  [00:01] wrote out.tsv      c533232884b32c60
  ```

  It answers both questions a long run is asked — *what has it done* and *is it still going* —
  from events runprov already observes, so no script configures anything.

  **On when stderr is a terminal, off otherwise**, because a pipe, a file or a job runner's
  log has nobody watching and the lines are somebody else's noise. `configure(progress="on")`
  and `"off"` force it, `RUNPROV_QUIET` silences it like every other routine message, and it
  never touches stdout — that channel belongs to the caller's data. Capped at 200 lines per
  run, and it says once when the cap bites.

* **A heartbeat, for the silence between events.** After `configure(heartbeat=…)` seconds
  with nothing happening, a narrated run says it is still there and names what it last did:

  ```
  [00:02] still running — last: read data/m1.tsv
  ```

  **Silence, not a metronome:** every registered read, write or step resets it, so a run
  producing events steadily never beats at all. `heartbeat=0` disables it and builds no
  thread; the count reaches the record as `observation.heartbeats`.

  The thread is a daemon *and* stopped explicitly — a non-daemon thread keeps a finished
  process alive, a daemon one killed at shutdown can raise from inside a module being torn
  down. It is stopped at the top of `__exit__`, **before** the record is assembled: signals
  reach the main thread only, so on a `SIGTERM` it would otherwise go on printing "still
  running" while the run unwound. stderr is now serialised by a lock, re-created after
  `os.fork()` — a child inheriting a lock held by a thread that no longer exists deadlocks on
  its first message.

* **Automatic observation is bounded, which is what makes it safe as a default.** Measured on
  call-bound code against `auto_steps="off"`: `census` **6.4×**, `arguments` **21×**, and
  unbounded, because every call in the process pays for the callback whether or not it is in
  scope. The observer now turns itself off after **50 000 calls** and records
  `observation.auto_stopped_after_calls`. A run of 1 040 000 calls pays 268 ms once and then
  runs at full speed, where the uncapped cost extrapolates to about six seconds.

* **`@run.step` — function-level provenance (T-25, ADR-0010).** A digest says a *file*
  changed; this says an *argument* changed, which is the difference inside a script that
  `verify` cannot see because `verify`'s subject is the artifact. Records the digests of what
  a decorated function received and returned, including calls that raised.

  **Declared, not observed, and that is the design.** noWorkflow captures more by
  instrumenting the abstract syntax tree, at the cost of changing the program it observes;
  this package has a test section headed *provenance must not change the program it observes*
  and states that trade in `WHY.md`. The decorator is the same argument as `run.input()`: it
  is in the code, so a reviewer sees it in the diff and it cannot be bypassed by launching
  differently.

* **A digest rule for Python values that refuses rather than guesses.** Type-tagged canonical
  forms for scalars and containers of them — `json.dumps` renders `True`, `1` and `1.0`
  identically and would call a changed argument unchanged — `__runprov_digest__` for anything
  that offers it, and `UNDIGESTIBLE:<type>` for everything else. **Never a `repr`**, which is
  unstable across runs and would be recorded as though it were not; **never a pickle**, which
  is irreproducible and would put executable bytes inside a provenance record.

* **An `observation` block in every record.** Names what the run was ABLE to observe, present
  whether or not the feature is used. Without it a record with no steps cannot be told apart
  from a record made where steps could not be observed, and a reader comparing two runs on two
  interpreters concludes "nothing changed inside the script" when the truth is "nothing was
  looked at" — this package's own defect class, arriving through the feature meant to catch
  it. `auto_available` is the field that carries that distinction; `packages_recorded` does
  the same for `"packages": {}`, which until now could not be told from nobody asking.

* **Steps are capped at 1000 per run, and the cap says so.** `observation.steps_truncated`
  counts what was dropped. A truncated record that does not announce the truncation is the
  same defect one level down.

* **Automatic call observation on Python 3.12+ (ADR-0010 stage two).** `sys.monitoring`
  counts calls into the project's own code, with no decorator and no opt-in: on an
  interpreter that can do it the default is `census`, below it the default is `off`, and
  `observation.auto_mode` says which — the capability decides and the record states it.

  **Scope, not a cap, is what makes it usable.** Measured: reading 500 lines of TSV with the
  standard library produces **1 505 Python calls, 1 504 of them inside `csv.py`**. A cap of a
  thousand fills on those and stops before recording one function the author wrote. Filtering
  to code under the project root gives **4**, all theirs. Compiler-generated frames —
  `<genexpr>`, `<lambda>` — are excluded by a property rather than a list of names.

  **`configure(auto_steps="arguments")`** additionally digests the distinct argument sets each
  function saw: four hundred calls with two distinct inputs record two signatures, so *"did
  this function see the same inputs as last time?"* is a comparison of two small sets. It
  costs a frame read per call, which is why it is asked for rather than assumed.

  An observed entry is a **count**, a declared one a **digest** — structurally different,
  because "the interpreter noticed this" and "the author said this matters" are different
  claims and the difference belongs in the data. A refused tool slot (`coverage` holds one) is
  recorded as `auto_refused`, never as an empty record.

### Tooling

* **`ruff` 0.16.2 → 0.16.6, `mypy` 2.3.0 → 2.3.1, `build` 1.5.0 → 1.6.0.** Applied by hand
  across all seven pin sites rather than by merging Dependabot's pull requests, which edit
  `pyproject.toml` alone: Dependabot does not read workflow `run:` lines, and the
  `.pre-commit-config.yaml` pin is a `rev:` it cannot match either. Nothing new was reported
  by either tool — `ruff check`, `ruff format --check` and `mypy --strict` all clean at the
  new versions.

Nothing else yet. `release_check` refuses a `v*` tag while this heading says `[Unreleased]`, so
dating it is part of cutting a release rather than something to remember separately.

## [0.1.0] — 2026-09-11

The first published release. Everything below is what it contains.

The release path was rehearsed end to end against TestPyPI before this tag existed
(run `34598547070`): built, tested on Python 3.10–3.13, published by Trusted Publishing,
then installed into a clean environment from the index and exercised — `verify` returning
`OK`, then `STALE` naming the input that changed. That rehearsal found and fixed a missing
coverage exemption that would have failed this very tag at 99.72% and published nothing.

### The three properties it exists for

* **Registration is the ergonomic path.** `run.input(p)` returns the path, so the natural
  way to open a file is the recorded way and a skipped read is a visible omission.
* **The pin lives in the artifact**, not only in a sidecar.
* **The pin is deterministic** — no timestamp, no run id, so two identical runs over
  identical inputs do not report every artifact as changed.

### Added

- `Run`, `Project`/`configure`, `describe`, `sha256`, `content_digest`, and an append-only
  JSONL history with `flock` (and a `msvcrt` path on Windows).
- `python -m runprov log | lineage | verify`, and a `runprov` console script — `uvx runprov`
  and `pipx run runprov` resolve the second and cannot reach the first.
- **`show`** — the notebook the history already contained. `show` with no argument is the
  PROJECT page: every script, the inputs it expects (with a digest per distinct version it
  has read), the outputs it writes, its parameter and note keys, and an index of every
  artifact on record with the run that produced it. `show <target>` is one page per run,
  where the target may be a script name, a `run_uid` prefix, a `run_id` or an artifact path.
  Text or `--format yaml`. **It writes nothing** — a reader over `runs.jsonl`, asserted by a
  test that compares every byte on disk before and after.
- **`runprov exec -- <command>`** — a subprocess recorded as a run, for pipelines driven
  from a Makefile, a Snakefile or a shell script where there is no Python to hold a
  `run.tool()` call. Records the resolved tool and its version, the argv, declared inputs
  and outputs (hashed), and the exit code; **returns the command's own exit code** so it
  composes without changing what failure means. A non-zero exit is recorded as a failed run,
  and a missing program is recorded rather than raised. `--capture` tees the command's
  output at file-descriptor level.
- **`run.tool(name)` and `run.code(path)`** — the work that is not Python. `tool()` records
  which binary resolved, its `sha256`, and the version it reports (stdout *or* stderr, since
  `samtools --version` uses the latter and exits non-zero); it is bounded by a timeout,
  never raises, and records `found: false` rather than omitting an absent tool. `code()`
  registers an R script, shell wrapper or Snakefile that `sys.modules` can never see, and
  hashes it into the SAME code digest as the Python — so "did any code change" is one
  comparison across languages. The history line carries `tools` as `name → version`.
- **Every run hashes the project's own modules that it imported.** `git_commit` identifies
  the code only when the tree is clean and `script_sha256` pins the entry point alone, so a
  run whose result changed because a helper module changed had no trace of it. Measured:
  editing `src/utils/stats.py` moves the imported-code digest while `script_sha256` stays
  put. Read at exit so lazy imports count; scoped under the project root, with virtualenvs
  and build trees inside the root excluded. The history line carries one digest and a count
  (the per-file list is in the sidecar, since the history is appended forever);
  `hash_imported_code=False` turns it off and `imported_code_max` caps it.
- **A documented `note()` convention** for the questions a digest cannot answer. A digest
  says an artifact changed; it cannot say a column appeared, and runprov will not open your
  files to find out. `run.note("columns", list(df.columns))` makes "when did that column
  arrive" a dated answer from `runprov show <script>`. Keys worth standardising — `columns`,
  `n_rows`, `dtypes`, `model`/`temperature`/`prompt_sha256`, `tool_version` — are listed in
  the README, and `examples/summarise.py` now records its own schema.
- **`Project(sidecar_per_run=True)`** — a sidecar per run instead of one the next run
  overwrites: `summary.prov.json` becomes `summary.<utc>.<run_uid8>.prov.json`. Sortable by
  name because the time comes first, unique because the run_uid follows, and the stamp goes
  before the WHOLE compound suffix so `*.prov.json` still matches — inserting before `.json`
  alone silently breaks that glob. Default off, so a caller who names a path still gets it.
  It also makes `show --stale` answerable for older runs.
- **`show --stale` / `--rehash`** — a staleness column on the artifact index, answering
  "do I need to run this again" in one page. Computed from the HISTORY rather than the
  in-artifact pin, so it works for binaries that cannot hold one. `current` / `STALE` (an
  input moved) / `MODIFIED` (the artifact itself changed) / `GONE` / `?`. Off by default;
  `--stale` is one `stat` per input and reads no input bytes, taking the sizes and mtimes
  from the producing run's sidecar and reporting `?` when that sidecar is absent or has
  been overwritten by a later run.
- **`verify`** — re-derives every input a pin names and compares. Until it existed,
  invalidation was a property of the format and not of the product: everything needed was
  in the artifact and nothing read it back. Reads the artifact and nothing else — no
  history, no sidecar, no `configure()`. Transitive through inherited pins, measured on a
  two-step chain: changing the root reports **2 stale artifacts**, and `via` names the step
  whose claim failed rather than the artifact's own. `GONE` is counted apart from `STALE`
  (a stale artifact is rebuilt; a missing input is found), and zero pins found is a
  **non-zero exit** rather than a green check over nothing. The pin-digest precedence is
  one function shared with `header()`, so the checker cannot disagree with what wrote it.
- `log --format yaml`, and `runprov.to_yaml()` for a per-run manifest, both from one
  renderer and **without pyyaml**.
- **Terminal capture** (`terminal_log`), tee-never-divert, at file-descriptor level so a
  subprocess's output is seen; falls back to Python level and says so in the record.
- **Environment snapshots**, content-addressed as `env-<sha16>.txt`, plus `conda-meta`
  packages, environment-manager detection with its evidence, and lock files hashed and
  archived.
- **Failure recording.** `with Run(..., provenance=PROV)` records `status: "failed"` with
  the exception type, message and traceback tail, and every registered-but-unproduced output
  as `MISSING`.
- **First-run warning noise.** "Not a git repository" and "this repository's `git status`
  failed" printed the same four-line alarm. The first is how many people work and is true
  of every run they will ever make — repeating an alarm for a condition the reader cannot
  act on is the permanently-red check this package refuses elsewhere. It is now one note,
  once per process; a repository whose git actually failed stays loud on every run. The
  dirty-file list is capped at 10 with the remainder counted. **No record changes.**
- **Nothing is tracked until the project asks.** `tracked_packages` defaulted to this
  project's own stack, so a run touching none of it recorded
  `{"numpy": null, "pandas": null, "scipy": null, "sklearn": null}` on every history line,
  forever. Every null was truthful and nobody had asked — a field populated by assumption
  rather than observation, which is the failure the package exists to replace. There is no
  domain-neutral list; the universal facts (interpreter, platform, environment manager,
  lock files) were never in it and are still unconditional. `configure(tracked_packages=…)`
  is one line, and `run.module(mod)` is the sharper tool for what this is usually reached
  for.
- **`verify` no longer mistakes documentation for an artifact.** The anchor was matched
  anywhere in the first 64 KiB, so a bare `runprov verify` in a project with a virtualenv
  reported this package's own `verify.py` and `run.py`, their `.pyc` files, and the wheel
  METADATA — and METADATA embeds the README's *example* pin, so it invented a `GONE` for
  `data/labels.tsv`, a path that exists only in prose. A pinned artifact declares itself at
  the top; a file that merely mentions the format does not. Build, VCS and virtualenv
  directories are no longer walked, and the count of files skipped is **reported** rather
  than silently applied. Measured on one demo project: 898 files and 5 false findings →
  18 files, 1 artifact, 1 OK.
- **`examples/format_compatibility.py`** — writes an artifact in each of 60 formats through
  runprov and reads it back with that format's real library, reporting pin placement, parse,
  hash and digest stability. Skips (loudly) any format whose library is absent, so it is not
  in the test suite. Measured with every optional library installed: **60 round-tripped,
  0 failed, 0 skipped**. Without them it says so rather than passing quietly — on a bare
  install it reports `18 format(s) round-tripped, 0 failed, 42 skipped for a missing
  library`. Including Pickle, joblib,
  cloudpickle, Parquet, Feather, HDF5, AnnData `.h5ad`, Zarr, NetCDF, `.xlsx`, BAM, CRAM,
  bgzipped VCF, R `.rds`, ONNX, safetensors, PyTorch `.pt`, `.npy`, `.npz`, `.mat`, PNG, TIFF, gzip and
  SQLite. It also
  documents two honest limits: gzip is byte-unstable but content-stable (which is what
  `content_digest` is for), and SciPy `.mat` plus CRAM move on every run — `.mat` writes
  `Created on: <date>` into its header, and CRAM differs across two writes of identical
  records with an identical reference path.
- **A complete, runnable example.** `examples/summarise.py` is standard-library only and
  is executed by the suite, so it cannot quietly stop working — the README had **zero**
  whole scripts in 41 KB, every one a fragment with undefined names.
- **`runprov --version`.** It previously exited 2 with "the following arguments are
  required: cmd", which is the first thing a bug report asks for.
- **The quickstart no longer configures the CLI into failure.** It set
  `run_log=<root>/reports/runs.jsonl`, which is precisely what makes a bare
  `runprov log` report that nothing has been recorded; the default
  `<root>/provenance/runs.jsonl` is where the CLI looks.
- `CODE_OF_CONDUCT.md`, issue and pull-request templates.
- **Constructing a `Run` no longer imports the packages it tracks.** `_versions` did
  `__import__(mod).__version__`, so building a provenance object imported numpy, pandas,
  scipy and sklearn whether or not the script used them — and numpy/MKL fix their
  thread-pool configuration at import time, so the run was measurably different because it
  was traced. Versions are now read from `sys.modules` (what the script actually holds)
  then from distribution metadata, via `packages_distributions()` so `sklearn` still
  resolves through `scikit-learn`. Measured on one `Run()` with all four installed and none
  imported: **RSS +135 MB → +3 MB**, and the recorded versions are identical. A tracked
  package that is neither imported nor installed now records `None` rather than being
  imported to find out.
- **A symlinked directory inside the root pins as repository data, not as `<external>/`.**
  `_pin_name` resolved every link, so `data/ -> /mnt/bigdisk/data` — the standard layout,
  and every Nextflow/Snakemake work directory, which stages inputs as symlinks — announced
  real repository data as foreign, and `verify` then called it `UNVERIFIABLE` because
  `<external>/` is deliberately not a path. Those inputs were unpinnable *and* uncheckable.
  The spelled form is tried first and is also the more stable one: `/mnt/bigdisk/…` is this
  machine's mount layout, `data/…` is what the repository looks like everywhere. `resolve()`
  is kept as the second attempt, for a root reached through a link (macOS `/tmp`, cluster
  homes); a path containing `..` skips the first attempt, since `link/../x` normalises to
  the parent of the link and means the parent of its target. **This changes pin text for
  symlinked layouts**, which is why it lands before the first release rather than after.
- **A symlink loop no longer kills the run describing it.** `resolve()` raises
  `RuntimeError` on a loop, which is not an `OSError` and was caught by nothing: it escaped
  `_pin_name`, escaped `header()`, and took the run with it. Now pinned as external, which
  is what "we could not place this under the root" means.
- **`content_digest` blocks are bounded by bytes, not only by line count.** "Streamed" was
  true only of files whose *lines* are short, so the shape that defeated it was not a big
  file but a file with few big lines — an unwrapped FASTA, a minified JSON, a one-line
  dump. Peak RSS for one call: **607 MB → 43 MB** on 8,192 contigs of ~30 kb (246 MB file);
  unchanged on ordinary short-line text. Verified across 26 file shapes that **no digest
  moves** — a moved digest would re-pin every artifact at once. A single line longer than
  the block is still read whole, which is stated rather than implied.
- **Termination recording.** SIGTERM and SIGHUP raise `Terminated` (a `BaseException`, so a
  broad `except Exception:` cannot swallow one) and take the same path — so SLURM's time
  limit, `scancel` and `docker stop` leave a record instead of nothing. Verified against a
  real signalled process. Never replaces a handler the caller installed, and does not arm
  outside the main thread; the record states which, per signal. **SIGKILL and SIGSTOP
  cannot be caught by any program** and still leave nothing, which is stated rather than
  worked around.
- **`open_output` refuses formats a `#` pin would corrupt** (`PIN_UNSAFE`). Newick is why:
  a pinned tree *parses*, and Biopython 1.85 read a 3-taxon tree back with **6 terminals**,
  three of them harvested from the pin's own prose. FASTQ, FASTA, VCF, SAM and the binary
  formats are refused for reasons recorded per suffix — VCF and SAM reject the pin **even
  with the format's own marker**. `output()` remains the way to record an artifact that
  cannot hold a pin. **`.svg`, `.xml`, `.html`, `.json`, `.jsonl`, `.geojson`, `.ipynb`
  and `.tex` were added after instrumenting a real matplotlib script**: they are TEXT,
  so `open_output` wrote them happily and the damage only appeared when a parser
  touched it (`ET.parse` at line 1 column 1; `json.loads` at char 0). `.json` had been
  in the suite's list of formats a pin CAN go into, so a passing test was holding the
  corruption in place.
- **In-band pinning is an ALLOWLIST.** It was a denylist, so a format nobody had thought of
  got a `#` written into it — and three rounds of review each found another: Newick, then
  SVG and JSON, then pickle. Each fix added a row and left the default intact. Now only
  suffixes known to take a `#` comment are pinned in-band and everything else gets a
  sidecar, so an unrecognised format gets the safe outcome. `.py`/`.sh` are excluded on
  purpose: a pin above a shebang stops the file being executable. `.sql` and `.tex` pin
  in-band when the caller names their real marker (`-- `, `% `).
- **A sidecar pin for every format that cannot hold one in-band.** `open_output` no longer
  refuses a text format: it writes the artifact byte-exact and puts the pin in
  `<artifact>.prov.txt`, registered and hashed. Verified with the real tools — `samtools
  faidx` indexes the FASTA, Biopython reads it, `pd.read_json(lines=True)` sees 2 rows not
  3. `run.pin_sidecar(p)` does the same for a file another library wrote (a figure, a BAM).
  Two measured opt-ins: `comment="; "` for FASTA (Biopython reads it, `samtools faidx`
  rejects it — stated on stderr as the trade is made) and `run.output_json()`, which embeds
  the pin as a top-level key. **JSONL gets no opt-in**: a leading provenance line makes
  pandas read 3 rows for a 2-row file, which is the Newick failure again.

### Fixed for long histories

- **Reading the history streamed instead of slurped.** `_load` did
  `read_text().splitlines()` — the whole file as one string *and* a list of every line,
  before one record was parsed. Measured on a 100,000-run, 91 MB history: **488 MB → 392 MB**
  just from streaming the read.
- **`log` streams too, in every format.** Each record is written as it passes and dropped;
  `--limit N` keeps a deque of N and nothing else. Measured on the 91 MB history:
  **1.2 s, 24 MB**, the same at any length. The YAML banner moved to the command so it is
  emitted once rather than per record. `lineage` still materialises, because a graph
  joining outputs to inputs across the whole history has nothing to stream past.
- **`show` no longer materialises the history at all.** It consumes a stream and counts as
  it goes, so the project page costs **1.6 s and 33 MB** on that same 91 MB history instead
  of holding 392 MB. `--stale` takes a second pass over the file rather than a second copy
  in memory. Guarded by ratio tests: 4x the runs must not cost 4x the memory.

### Tested

- **NFS / Lustre.** The degraded path is tested unconditionally by forcing `flock` to raise
  `ENOLCK`: every record lands, the downgrade is announced, and a torn line costs one record
  rather than the file. The REAL test is opt-in and pointed at your mount with
  `RUNPROV_NETWORK_FS_DIR`, appending from 8 separate processes; a second one reports
  whether `flock` works there at all. Skipped by name when the variable is unset.
- **Performance regressions, as ratios rather than thresholds.** History append does not
  slow as the file grows; `project_view` is linear in run count; `read_pins` does not read
  past `SCAN_BYTES`; `content_digest` peak memory is flat against both line count and line
  length; `Run()` construction does not scale with the history. An absolute number is a test
  of the machine that set it — this suite learned that when `peak < size / 4` passed locally
  and failed in CI by 2%.

### Fixed, with what each was measured to be

- **A filename could forge a pin entry.** A crafted name containing a newline wrote an extra
  line into the `# provenance` block embedded in an artifact. Control characters, lone
  surrogates and undecodable bytes are escaped; `café` is left alone.
- **An undecodable filename killed the caller's write** — `UnicodeEncodeError` from inside
  provenance capture, so the artifact was never created.
- **Two terminal captures stopped out of order destroyed the process's stdout.** File
  descriptors 1 and 2 are process-global; restoring them in the wrong order reinstalled a
  pipe whose reader had gone, and every later write in the process vanished.
- **A `chdir` mid-run recorded a digest its own path did not name** — the record named a
  file that did not exist and carried the hash of a different one.
- **An input replaced after registration was undetectable**, so a run could pin `sha256:
  abc…` and finish beside a file that no longer had those bytes.
- **`.xlsx`, `.zip` and `.tar` rebuilt from unchanged data hashed differently every time.**
  Measured across fourteen formats: csv, tsv, txt, json, parquet, feather, pickle, npy,
  npz, sqlite and gz — eleven — were already stable; the three archives were not. Detection is by content,
  so `.docx`, `.odt`, `.whl` and `.npz` are covered too.
- **`lineage` lost every edge crossing the v1/v2 schema boundary**, reporting a real
  producer as "produced by no recorded run". Tested against records generated by the v1 code
  itself.
- **A `numpy.int64` was recorded as the string `"6"`.** It subclasses neither `int` nor
  `bool`; `numpy.float64` survived because it subclasses `float`.
- **A `Run` built and never entered kept capturing for the life of the process**, with every
  line the program printed afterwards accumulating in its log.
- **The published artifact was the one nothing verified.** The release workflow built with a
  bare `python -m build`; the full check ran only on pushes to `main`, never on a tag.
- The pin used the platform path separator (found by Windows CI); a diagnostic could kill
  the run it described; a corrupt gzip escaped `content_digest`; and a `.gz` rewritten from
  identical bytes never hashed the same twice.

### The defaults follow one rule, and it is written down

- **`Project`'s docstring now states the rule the defaults follow: record everything
  observed, guess nothing.** A review read `hash_imported_code=True` against
  `DEFAULT_TRACKED=()` as a contradiction — one doing work nobody asked for while the other
  argued "record nothing until asked". The axis is not more against less, it is OBSERVED
  against GUESSED: the modules that were imported are a fact about the run, and a package
  list is a guess about somebody's domain. The old `tracked_packages` default recorded
  `{"numpy": null, "pandas": null, …}` on every line of every history — four truthful
  answers to a question nobody posed.
- **The cost the review measured was not where it said.** It reported `hash_imported_code`
  at a 4.9x exit cost and read that as the price of hashing. Measured on 86 modules with 40
  under the root: the walk alone **17.97 ms**, hashing all 41 files **0.43 ms**. 96% of it
  was asking the filesystem at every exit whether each stdlib and site-packages module lives
  under the project root — a question whose answer cannot change for a module already
  imported.
- Two repairs: the verdict is **memoised** per `(root, __file__)`, and `os.path.realpath` +
  `startswith` replaces `Path.resolve()` + `relative_to`, because `relative_to` signals
  "not under the root" by RAISING and that is the common case (~150 exceptions built and
  thrown to compute ~150 no's). End to end: **55.3 ms → 12.2 ms** for a one-run process, and
  **1.6 ms** for every run after the first.
- **`runprov exec` follows `sidecar_per_run` instead of contradicting it.** It hardcoded
  `{name}_{run_id}.json` — per-run naming reached by a second route — while the library
  default overwrites. Two entry points, the same decision, opposite answers, and a project
  that had chosen one got the other depending on which door it came through.

### An unrequested file is announced, and the fourteen methods have families

- **`open_output` created a second file and said nothing.** Where the format cannot hold a
  comment — JSON, FASTA, JSONL, Newick, SVG and 18 others — the pin goes BESIDE the artifact
  as `<name>.prov.txt`, which is correct and was silent: a caller who wrote one `.json`
  found two files in their results directory. The surprise arrives twice, because the
  sidecar is also what `verify` reports as the pinned artifact. It now says which file was
  created, that `verify` will name it, and — for JSON — that `output_json()` keeps it to one
  file. A NOTE, not a warning: nothing is wrong, and it is the extra FILE that has to be
  visible. The in-band TRADE a few lines away already announced itself; the larger of the
  two surprises did not.
- **`Run`'s docstring now groups its fourteen methods into REGISTER / WRITE / ANNOTATE /
  FINISH.** They were listed alphabetically and nowhere else, so the rule for choosing among
  four ways of registering one artifact was invisible at the call site: `open_output` and
  `output_json` both write a JSON result correctly, produce provenance of different shapes,
  and only one of them can be checked from the artifact alone. The boundary that matters is
  the last one — `write()` is NOT in the WRITE family, because those write YOUR DATA and it
  writes THE RECORD. A test asserts every method has a line and that this boundary holds,
  since prose rots and a method added without one is a method with no stated family.

### A run that is killed outright is on record

Reported by the first real consumer: *anything runprov writes only at the end is lost by
every interrupted long job, and the artifacts on disk look identical to a successful run's.*

- **Measured before anything was built.** `SIGINT`, `SIGTERM` and `SIGHUP` were already
  covered — one history line each — because the signal handler raises and `__exit__` runs.
  `SIGKILL` was not: artifact on disk, **zero** history lines, no sidecar. So the gap was
  SIGKILL-class only: the OOM killer, `kill -9`, a power loss, a node failure. For an
  8-hour job the OOM killer is the likeliest ending there is.
- **A `runprov.start.v1` line is appended when the block is entered**, so the record of a
  run exists before the run can be killed. A start whose `run_uid` never gets a matching
  record is the finding, and it is permanent — the history is append-only. This is the
  "unknown denominator" the package criticises its predecessor for, closed for the one
  ending that runs no code.
- **`<history>/.incomplete/<run_uid>.json`** is written beside it and deleted at exit: an
  index of what is unfinished *now*, which the history cannot answer because it does not
  know what is alive. `show` is driven by the history and enriched by the markers, so the
  finding survives deleting the directory.
- **A marker is not a death certificate.** It exists for the whole of every run, so
  `RUNNING` is the ordinary state and not a finding; `INTERRUPTED` is; and a marker from
  another host reads `?` rather than being guessed at, since `os.kill(pid, 0)` there would
  answer about whichever local process holds that number.
- Every reader drops the `started` lines — `_load` and `_counted` for `show`/`lineage`, and
  `log` separately because it streams raw — so nothing counts a completed run twice. The
  YAML view declines them too: it is a narrative of completed runs.
- **The public surface is written down**, in `docs/public-surface.txt`, and a test holds the
  package to it. Reported from downstream: an upgrade broke a project, and a survey of this
  history for `feat!` and `BREAKING` found nothing — the three commits responsible were typed
  `refactor:`. Two withdrew ten names from `__all__`; the third renamed `Run.write_json` to
  `Run.output_json`, which `__all__` cannot see at all, because a promised class carries its
  methods. **A convention that records intent cannot see a breakage the author did not
  intend**, so the check is on the surface rather than on the commit message: removing or
  renaming anything forces an edit to that file, in the diff, where it can be noticed.
- **The CLI has one exit-code contract**: `0` checked and nothing wrong, `1` checked and
  something is wrong, `2` could not check or the invocation did not describe one. `1` used to
  mean "no match", "stale artifacts", "nothing was checked" and "no history file" in
  different commands, so a CI job could not tell a failing gate from a gate that never ran.
  `verify`'s no-pins case and every missing-history case move from `1` to `2`, and
  `log --script X` with no match moves from `0` to `1`, matching `show <target>`.
- **A run with no `provenance=` writes neither — and no marker either.** That shape records
  nothing by design, and a start line there would mean constructing a `Run` created a
  history file. The marker had no such guard: an unarmed run created `<history>/.incomplete/`
  and wrote into it, so a REPL experiment left a directory behind and, killed, left a
  permanent marker that made one `runprov show` print "1 run(s) STARTED with no ending
  recorded" directly above "Nothing has been recorded here yet". The marker directory indexes
  RECORDED runs that have no ending yet; a run with no record has no ending to be missing.
- **An input registered after the pin was rendered is now REFUSED.** The pin lives in the
  artifact's first bytes and cannot grow a line, so a later registration leaves the artifact
  understating what it was made from while its own `runprov verify` reads OK for ever — and
  the person holding only that artifact has no way to learn otherwise. Recording it is all
  that is possible afterwards; refusing is the only thing that prevents it. The refusal is
  recorded as `refused_late_inputs` BEFORE it is raised, so catching the error does not erase
  it. `Project(allow_late_inputs=True)` restores the warning for the one shape this forbids:
  an input whose path is not knowable until something already-open has been read.
- **A pin written under `allow_late_inputs` declares its own scope**, as a `pin_covers` field
  in the artifact's own bytes. That is the only thing that reaches someone holding just the
  artifact — no history, no sidecar — and it works at any file size because it is written
  when the pin is rendered rather than appended afterwards. `verify` notes it per artifact and
  counts it on the summary line, without failing: the inputs the pin does list are verified.
  Default projects are unchanged byte for byte.
- **`verify` reads any `name : value` field in a pin**, not the three it was told about. The
  reader's whole job is to read what another version wrote, and a closed list made a field the
  writer added invisible.
- **An input registered after the pin was rendered is now IN THE RECORD**, as
  `inputs_not_in_pin`, in the sidecar and the history and omitted when empty. It used to
  print a stderr warning and record nothing, so the sidecar listed N inputs, the artifact's
  pin listed M < N, and no field anywhere marked the divergence — which is the opposite of
  the rule `unregistered_reads` follows for the same class of problem. The warning also
  claimed "nothing downstream can detect it"; `show --stale` detects it and always did, and
  the warning now says which command can and which cannot.
- **A checkpoint no longer claims the run succeeded.** `run.write(PROV)` inside the block is
  the only way to get inputs, outputs and notes onto disk before a SIGKILL — `__exit__` is
  where they are persisted and SIGKILL never reaches it — so the README recommends the call.
  It used to leave `"status": "ok"` and a `finished_utc`: measured, a job checkpointed at
  hour 7 and then killed had a sidecar claiming success sitting beside the artifact, while
  the history said it never ended. A checkpoint now records `"status": "running"` and
  `"finished_utc": null`, and the ending corrects it to `ok` or `failed`.
- Sealing the record moved from `write()` to `_finish`, because one exit branch writes no
  file at all — when the caller has already written the constructor's path themselves — and
  a status stamped inside `write()` was never stamped there. Sealing is an act of ENDING a
  run, not of writing a file.
- **The README states what a SIGKILL does NOT recover**: everything registered during the
  run, unless it was checkpointed. Plus two smaller limits — liveness is same-host only and
  pids get reused, and a kill in the microseconds before the first line records nothing.

### You can see the lines a reader skipped

- **`log --unreadable`** prints the lines that will not parse, with their line numbers, and
  stops. The count was already there — `3 unreadable line(s) skipped` — and was actionable
  only as a number: it says something is wrong in a file that may hold 100,000 lines, and
  nothing about where. Control characters are escaped, because the reason a line will not
  parse is often that something wrote bytes into it and printing those raw hands the
  terminal whatever corrupted the file. Bounded at 200 characters, with what was cut stated.
- **It reads, and there is no repair command.** JSONL loses the bad line and counts it,
  which is the whole reason for the format, so damage costs exactly the damaged lines. A
  command that rewrote `runs.jsonl` would contradict the claim the package is built on and
  add a new way to lose data. The corruptible file is the YAML view, and regenerating it
  from the record of truth is already the heal story.
- **Exit 0 even when it finds something.** `log` already returns 1 for "no history at that
  path", and a second meaning on that code is a decision of its own, not a side effect of
  this one.
- Refuses `--limit`, `--script`, `--run-id`, `--failed` and `--format yaml|jsonl` with exit
  2: those select and render RECORDS, and a line that will not parse has none.

### `__all__` is 17 names, down from 27

- **Five more withdrawn on 2026-08-20**, for a different reason from the first five. Those
  were mechanism, or documentation rendered into a message, or defaults `Project` already
  supplies. These are names **nobody was ever told to call**: `installed_packages`,
  `write_snapshot`, `Capture`, `MemorySink` and `git` each had ZERO references in README,
  GETTING-STARTED, WHY and every ADR — checked, not assumed — while the features they belong
  to are documented entirely as configuration and record fields (`Project(env_snapshot_dir=…)`,
  `terminal_log`, `sink=`).
- `git` in particular: 6 internal call sites, no documented caller, and a bare `git` in an
  importing namespace collides with GitPython's top-level module. Its contract is *swallow
  every exception, return None, 20s timeout* — provenance capture, not a general-purpose
  runner. ADR-0003 left this open because a module cannot decide a package promise;
  withdrawing it closes the question without touching a single call site.
- All ten withdrawn names still exist on their own modules: `runprov.project.git`,
  `runprov.terminal.Capture`, `runprov.sinks.MemorySink`, and so on. **Withdrawn, not
  deleted**, and a test pins that.

### Every module now declares its public surface

- **Eleven of twelve modules declared no `__all__`**, so 101 top-level names were importable
  but unpromised and would have been frozen BY USE rather than by decision at the first
  upload — the same defect `__all__` itself had one level up. The rule adopted, recorded as
  **ADR-0003**: a module's `__all__` **ratifies** the package's promise and never makes one.
  A name belongs in a module list if and only if `__init__.py` promises it, with exactly one
  other source of publicness — `[project.scripts]`, which binds `runprov.__main__:main`.
  `_report.py` declares nothing: the underscore in the module name is already the statement.
  A test asserts both directions, since a missing name and an invented one are different
  mistakes.
- **Five renames landed first**, because a name recorded in two surfaces is twice the work
  to change: `environment.render` → `_render_snapshot` and `verify.render` →
  `render_report` (two different functions sharing a word, and neither raised on the other's
  input — a `verify` report rendered as a plausible environment snapshot);
  `verify.ANCHOR` → `hashing.PIN_ANCHOR` (the one sentence identifying a pin, written as a
  literal in the writer and held as a separate constant in the reader); and the deletion of
  `show.SHORT` (a second spelling of `PIN_DIGEST_CHARS`, with a test that only asserted the
  two agreed) and `run.SERIALISATION_ERRORS` (dead — a promise about an `except` clause that
  no longer exists).

### One vocabulary for both checkers

- **`show`'s states are now `verify`'s states**, imported rather than restated: `current`
  became `OK` and `?` became `UNVERIFIABLE`. They were the same five ideas spelled two ways
  — plus a case split nobody chose, one lowercase word among four uppercase ones — so the
  two commands disagreed in print about artifacts they agreed about in fact. `verify` owns
  the four shared definitions, `show` imports them and adds `MODIFIED` (only the history
  holds the artifact's own digest), `verify` keeps `NO PIN` (only the bytes can be missing
  one). There is no second spelling left to drift.
- The artifact-index column is now DERIVED from the vocabulary rather than written as a
  number. It was a hand-written 9, which fitted `MODIFIED` and not `UNVERIFIABLE` — and
  since a `:<` field pads but never truncates, the long state did not merely misalign the
  column, it ran INTO the digest: `UNVERIFIABLEa4c3ed04a95a3da1`. Widening it to 12 by hand
  would have left the same defect, one character narrower; `STATE_COLUMN` is the longest
  state plus one, so the next state added widens the column with it.
- **`--format yaml`'s `state:` values change with it**, which is the one thing here a
  machine consumer would notice. Nothing has been published, so nothing is broken.
- Two docstring errors fixed in the same pass. `staleness` described `MODIFIED` as
  "(rehash only)" — it is reachable from the STAT path too, which the code four screens
  below has always done and which is now measured in the test suite.

### The two staleness checkers now compose into a gate

- **`show --stale --exit-code`.** The package shipped two commands that answer "is this
  result still good?", and **the one that finds more problems was the one that exits 0**.
  Measured on a throwaway project: with the input changed, `verify` said STALE and exited 1
  while `show --stale` said STALE and exited 0; with the input restored and the RESULT
  hand-edited, `verify` said `OK` and exited 0 while `show --rehash` said MODIFIED — and
  exited 0. And over a BAM, which cannot carry a pin, `verify` could say nothing at all.

  The considered fix was to merge them into one engine. It was designed, reviewed by five
  independent adversarial lenses, and **abandoned on the evidence**: a pin lists the run's
  INPUTS, so the artifact's own digest is not in it and cannot be — the pin lives inside the
  file it would describe. An engine merging the two could not close the tampering case,
  because the evidence `verify` reads does not contain the answer. The two commands share
  about 12 executable lines of ~400; the rest is genuinely different work.

  So the fix is composition, and the README now documents it as the gate:

      python -m runprov verify results/ && \
        python -m runprov show --stale --rehash --exit-code

  `?` does not fail the gate — it means the check could not be made, and failing on it would
  make any project with one directory input permanently red. Two shapes are refused with
  exit 2 so exit 1 keeps one meaning: no `--stale`/`--rehash` (nothing to gate on), and a
  `show <target>` argument (which already exits 1 for "nothing matched"). `verify`'s exit
  codes are unchanged, and the exit-code VOCABULARY question is a separate open decision.

### Fixed before it could gate

- **`show --rehash` called an artifact MODIFIED that it had never digested.** `_short`
  returns `-` for an entry with no digest — right to print, and it was being compared
  against. Today's digest is not `-`, so anything the run recorded as `kind: UNHASHABLE`
  (a FIFO, a socket, a device) came back MODIFIED once the path became readable. The line
  read `MODIFIED -  pipe.out  [UNHASHABLE]`: a definite finding, the absent digest and the
  reason it is absent, contradicting each other on one line. The same comparison ran on
  INPUTS, where it reported STALE. Both now report `?` with the reason, which is what
  `verify` has always said for the same condition. Harmless only for as long as `show`
  exits 0 — which is about to change.

### Named before anyone depended on it

Nothing here is a rename to a user, because there are no users yet. It is written down
because these were the last names to settle and the reasoning belongs with the release:

- `run.write_json()` is **`run.output_json()`**. It shared a verb with `write()`, which
  writes the provenance record rather than your data; `output`, `open_output` and
  `output_json` now all mean "your data" and `write` alone means "the record".
- `show.to_yaml()` is **`show.render_yaml()`**, so there is one obvious name and not two
  reachable functions with the same one.
- `--format timeline` is **`--format text`** on every subcommand, spelled the same way
  everywhere. `timeline` still works and renders the identical bytes; it is simply not
  advertised.
- `__all__` is **22 names, down from 27**. `VOLATILE`, `VOLATILE_JSON`, `PIN_UNSAFE`,
  `default_run_id` and `default_generation` left the public surface — the first three are
  mechanism, the last two are defaults `Project` already supplies. All five still exist on
  their own modules (`runprov.run.PIN_UNSAFE`, and so on); they are no longer promises.

### The record in somebody else's vocabulary

- **`runprov export`** emits **RO-Crate 1.1** (JSON-LD over schema.org — what Zenodo and
  WorkflowHub ingest) and **W3C PROV-JSON** (entities, activities, agents), over the **whole
  history** or over **one run from its sidecar alone**. The second scope is the case the
  in-band pin exists for: somebody holding a file and its sidecar, with no history to read.
- **It writes nothing this package owns.** `runs.jsonl`, the sidecars, the YAML twins and
  `transformation_log.yml` are untouched and remain the record of truth; a test asserts every
  byte in the project is identical before and after an export.
- **PROV-JSON rather than PROV-O in Turtle**, because those want an RDF library and this
  package has no dependencies. Both formats are plain JSON.
- **One limit, stated rather than glossed:** PROV's `wasDerivedFrom` here means "this output
  was produced by a run that read this input", not "this value came from that value". PROV
  allows the finer claim and this package cannot make it. Over-claiming in a standard
  vocabulary would be harder to catch than over-claiming in our own, because it would be
  well-formed. **ADR-0009.**

### Recording a script nobody changed

- **`runprov capture script.py`** runs an unmodified script — no `import runprov`, no
  `run.input`, nothing — and records every data file the interpreter saw it read or write.
  In-process via `runpy`, under the audit hook this package already installed and had been
  using only to print a warning. A file the run wrote is an **output** even if it also read
  it; the audit event has carried the mode all along (PEP 578 passes `(path, mode, flags)`)
  and this hook read only the first of the three.
- **It is a rung below `run.input()`, not a replacement,** and the README says so: an observed
  record lists what was opened, not what mattered, and nothing in it is pinned into an
  artifact. The records are the same format, so nothing is wasted at the migration.
- `runprov exec` remains the sibling for non-Python steps: a subprocess has its own
  interpreter and its own hooks, so it can record a command and never see inside it.
  **ADR-0008.**

### An artifact answers for itself

- **`verify` can now say "this file has not been edited since it was written."** It could
  only ever say the artifact's INPUTS were unchanged, and it printed that caveat every time
  it passed. A test existed whose premise was the gap — it appended a fabricated row, asserted
  a passing exit code, and called that *the trap*. **That test now asserts the opposite:
  same fixture, same tampering, `ALTERED` and exit 1.**
- **`ALTERED` is its own state, not a flavour of `STALE`,** because they are opposite
  repairs: a stale artifact is rebuilt, an altered one was edited by somebody and rebuilding
  it destroys the edit.
- **The artifact is published once, complete.** The body streams into a temporary file and is
  hashed as it goes; the pin's `body` field is patched there and one rename publishes it, so
  the file never exists carrying a digest that is wrong. ADR-0005's rule applied to the
  artifact. Measured against the obvious alternative — writing the body then copying it under
  a finished header — that would have cost **1.7×** on a 210 MB artifact (0.76 s against
  0.45 s) and bought nothing.
- **An artifact with no `body` digest is not a finding.** Everything written before this, and
  everything produced any other way, reports "cannot tell" — and the summary says **how many
  could be asked at all**, because `0 ALTERED` over files carrying no digest says nothing and
  reads exactly like `nothing was tampered with`.
- **Cost, stated:** an artifact does not exist at its final path until its handle is closed.
  A script that writes and re-reads an artifact *inside* the same `with` block will not find
  it; after the block, nothing changes. `_seal` publishes anything a caller left open, so
  forgetting `close()` costs the pin's accuracy at worst, never the file. **ADR-0006.**

### A gate other projects can adopt

- **`.pre-commit-hooks.yaml` and `action.yml`.** The exit-code contract has been right since
  the CLI gained it and unreachable without somebody remembering to type the command. Two
  pre-commit hooks and a one-line GitHub Action make a stale or altered result fail a build.
  Both pass the exit code through rather than collapsing it: 1 is a finding about the data,
  2 is "could not check", and they need different repairs.

### A record is written whole or not at all

- **Every provenance write is atomic.** The sidecar, its YAML twin, the in-flight marker, the
  pinned JSON artifact and the environment snapshot were each a plain `Path.write_text`, which
  truncates the destination and then fills it. Measured with `tools/torture.py`, tearing each
  write at 0%, 50% and 90%: **every site left a prefix on
  disk** — 1 345 of 2 691 bytes of a sidecar, 109 of 219 of a marker. (A later review found
  the census had reported "six of six" while enumerating only what one two-step pipeline
  reached: an eighth site, `archive_lockfiles`, spells its write `Path.write_bytes` and was
  invisible to both the guard and the harness. It is atomic now, and both instruments cover
  `write_bytes`. See ADR-0005's correction note.) Worse than a damaged new
  record, the crash destroyed the whole OLD one. They go through `runprov/_atomic.py` now —
  temp beside the destination, `fsync`, `os.replace`, `fsync` the directory — so a crash at any
  instant leaves either the previous record or the new one. **ADR-0005.** `sinks.py` was
  already correct and is unchanged.
- **The readers were already right about torn files**, and this is the number that says so:
  `verify`, `show`, `log`, `lineage` and `prune` were run over ~90 torn trees and 63
  byte-mutation cases — ~600 invocations — and every one stayed inside the exit-code contract
  with no traceback. Nothing was broken; what was missing was that a crash could take the
  record that was already there.
- **`verify` counts and reports write debris.** A crash between the temporary file and the
  rename leaves `.<name>.<uid>.runprov-tmp`. It is not read as an artifact, and it is not
  silently skipped either: it is the only visible trace that a run died mid-write.

### The Windows leg, run for the first time in three weeks

The hosted matrix had not run since 2026-08-12, a hundred commits earlier. When it came back
the Windows leg **aborted at 66% with exit 15 and no pytest summary**, and had been doing so
unreadably for as long as it had been failing. Three findings came out of it.

- **`os.kill(pid, 0)` IS NOT A LIVENESS CHECK ON WINDOWS, and `show` was using it as one.**
  `signal.CTRL_C_EVENT` is 0 and CPython special-cases it, so that call is
  `GenerateConsoleCtrlEvent(CTRL_C_EVENT, pid)` — **it sends a Ctrl-C to a console process
  group** and returns success. Two consequences, and the first is the serious one: `runprov
  show`, reading a marker left by a job that died last week, interrupted whatever live
  process now held that number. And since it never raised, every dead run was reported
  RUNNING — `INTERRUPTED`, the finding the whole page exists for, was unreachable on
  Windows. Measured on the runner: it raised for nothing, and it killed two rounds of the
  probe sent to measure it. `show` now asks `OpenProcess` + a zero-timeout wait, and signals
  no one. An unexpected error is reported `?` rather than guessed as RUNNING.
- **Every recorded path was spelled the platform's way.** Seven sites — `describe()` and the
  line that overwrote it, both terminal-log fields, the environment snapshot, the
  provenance path, the refused-late-inputs list. A record written on Windows said
  `data\a.tsv` where the same run on Linux said `data/a.tsv`, so `show --stale` keyed its
  answers `{'results\final.tsv': 'OK'}` for a reader asking about `results/final.tsv` and
  found nothing. The pin and the directory hash had each already made this choice, with
  their own note saying why; the record — which is mostly paths — had not. One rule now,
  `hashing._posix`, at the funnel, with an AST guard so the eighth site cannot be added
  quietly.
- **`run.open_output()` no longer translates line endings.** `csv` writes its own `\r\n`,
  and without `newline=""` Windows translated the `\n` of that pair as well: the README's
  own front-page block produced an artifact with a blank line after every row. It also means
  one script over one input now writes the same bytes, and therefore the same `sha256`, on
  every platform.

Four test guards named the wrong predicate. `hasattr(signal, "SIGTERM")` is true on Windows,
where `os.kill` is `TerminateProcess` — so the test that signals its own process **killed the
runner**, which is the exit 15 and the missing summary. `_RESOLVE_RAISES_ON_LOOP =
sys.version_info < (3, 13)` asked the version, two lines under a comment reading *"PROBED, NOT
ASKED"*. Both are probes now, along with four more: a POSIX shell, real file modes, directory
handles, and whether `link/..` traverses the link.

### Known and deliberate

- **Line endings are not content.** `content_digest` ignores a trailing newline and CRLF vs
  LF. Measured: making them significant moves 91.11% of artifacts in the project this came
  from. `sha256` is recorded beside it and preserves exact bytes.
- **A `Run` names one script.** A pipeline of five scripts is five runs, joined by the
  history and by `lineage`.
- **Records contain absolute paths and a hostname.** See `SECURITY.md`.

### Verified

774 tests, 100% statement *and* branch coverage.

**THE WHOLE MATRIX IS GREEN, run `33575026376`, 2026-09-02.** Seven jobs: `lint`, `build`,
ubuntu 3.10/3.11/3.12/3.13, macOS 3.12 and Windows 3.12. (The first ever green matrix was
`33561447357` the day before; these are the figures after the split-role review.)

| leg | passed | skipped |
|---|---|---|
| ubuntu 3.12 | 769 | 5 |
| macOS 3.12 | 768 | 6 |
| windows 3.12 | 722 | 50 |

Before this, macOS and Windows had run green **once**, on 2026-08-12 (run `31592997325`,
commit `faa47a54`), and a hundred commits landed in between: the matrix had not seen `show`,
`exec`, `verify`, the transformation-log sink, the 3.13 fix or anything since. When it came
back it was red on both, and the Windows leg could not say why — it aborted at 66% with exit
15 and no summary. See the entry above for what was behind that, and README, *What has
actually been run*.

Widening from one interpreter to four found two defects a 3.12-only gate could not, and both
are the same shape: a test asserting something true of the interpreter rather than of the
code.

- `show --format yaml`'s depth guard hands the remainder to `json.dumps`, which is itself
  recursive, so a 1,000-deep record rendered on 3.12 and raised `RecursionError` on 3.10 —
  the version `requires-python` names as the floor. A reader narrower than its writer.
- CPython 3.13 changed `Path.resolve()`: a symlink loop **returns the path unchanged** rather
  than raising `RuntimeError`. Four tests asserted that exception as their premise and failed
  on 3.13 while the package behaved correctly — the run survives and the path pins as
  external. The premise is now expressed once, in a form true on every version, and
  `run.py`'s `RuntimeError` guards stay: a relaxation on the newer version, not a removal on
  the older ones.

Windows 3.12 runs the same suite **minus 22 tests and without the coverage floor**, and the
distinction is the point: those 22 build a fixture Windows cannot build — a FIFO
(`os.mkfifo` does not exist), a symlink (blocked without Developer Mode or admin), or a file
`chmod(0o000)` genuinely makes unreadable — so they skip, their lines go unmeasured, and
100% stops being reachable there by construction. They are skipped by PROBE rather than by
platform name, which also fixes the reverse error: `chmod(0o000)` denies nothing to root
either, so those tests could not fail inside a root container and a `win32` check called
that a pass.

This section previously read "on Linux 3.10–3.13, macOS and Windows", which the Windows job
could not have supported: all 22 failed in setup. What is verified from Linux is that the
suite has no failures when those four constructs are unavailable; whether Windows agrees
about path separators, line endings and open-file deletion is answered by the job, not from
here.

Coverage is a floor, not the argument: every fix above was mutation-tested — the defect
reintroduced, the suite required to fail.
