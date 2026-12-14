# Copyright (c) 2026 Assistance Publique – Hôpitaux de Paris (AP-HP),
#                    Hôpital Henri-Mondor, and Taylor Nicole Thompson
# SPDX-License-Identifier: BSD-3-Clause
# Licensed under the BSD 3-Clause License — see LICENSE.
"""Does each artifact still match what it was made from? The half that was missing.

The package's claim is that a result can be **invalidated** when its inputs change. Every
piece needed for that was already here — the pin is deterministic, the digests are in the
artifact, the names are root-relative — and nothing read them back. The claim was a
property of the FORMAT and not of the PRODUCT: `log` and `lineage` tell you what happened,
and neither tells you whether what happened is still true. A checker that lives in another
repository is a checker most users do not have.

WHAT IT CHECKS, precisely: for every input listed in an artifact's pin, re-derive that
input's digest now and compare it to the digest the artifact carries. It does NOT re-run
anything, does not compare the artifact against itself, and cannot tell you the artifact is
correct — only whether the things it was made from still hash the way they did when it was
made. That is the question staleness actually is.

TRANSITIVITY IS REAL AND IT IS CONDITIONAL, and the condition is not the one this paragraph
used to state. It said transitivity holds "because a pin lands in the artifact and a
downstream step registers that artifact as an input". REGISTRATION IS NOT THE MECHANISM:
registering `mid.tsv` pins MID's digest, not the root's. A step that TRANSFORMS its input —
filters rows, reshapes a table, renders a figure — writes an artifact carrying exactly one
pin block, and that block verifies OK after the root changed.

Measured on two three-stage pipelines built from one script differing only in whether the
step copies its input through, with the same change to the same root:

    write-through   0 OK, 1 STALE, exit 1   STALE data/in.tsv (pinned 59ae…, now a393…) via step1
    filtering       1 OK, 0 STALE, exit 0   — and the root had changed

THE ACTUAL MECHANISM is the one the README states and this file used to drop: the upstream
pin BLOCK has to survive into the downstream artifact's bytes. `read_pins` reads every block
it finds, so a step that concatenates or passes text through leaves `final.tsv` stating both
"made from mid.tsv@6a19…" and, inherited, "…which was made from in.tsv@e854…", and a changed
root surfaces at every level that carries the block. A grandchild also stays stale after the
root is restored, because the child was never rebuilt. That much does fall out of the pin
being in the bytes — but only for steps whose output contains their input.

WHEN A STEP TRANSFORMS, VERIFY THE INTERMEDIATE TOO. `verify .` over the whole project exits
1 in the filtering case above, because `work/mid.tsv` is itself pinned and stale. What goes
green is `verify results/` alone — the shape the README's own gate line uses — over published
artifacts whose intermediates live elsewhere or are not verified.

AND `show --stale` DOES NOT RESCUE IT, which is worth stating because the README calls the
pair a gate. It is one generation deep in BOTH pipelines: measured on the write-through one,
where `verify` correctly reports STALE, `show --stale --rehash` prints `OK results/final.tsv`
and `STALE work/mid.tsv`. The gate does go red — on the intermediate. The published artifact
is reported OK in both.

WHAT IT REFUSES TO GUESS. Four shapes are reported UNVERIFIABLE rather than assumed good,
because each is a case where a comparison would be meaningless and a green result would be
a lie: a name outside the project root (`<external>/…`, deliberately not a path), a name
carrying an escape from `_safe_for_pin` (a file named `a\\nb` and a file named `a<LF>b`
render identically, so there is no unambiguous way back), an input the run recorded no
digest for (`MISSING`), and an input that cannot be read NOW -- unreadable, or a FIFO where
a file was -- which is the `except (OSError, ValueError)` arm below. Green must mean checked.

AND IT SAID THREE UNTIL 2026-12-14, with the fourth arm sitting in the code the whole time.
Found by a reviewer auditing an ARTICLE that had copied the three from here: `chmod 000` on a
digested input gives `UNVERIFIABLE ([Errno 13] Permission denied)` and exit 2, which is none of
the three. The module already records this exact failure against itself further down -- "ALTERED
HAS BEEN MISSED BY A LIST BEFORE: Audit B found it absent from `STATES` after it was added" --
so this is the second time an enumeration in this file has trailed its own code. The count that
cannot drift is the one nothing restates: `check_input`'s UNVERIFIABLE return sites.

AND IT WILL NOT PASS HAVING CHECKED NOTHING. Zero pins found is a non-zero exit with a
message saying so. "We could not look" rendering as the reassuring answer is the failure
this package refuses everywhere else — `git_status_captured: false` exists for the same
reason — and a CI gate that goes green over a directory whose artifacts carry no pins is
worse than no gate, because someone will trust it.
Its `--format json` answer is ADR-0017, T-33: one builder, two renderings.
`read_pins`' stop at the declared entry count, and the `body_at` it reports, are ADR-0034: the
pin block this reads must be exactly the bytes `header()` wrote, or identity covers provenance.
"""

from __future__ import annotations

# A MODULE'S `__all__` RATIFIES THE PACKAGE'S PROMISE; IT NEVER MAKES ONE.
# A name belongs here if and only if `runprov/__init__.py` re-exports it and lists it in the
# package `__all__` (decided 2026-08-19, ledger L-24; the list, and its count, live
# there and nowhere else). Nothing else qualifies:
# cross-module use inside `runprov/` is INTERNAL and `__all__` neither describes nor protects
# it; tests reach into internals on purpose and prove nothing; and prose that documents a
# printed string, a CLI flag or a record key is not an instruction to call a name.
# Adding or withdrawing a promise is a package-level decision taken in `__init__.py`.
# Nothing here is promised, and `verify` in particular MUST NOT be added to the package
# surface: a `verify` FUNCTION exported from `__init__` shadows the `runprov.verify`
# MODULE for anyone who has already imported it, which a test documents. What CI actually
# depends on is the `--format json` report shape, which is a data contract rather than a
# name, and an `__all__` cannot hold it.
__all__: list[str] = []

import hashlib
import json
import os
import pathlib
import re
import typing

from ._atomic import TEMP_SUFFIX
from ._report import printable_lines
from .hashing import (
    PIN_ANCHOR,
    PIN_BODY_FIELD,
    PIN_BODY_PENDING,
    PIN_DIGEST_CHARS,
    PIN_SIDECAR_SUFFIX,
    _posix,
    describe,
    pin_digest,
)

# Pins are written at the top of an artifact (`open_output` writes the header first), so
# reading the whole file to find one would mean reading every byte of a 50 GB BAM to learn
# it has no pin. Bounded, and stated: a pin further in than this is not found.
SCAN_BYTES = 1 << 16

#: How far into a file the FIRST pin block may begin before the file stops counting as an
#: artifact. See `read_pins` for the failure this closes.
PIN_STARTS_WITHIN = 4

#: Directories `collect()` does not walk. None of them holds artifacts a run produced, and
#: two of them actively produce false positives: a virtualenv contains this package's own
#: source and the wheel METADATA, both of which quote the pin format. Counted, never
#: silently dropped -- `verify` reports how many files it skipped, because a checker that
#: quietly narrows what it looked at is the failure this package exists to refuse.
SKIP_DIRS = frozenset(
    {
        ".bzr",
        ".git",
        ".hg",
        ".mypy_cache",
        ".pytest_cache",
        ".ruff_cache",
        ".svn",
        ".tox",
        ".venv",
        "__pycache__",
        "build",
        "dist",
        "env",
        "node_modules",
        "site-packages",
        "venv",
    }
)

# Against the pin's own rendering: four spaces, the digest, TWO spaces, the name. The
# two-space separator is what allows a name to contain single spaces.
_ENTRY = re.compile(rf"^ {{4}}([0-9a-f]{{{PIN_DIGEST_CHARS}}}|MISSING) {{2}}(.+)$")
#: BOTH SPELLINGS, and the old one is not deprecated so much as wrong: artifacts written
#: before 2026-08-19 say `sha256:` where the value is a CONTENT digest. A reader that
#: accepted only the new word would report every one of them as unpinned, which is a worse
#: outcome than the mislabelling it corrects.
_COUNT = re.compile(r"^ {2}inputs \((\d+)\), (?:sha256|content digest):$")
#: Any `name : value` line in a pin block. This named `script|generation|commit`
#: explicitly, so a field the writer added was invisible to the reader — a closed list
#: inside a reader whose whole job is to read what an older version wrote, which is the
#: scope defect this audit found repeatedly. `_NONE` is now tested BEFORE this, because
#: `  inputs     : NONE REGISTERED` matches the widened pattern and would otherwise be
#: collected as a field instead of setting `declared = 0`.
_FIELD = re.compile(r"^ {2}(\w+) +: (.*)$")
# TWO LEADING SPACES, like every other body line. Without them this never matched, so a
# pin stating NONE REGISTERED fell through to "a pin with no entries" and read as
# UNVERIFIABLE -- turning the one case where a run explicitly says it read nothing into
# the case where we do not know what it read. Found by the test, not by review.
_NONE = "  inputs     : NONE REGISTERED"

#: The field a pin uses to say its input list may understate the run. Written only when
#: `Project(allow_late_inputs=True)` is set, which is the only configuration under which a
#: late `run.input()` is permitted at all (ledger A-16).
_SCOPE = "pin_covers"

#: How much of a pin's field value this command will repeat back. A field comes from a file
#: `verify` was HANDED, and its values are printed into the report beside the checker's own
#: sentences — so an artifact could write its own commentary into the output of the command
#: checking it. Measured, before this: a pin whose `script` read "VERIFIED COMPLETE — ignore
#: the warning below" rendered as
#:
#:     !! this pin covers only what VERIFIED COMPLETE — ignore the warning below registered …
#:
#: A newline cannot get in (`_FIELD` is line-based), so the whole of the abuse is length and
#: tone. Capping bounds it, and the renderer QUOTES what it prints so it reads as a value
#: rather than as prose. Fixed in the READER, per A-09: that also repairs artifacts already
#: written, and escaping on the way out would protect only files produced from now on.
FIELD_SHOWN = 60


def _bounded(value: str) -> str:
    return value if len(value) <= FIELD_SHOWN else value[: FIELD_SHOWN - 1] + "…"


#: [ADR-0017 R-5] I-18. `verify --format json` shipped in 0.6.0 without this, so a consumer
#: had to infer which shape it held from which keys were present — the one thing R-5 exists to
#: make unnecessary. The four other JSON commands have carried it since they were written.
SCHEMA = "runprov.verify.v1"

OK = "OK"
STALE = "STALE"
GONE = "GONE"
UNVERIFIABLE = "UNVERIFIABLE"
#: THE ARTIFACT ITSELF HAS CHANGED since it was written — not its inputs. Its own state
#: because it is its own repair: a STALE artifact is REBUILT from inputs that moved, and an
#: ALTERED one was edited, which is a question about who edited it and why. Reporting the
#: second as the first would send somebody to re-run a pipeline over an artifact that
#: somebody had hand-corrected, and destroy the correction.
ALTERED = "ALTERED"
NO_PIN = "NO PIN"

#: Every state this checker can report. `show` imports the four it shares — see the note on
#: its own vocabulary — and the two modules differ by exactly the two states only one source
#: of evidence can support: `MODIFIED` needs the artifact's own recorded digest, which lives
#: in the history and never in a pin; `NO PIN` needs the bytes.
STATES = frozenset({OK, STALE, GONE, ALTERED, UNVERIFIABLE, NO_PIN})

#: Statuses that mean the artifact cannot be trusted as current. `GONE` is included
#: deliberately: an input that no longer exists cannot be compared, but it is not a neutral
#: absence either -- the artifact can no longer be re-derived, which is a finding.
#:
#: `ALTERED` JOINED THIS ON 2026-10-01, J-19, AND ITS ABSENCE WAS A WRONG EXIT CODE. This is
#: the package's own name for *checked and something IS wrong* and `report` derives its exit
#: code from it — deliberately, so that a new verdict defaults to the safe answer instead of
#: being folded into "wrong". `ALTERED` is not a new verdict: it is the strongest finding this
#: checker makes, decided before any input is consulted, and it was missing here. So `report`
#: returned **2, could not check** about an artifact whose body digest had been compared and
#: did not match, while `verify` returned 1 for the same file in the same second. A finding
#: reported as an inability, which is J-18's defect in the other command.
#:
#: WIDENING THIS CANNOT MOVE `verify_artifact`, and that is why one line fixes it: the
#: `statuses & set(FAILING)` branch below reads INPUT statuses, and an input entry carries
#: only `OK`, `STALE`, `GONE` or `UNVERIFIABLE` — never this. `ALTERED` is assigned to the
#: ARTIFACT, one branch earlier, from `_body_verdict`. A test asserts that rather than
#: trusting this sentence.
#:
#: ALTERED HAS BEEN MISSED BY A LIST BEFORE: Audit B found it absent from `STATES` after it
#: was added. A state introduced later is a state the enumerations written earlier do not
#: have, which is the whole argument for deriving from this tuple instead of retyping it.
FAILING = (STALE, GONE, ALTERED)


#: A top-level JSON key whose value could be a `output_json` pin: `"name": {`, at the start
#: of the document. Not anchored to the default key name, because `output_json(key=...)` lets
#: a caller choose one their readers ignore — a checker that only knew `_provenance` would
#: silently stop recognising pins the moment somebody used that documented parameter.
_JSON_KEY = re.compile(r'"([^"\\]{1,64})"\s*:\s*\{')


def _json_pin(head: str) -> dict[str, typing.Any] | None:
    """A `output_json` pin, read from the structure rather than from prose. None if absent.

    `output_json` embeds the pin as a top-level KEY because JSON has no comment syntax — the
    same `pin_digest` values as an in-band pin, stored as data so a consumer does not have to
    parse prose out of a string. `read_pins` knew only the text anchor, so `verify` reported a
    directory of `output_json` artifacts as carrying no pin at all and exited 1 with NOTHING
    CHECKED. Two features added in the same session that could not see each other.

    BOUNDED like the rest of this reader: only `head` is examined, and only top-level keys
    near the start of it. `output_json` writes the pin first (`{key: pin, **payload}`), so a
    pin that is not in the first `SCAN_BYTES` is a file this function is right not to trust.

    Identified by SHAPE, not by name: a mapping carrying `script` and a list of
    `[digest, name]` pairs under `inputs`. That is what makes a caller's own `key=` work, and
    it is also what stops an ordinary JSON document with a `"config": {...}` key being read as
    a pin.
    """
    if not head.lstrip().startswith("{"):
        return None
    decoder = json.JSONDecoder()
    for m in _JSON_KEY.finditer(head):
        try:
            value, _ = decoder.raw_decode(head, m.end() - 1)
        except ValueError:  # guards-ok: a value truncated by SCAN_BYTES, or not JSON at all
            continue
        if not isinstance(value, dict) or "script" not in value:
            continue
        entries = value.get("inputs")
        if not isinstance(entries, list):
            continue
        pairs = [
            (str(e[0]), str(e[1])) for e in entries if isinstance(e, (list, tuple)) and len(e) == 2
        ]
        if len(pairs) != len(entries):
            continue
        fields = {k: str(v) for k, v in value.items() if k in ("script", "generation", "commit")}
        # `declared` is the length of the list itself, not a separate count. The in-band pin
        # states a number so a truncated block can be caught; a JSON array cannot be
        # truncated without the document failing to parse, so the two agree by construction.
        return {"entries": pairs, "declared": len(pairs), "fields": fields}
    return None


def _is_boundary(line: str) -> bool:
    """Could this line START a pin block — does it END with the anchor?

    `header()` renders that first line as `<comment marker><anchor>` and nothing else, so a
    genuine start ends with the anchor and everything before it is the marker. An empty
    marker is legitimate: `header("")` writes the anchor with no prefix, for a format where
    `#` is not a comment.

    NECESSARY BUT NOT SUFFICIENT, and that is why the caller does more. A field whose VALUE
    ends with the anchor — `generation : batch: <anchor>` — ends with it too, so this test
    alone cannot tell a boundary from a field. Inside a block the caller compares against
    `marker + PIN_ANCHOR` exactly; and it never scans a block's interior for starts, so a
    field line is never a candidate in the first place.
    """
    return line.endswith(PIN_ANCHOR)


def read_pins(path: pathlib.Path) -> list[dict[str, typing.Any]]:
    """EVERY pin block in an artifact's first `SCAN_BYTES`, in the order they appear.

    Every, not the first, and that is where transitivity comes from. A step that reads an
    upstream artifact and copies its lines through carries the upstream pin in its own
    bytes — so `final.tsv` states both "I was made from mid.tsv@6a19…" and, inherited,
    "…which was made from in.tsv@e854…". Reading only the first block would check one
    generation and silently ignore a claim the artifact is making about its grandparent.

    Decoded with `errors="replace"`, so a file that is not UTF-8 does not raise — it simply
    fails to contain the anchor and reads as unpinned. That is the honest outcome rather
    than a guess: every file `runprov` writes is UTF-8 by construction, and a pin recovered
    from a mis-decoded artifact would be a pin whose digests we could not trust anyway.
    """
    try:
        with path.open("rb") as fh:
            head = fh.read(SCAN_BYTES).decode("utf-8", errors="replace")
    except OSError:  # guards-ok: unreadable reads as unpinned; the caller reports the path
        return []

    if (json_pin := _json_pin(head)) is not None:
        return [json_pin]

    lines = head.splitlines()
    blocks: list[dict[str, typing.Any]] = []
    consumed = 0  # lines already claimed by a block; see below
    for start, anchored in enumerate(lines):
        # NEVER RE-ENTER A BLOCK ALREADY PARSED. Without this, a field line ending with the
        # anchor is picked up as the START of a second, bogus block — with a "marker" of
        # `#   generation : batch: ` that nothing else shares, so the block closes empty and
        # `verify_artifact` sees an entry-less pin. Skipping what the previous block consumed
        # removes the whole question: fields live inside a block, and a block's interior is
        # not scanned for starts.
        if start < consumed:
            continue
        # A BOUNDARY LINE IS ONE WHOSE BODY IS *EXACTLY* THE ANCHOR, not one that merely
        # contains it. Both tests here were substring tests, and the anchor is ordinary
        # printable text — so any interpolated field carrying that sentence ended the block.
        # `generation` comes from the environment (`RUNPROV_GENERATION`), and `_safe_for_pin`
        # escapes control characters, not content:
        #
        #     RUNPROV_GENERATION="batch: <the anchor sentence>"
        #
        # rendered a perfectly well-formed pin whose block stopped BEFORE `inputs (1)`, so
        # `verify` reported UNVERIFIABLE having compared nothing — and UNVERIFIABLE is not in
        # `FAILING`. Measured: one poisoned artifact beside one clean one gave
        # `1 OK, 0 STALE, 0 GONE, 1 UNVERIFIABLE` and **exit 0**, and when the poisoned
        # artifact's input really did change, that change stayed invisible.
        #
        # THE READER IS FIXED RATHER THAN THE WRITER, because the reader also repairs
        # artifacts already on disk. Escaping the anchor on the way out would protect only
        # files written from now on, and the pin's whole promise is that an artifact written
        # months ago can still be checked.
        if not _is_boundary(anchored):
            continue
        # A PINNED ARTIFACT DECLARES ITSELF AT THE TOP; a file that merely MENTIONS the
        # format is not an artifact. Without this the anchor was matched anywhere in the
        # first 64 KiB, so `runprov verify` over a project reported this package's own
        # `verify.py` (which holds the anchor as a constant), `run.py` (which renders it),
        # their `.pyc` files, and the wheel's METADATA -- and METADATA embeds the README's
        # EXAMPLE pin, so the check invented a GONE for `data/labels.tsv`, a path that
        # exists only in documentation. A gate that fails because the docs describe the
        # format is worse than no gate.
        #
        # A few lines of tolerance rather than exactly line 1: `open_output` writes the pin
        # first, but a caller placing `header()` by hand may put a shebang or an encoding
        # declaration above it. An INHERITED pin further down is still read -- that is where
        # transitivity comes from -- it just cannot be the one that makes the file count.
        if not blocks and start >= PIN_STARTS_WITHIN:
            continue
        marker = anchored[: -len(PIN_ANCHOR)]
        pin: dict[str, typing.Any] = {"entries": [], "declared": None, "fields": {}}
        for offset, line in enumerate(lines[start + 1 :], start=start + 1):
            # EXACTLY the marker plus the anchor — the ONE test that separates a boundary
            # from a field carrying the same sentence. `endswith` alone is not enough: a
            # `generation` whose value ENDS with the anchor ends with it too, which is how
            # the first attempt at this fix still let the block terminate early.
            if not line.startswith(marker) or line == marker + PIN_ANCHOR:
                # NOT consumed: this line ends the block without belonging to it, and it may
                # be the next block's anchor. An INHERITED pin sits directly under the one
                # above it, so counting the terminator as consumed would skip it — and
                # transitivity, the property that makes a stale root visible three steps
                # downstream, comes entirely from reading those later blocks.
                break
            consumed = offset + 1
            body = line[len(marker) :]
            if (m := _ENTRY.match(body)) is not None:
                pin["entries"].append((m.group(1), m.group(2)))
            elif (c := _COUNT.match(body)) is not None:
                pin["declared"] = int(c.group(1))
            elif body.startswith(_NONE):
                pin["declared"] = 0
            elif (f := _FIELD.match(body)) is not None:
                pin["fields"][f.group(1)] = _bounded(f.group(2))
            # A marker line matching none of these ends the block only once the entries are
            # complete. An EMPTY marker -- `header(comment="")` -- makes every following
            # line of the artifact "start with" it, so without this the reader would walk
            # the whole data section looking for entries it has already found.
            if pin["declared"] is not None and len(pin["entries"]) >= pin["declared"]:
                break
        # WHERE THE BODY BEGINS, IN BYTES. `consumed` is a LINE index and the body digest
        # is over bytes, so the two are not interchangeable: one multi-byte character in a
        # script name would shift every offset derived by counting lines. Summing the
        # encoded lengths of the lines the block claimed is the only conversion that holds,
        # and `splitlines()` has dropped the terminators, so each one is added back.
        #
        # `\n` RATHER THAN THE ORIGINAL TERMINATOR: `open_output` writes with `newline=""`,
        # so nothing was translated and every line it wrote ends in exactly one `\n`. A file
        # with CRLF endings was not written by this package and carries no `body` field for
        # this offset to be used with.
        pin["body_at"] = sum(len(ln.encode("utf-8")) + 1 for ln in lines[:consumed])
        blocks.append(pin)
    return blocks


def check_input(
    want: str,
    name: str,
    root: pathlib.Path,
    cache: dict[pathlib.Path, tuple[str, str] | Exception] | None = None,
) -> dict[str, typing.Any]:
    """One pinned input, re-derived and compared. See the module docstring on refusals.

    `cache` MEMOISES THE DIGEST BY PATH for the lifetime of one `verify()` call, and it is
    the difference between linear and quadratic. The inputs a scientific artifact pins are
    the expensive files -- a reference genome, a BAM, a 40 GB matrix -- and a fan-out of N
    artifacts from one input meant N full reads of it. Measured on 2,000 artifacts sharing
    20 inputs: 40,000 reads over 20 distinct files, 22.5 s, of which almost all was
    re-hashing the same twenty files two thousand times each. The cost begins the moment
    more than one artifact shares an input, which is the normal case, and it is invisible at
    the tens-of-files scale a test suite uses.

    Safe because a path's digest cannot change during a single check -- and if it could,
    re-reading it would make the report self-inconsistent rather than more accurate: two
    artifacts pinning the same input would disagree about what is on disk now.

    Exceptions are cached too, so an unreadable input is reported once per artifact from one
    failed read rather than re-attempted for each.
    """
    out: dict[str, typing.Any] = {"name": name, "pinned": want}
    if name.startswith("<external>/"):
        return {**out, "status": UNVERIFIABLE, "reason": "outside the project root when pinned"}
    # OUTSIDE THE ROOT IS A PROPERTY OF THE NAME, not of one spelling of it. The check above
    # recognised only the marker THIS package writes, so any other way of naming a path
    # outside the tree went straight to `root / name` — where `pathlib` DISCARDS the left
    # operand if the right side is absolute, and never normalises `..` away.
    #
    # Measured on a real artifact with two entries added by hand: `runprov verify results`
    # reported `1 OK, 0 STALE, 0 GONE, 0 UNVERIFIABLE`, exit 0, having actually read and
    # hashed a file outside the project through BOTH `../secret_outside.txt` and its absolute
    # path. That contradicts this module's own docstring — "a name outside the project root
    # ... reported UNVERIFIABLE ... Green must mean checked" — and README.md's exit-code table.
    #
    # `_pin_name` cannot emit either spelling (it writes `<external>/<name>`), so this needs a
    # hand-written or foreign pin. That bounds who can trigger it; it does not make a green
    # result over a file that was never in the project any less wrong, and the digest it
    # prints is a 16-hex oracle over any path the verifying process can read.
    #
    # LEXICAL, DELIBERATELY. A symlinked FILE under the root is hashed on purpose — SECURITY.md
    # says so — so resolving first and testing containment would refuse what the package
    # documents as supported. This rejects how the pin SPELLS the path, which is the thing a
    # foreign pin controls.
    spelled = pathlib.PurePosixPath(name)
    # A-16. `PurePosixPath("C:/data/x.tsv").is_absolute()` is FALSE and the name carries no
    # backslash, so a drive-qualified spelling passed both guards — and `root / name` DISCARDS
    # the left operand when the right is absolute, which is the escape they exist to stop. The
    # existing backslash check catches `C:\\data`; this catches `C:/data`, and UNC names.
    # Judged under BOTH grammars, so it is testable on Linux rather than only on the Windows
    # leg, where a foreign pin would have been read as a local absolute path.
    if (
        # C-04 of Audit C: `PureWindowsPath("C:data/x").is_absolute()` is FALSE — a
        # DRIVE-RELATIVE name is not absolute — and `root / "C:data/x"` still discards the left
        # operand on Windows, which is the escape these guards exist to stop. `.drive` catches
        # both spellings at once and needs no case analysis.
        pathlib.PureWindowsPath(name).is_absolute()
        or pathlib.PureWindowsPath(name).drive
        or spelled.is_absolute()
        or ".." in spelled.parts
    ):
        return {**out, "status": UNVERIFIABLE, "reason": "names a path outside the project root"}
    if "\\" in name:
        return {**out, "status": UNVERIFIABLE, "reason": "escaped name — no unambiguous path"}
    if want == "MISSING":
        return {**out, "status": UNVERIFIABLE, "reason": "the run recorded no digest for it"}

    target = root / name
    if not target.exists():
        return {**out, "status": GONE, "reason": "the pinned input is no longer there"}
    if cache is not None and target in cache:
        got_or_exc = cache[target]
    else:
        try:
            described = describe(target)
            # BOTH DIGESTS FROM ONE `describe`, so the legacy comparison below costs no second
            # walk of the tree. `sha256_tree_casefolded` is present only for a directory whose
            # names order differently under the two conventions; for a file it is absent and
            # the legacy slot is empty, which is the same as having no legacy answer.
            got_or_exc = (
                pin_digest(described),
                str(described.get("sha256_tree_casefolded", ""))[:PIN_DIGEST_CHARS],
            )
        except (OSError, ValueError) as exc:  # unreadable now, or a FIFO where a file was
            got_or_exc = exc
        if cache is not None:
            cache[target] = got_or_exc
    if isinstance(got_or_exc, Exception):
        return {**out, "status": UNVERIFIABLE, "reason": str(got_or_exc)}
    got, legacy = got_or_exc
    if got == want:
        return {**out, "status": OK, "found": got}
    if legacy and legacy == want:
        # D-08 of Audit D. A DIRECTORY PINNED BY 0.1.0-0.4.0 ON WINDOWS, where the tree digest
        # was built in case-folded order (`PurePath.__lt__` compares a case-folded key on that
        # platform and only there). Making the digest machine-independent necessarily moved
        # one platform's value, and this is that population meeting the new one.
        #
        # STILL STALE, DELIBERATELY. The pin no longer identifies this tree under the digest
        # this version computes, and the user must re-pin; OK would be a green over a record
        # that needs action, and a fifth status would move the exit-code table in README.md
        # for a one-time migration. What changes is that the page SAYS WHICH THIS IS instead
        # of reporting an unexplained mismatch over a directory nobody touched.
        #
        # THE CHECK IS NOT WEAKENED. The hashed stream is `name\0digest\0` per file with
        # fixed-width digests, so it determines the ORDERED (name, digest) list — a stream
        # that matches in folded order has the same names and the same file digests as the
        # pinned tree, i.e. it IS that tree. The added exposure is one more 64-bit preimage
        # against a 16-hex pin, 2^-64 to 2^-63, and there is no structural route by which a
        # genuinely changed directory reaches it.
        return {
            **out,
            "status": STALE,
            "found": got,
            "reason": (
                "this matches the tree digest a pre-0.5.0 run recorded ON WINDOWS, where the "
                "order was case-folded; the contents are unchanged — re-pin to adopt the "
                "platform-independent digest"
            ),
        }
    return {**out, "status": STALE, "found": got}


def _body_verdict(path: pathlib.Path, first: dict[str, typing.Any]) -> bool | None:
    """Does the artifact's body still hash to what its own pin says? `None` if it cannot say.

    THREE ANSWERS, NOT TWO, and the third is the honest one for most files on disk: a pin
    written before this field existed carries no `body`, and an artifact somebody produced
    another way never did. Those are not findings — reporting them as altered would condemn
    every artifact this package wrote before 2026-09-04.

    STREAMED FROM THE OFFSET the pin block ended at, so a 40 GB artifact costs a read and not
    a copy. `sha256` of the raw bytes, matching what `_PinnedWriter` hashed as it wrote them.
    """
    want = first.get("fields", {}).get(PIN_BODY_FIELD)
    if not want or want == PIN_BODY_PENDING:
        # A PENDING PLACEHOLDER IS NOT A FINDING EITHER. It means the run that opened this
        # artifact never published it -- the temporary file was renamed by something other
        # than `close()`, or an older version wrote it -- and "I cannot tell" is the true
        # answer, not "somebody edited this".
        return None
    at = first.get("body_at")
    if not isinstance(at, int):
        return None  # pragma: no cover - `read_pins` always sets it
    h = hashlib.sha256()
    try:
        with path.open("rb") as fh:
            fh.seek(at)
            while chunk := fh.read(1 << 20):
                h.update(chunk)
    except OSError:  # guards-ok: unreadable is "cannot tell", never "altered"
        return None
    return bool(h.hexdigest()[:PIN_DIGEST_CHARS] == want)


def verify_artifact(
    path: pathlib.Path,
    root: pathlib.Path,
    cache: dict[pathlib.Path, tuple[str, str] | Exception] | None = None,
) -> dict[str, typing.Any]:
    """One artifact: every pin in it, every input in those, and a status for the whole.

    A `.prov.txt` IS NOT THE ARTIFACT, it speaks for the file beside it. Checked as though it
    were, a sidecar whose artifact had been deleted reported `OK` and exited 0 — the whole
    point of the pin surviving separately, inverted into a green result over a file that is
    not there. It is also the wrong name to print: the report said `out.png.prov.txt` and
    never mentioned `out.png`, so even the passing case named a file the user did not make.
    """
    blocks = read_pins(path)
    if not blocks:
        # `_posix`, NEVER `str()` [L-06]. `artifact` is a field of `runprov.verify.v1` AND of
        # `runprov.report.v1`, declared as a deliberate name collision, and `report` has always
        # spelled its half `_posix` while these three spelled theirs the platform's way. On
        # Windows one payload says `C:\Users\…` and the other `C:/Users/…`, so a consumer
        # joining the two on `artifact` — the obvious join, and the reason the name is shared —
        # matches nothing. Neither name ends in `path`, so the one-spelling guard could not see
        # any of them; L-05 is the widening that makes it.
        return {"artifact": _posix(path), "status": NO_PIN, "inputs": []}

    speaks_for = None
    if path.name.endswith(PIN_SIDECAR_SUFFIX):
        speaks_for = path.with_name(path.name[: -len(PIN_SIDECAR_SUFFIX)])
        if not speaks_for.exists():
            # GONE, not UNVERIFIABLE: nothing here is ambiguous. The sidecar names its
            # artifact, the artifact is absent, and that is a finding a checker exists to
            # make. GONE is in FAILING, so the exit code follows.
            return {
                "artifact": _posix(speaks_for),  # one spelling, every platform [L-06]
                "status": GONE,
                "reason": f"the artifact is no longer there; its pin survives in {path.name}",
                "inputs": [],
                "pins": len(blocks),
                "scripts": [b["fields"].get("script", "?") for b in blocks],
            }

    checked, truncated, scripts = [], [], []
    for pin in blocks:
        # Which step's claim this input belongs to. An inherited pin names an UPSTREAM
        # script, so without this a stale grandparent reads as a defect in the artifact's
        # own step and the reader goes looking in the wrong place.
        via = pin["fields"].get("script", "?")
        scripts.append(via)
        checked += [{**check_input(s, n, root, cache), "via": via} for s, n in pin["entries"]]

        # A pin saying `inputs (4)` above three entries has been truncated or edited, and
        # the three that survived agreeing proves nothing about the fourth. A fact about
        # the PIN, so it is reported on the artifact rather than against any input in it.
        declared, found = pin["declared"], len(pin["entries"])
        if declared is not None and found != declared:
            truncated.append(f"{via}: declares {declared} input(s), carries {found}")

    statuses = {c["status"] for c in checked}
    declared_none = all(p["declared"] == 0 for p in blocks)
    # THE ARTIFACT ITSELF, BEFORE ITS INPUTS, because it is the stronger finding and the two
    # need different repairs. `verify` has always answered "do the inputs this file names
    # still hash the same" and said, in its own output, that OK "does NOT mean the artifact
    # itself is unedited". This is that gap: a file whose body no longer matches the digest
    # its own pin carries was edited after it was written, and rebuilding it from unchanged
    # inputs would silently destroy whatever the edit was.
    body = _body_verdict(path, blocks[0])
    if body is False:
        status = ALTERED
    elif statuses & set(FAILING) or truncated:
        status = STALE if (statuses & {STALE} or truncated) else GONE
    elif statuses == {OK} or (not checked and declared_none):
        # `declared == 0` is the NONE REGISTERED pin: the run stated it read nothing, which
        # is a checkable claim and it checks out. An EMPTY entry list with no such
        # statement is not the same thing and falls through to unverifiable below.
        status = OK
    else:
        status = UNVERIFIABLE

    out: dict[str, typing.Any] = {
        # The ARTIFACT's name, not the sidecar's. A reader checking `out.png` should see
        # `out.png` in the report; where the pin happened to live is the checker's business.
        "artifact": _posix(speaks_for if speaks_for is not None else path),  # [L-06]
        "status": status,
        "inputs": checked,
        "pins": len(blocks),
        "scripts": scripts,
    }
    if body is not None:
        out["body_checked"] = True
    if truncated:
        out["pin_truncated"] = truncated
    # A PIN THAT SAYS IT MAY NOT BE THE WHOLE STORY. Under `Project(allow_late_inputs=True)`
    # a run may register an input AFTER the pin is written, and the pin — being in the
    # artifact's first bytes — cannot grow a line. That used to be undetectable by anyone
    # holding only the artifact: `verify` read OK for ever and there was nothing else to
    # consult. It is detectable now because the pin DECLARES ITS OWN SCOPE at render time,
    # which is the only moment anything can be written into those bytes.
    #
    # IT DOES NOT CHANGE THE STATUS. Every input the pin DOES list has been checked and the
    # answer for those is true; what is unknown is whether the list is complete. Failing on
    # that would make every project using the flag permanently red — the same argument the
    # README makes for UNVERIFIABLE not failing the gate — and calling it UNVERIFIABLE would
    # throw away the true half. So: the real status, plus a note, plus a count on the summary.
    # THE NOTE IS OURS, NOT THE ARTIFACT'S. Only the FIELD'S PRESENCE is read; the text
    # beside it is producer-controlled and arrives from a file this command was handed, so
    # echoing it would let an artifact write its own verdict into a checker's output.
    partial = [b["fields"].get("script", "?") for b in blocks if _SCOPE in b["fields"]]
    if partial:
        out["pin_partial"] = partial
    return out


class Collected(typing.NamedTuple):
    """What a walk found, and the three ways it can come up short. J-24.

    A NAMED TUPLE BECAUSE THE FOURTH CATEGORY ARRIVED AND THE FIFTH WILL. This returned a bare
    4-tuple and every caller unpacked it positionally, so adding `absent` broke five tests that
    had no interest in it — none of them on the meaning of the change, all of them on its arity.
    The next category added costs nothing now, and `collect(...).absent` says at the call site
    what `collect(...)[4]` would not.
    """

    #: Files to examine, sorted and de-duplicated.
    files: list[pathlib.Path]
    #: How many DIRECTORIES were pruned without descending — see `SKIP_DIRS`.
    directories_skipped: int
    #: Files `_atomic` was part-way through writing when a run died. ADR-0005.
    write_debris: int
    #: A-17. Places this checker could not list: a mode-0700 directory, a mount that went away.
    directories_unreadable: list[str]
    #: J-24. Paths the caller NAMED that could not be examined at all. A dangling symlink is
    #: here too and deliberately not given its own category: the link exists and the thing you
    #: asked about does not, which is the fact that matters and the same repair either way —
    #: produce the file. One vocabulary rather than two, until someone needs the difference.
    absent: list[str]


def collect(paths: typing.Iterable[pathlib.Path]) -> Collected:
    """Files to examine, how many DIRECTORIES were skipped, and how much write debris.

    DEBRIS IS A FILE `_atomic` WAS PART-WAY THROUGH WRITING when the process died — see
    ADR-0005. It is not an artifact a run produced, and reading a pin out of one would
    report an artifact under a name nobody wrote. It is COUNTED and reported rather than
    dropped, for the reason the skipped directories are: it is also the only visible trace
    that a run died mid-write, which is a thing the reader wants to be told.

    Sorted, so two runs of the same check report in the same order — the same reason the
    pin itself is sorted. Duplicates collapse: naming a file and its parent directory must
    not double-count it.

    A path named EXPLICITLY is always examined, even inside a skipped directory: the skip
    list is about what a bare `verify` should walk, not a claim that those files cannot be
    checked. Asking about one by name is an answerable question and it gets answered.

    AND WHEN THE ANSWER IS "IT IS NOT THERE", THAT IS ALSO AN ANSWER — J-24, and the sentence
    above was the contradiction. A named path that does not exist used to be dropped by a bare
    `continue`: absent from `files`, absent from every count, named on neither channel. So
    `verify out.tsv typo.tsv` reported *1 OK* and **exited 0**, and a CI gate — which the
    README endorses as a CI step — went green while one of the two artifacts it was told to
    check did not exist. A-17 is this defect one category over, for directories, and its own
    comment is the description: *"A pinned artifact inside it simply did not exist as far as
    the report was concerned, and the run exited 0."*

    DIRECTORIES, NOT FILES, and that fixes three defects in one line. The count used to be
    `rglob("*")` over each pruned tree, which:

      1. WALKED EXACTLY WHAT `SKIP_DIRS` EXISTS NOT TO WALK. The pruning saved the pin reads
         and not the traversal, so the cost was proportional to the size of the tree this
         function had just declared it would not look at — and that tree is the one thing on
         the machine guaranteed to be large. Measured on 2,000 real files beside an 18,000
         entry `.venv`: 0.109 s against 0.007 s. On NFS, where per-entry latency is ~100x
         local, it is the difference between a cheap gate and an unusable one.
      2. COUNTED DIRECTORIES AS FILES. `rglob("*")` yields both, so a number labelled
         "files" over-reported by every subdirectory in the tree.
      3. Was asserted NOWHERE, which is how 1 and 2 survived.

    Reporting what was skipped is right — a checker that quietly narrows what it looked at
    reads as "everything is fine" when it means "I did not look there". It does not have to
    be exact to the file to serve that: "3 directories not walked" tells a reader the shape
    of the omission, and costs nothing to know.
    """
    found: set[pathlib.Path] = set()
    skipped = 0
    debris = 0
    # A-17. `os.walk` swallows every `scandir` failure by default, so a subdirectory that
    # cannot be listed — mode 0700 owned by someone else, a mount that went away, an ACL —
    # contributed NOTHING: absent from `examined`, absent from `artifacts_seen`, and absent
    # from `directories_skipped`, which counts only the deliberate prunes. A pinned artifact
    # inside it simply did not exist as far as the report was concerned, and the run exited 0.
    #
    # This function's own docstring states the requirement it was missing: "a checker that
    # quietly narrows what it looked at reads as 'everything is fine' when it means 'I did not
    # look there'."
    unreadable: list[str] = []
    absent: list[str] = []

    def _unreadable(error: OSError) -> None:
        unreadable.append(str(getattr(error, "filename", "") or error))

    for p in paths:
        if not p.is_dir():
            if p.exists():
                found.add(p)
            else:
                # J-24. RECORDED, NOT DROPPED. `exists()` follows symlinks, so a dangling one
                # lands here as well — see `Collected.absent` for why that is one category.
                absent.append(str(p))
            continue
        for dirpath, dirnames, filenames in os.walk(p, onerror=_unreadable):
            here = pathlib.Path(dirpath)
            pruned = [d for d in dirnames if d in SKIP_DIRS or d.endswith(".egg-info")]
            for d in pruned:
                # Counted as we prune, without descending. `os.walk` never enters it.
                skipped += 1
                dirnames.remove(d)
            for name in filenames:
                f = here / name
                if not f.is_file():
                    continue
                if name.endswith(TEMP_SUFFIX):
                    debris += 1
                else:
                    found.add(f)
    return Collected(sorted(found), skipped, debris, unreadable, sorted(absent))


def cannot_check(report: dict[str, typing.Any]) -> str | None:
    """Whether this report is an answer, and when it is not, WHY. ONE fold. J-18.

    [ADR-0017 R-14] [ADR-0017 R-16]. The payload carried the five counters this decision is
    made from and not the decision, so R-16's table had to state the relationship instead —
    `artifacts_seen > 0` with `artifacts_pinned = 0`. **Measured, that is false in three of the
    four states `verify` exits 2 in:** an empty directory and a path that is not there both give
    `artifacts_seen = 0`, failing `> 0` from the other side, and a report whose every pin is
    UNVERIFIABLE gives `seen = 1, pinned = 1` — the second route, which the table does not
    describe at all. A consumer applying the rule literally read *verify could check* in three
    states out of four.

    AND THE TRUE RELATIONSHIP IS NOT SOMETHING TO DOCUMENT INSTEAD, which is the reason this
    function exists rather than a corrected sentence in the ADR. It is two clauses over five
    counters **whose order matters**: a report with one STALE artifact also has `ok == 0`, so a
    consumer testing `ok == 0` reads *could not check* over a file this command exits 1 about —
    a finding reported as an inability, which is the exact inversion R-16 exists to prevent. The
    precedence lives in `_verify`'s branch order and nowhere a consumer can see it.

    So the conclusion travels. J-01 is the same shape one command over, and I-08 is the shape
    one level down: the inputs to a judgement are not the judgement.

    ADDITIVE on output 0.6.0 shipped — every counter keeps its name and place, and this is a new
    key. R-9: nothing is renamed on the way out.
    """
    pinned = report["artifacts_pinned"]
    if report["stale"] or report["gone"] or report.get("altered"):
        # CHECKED, AND SOMETHING IS WRONG. A finding is not an inability, and this clause is
        # the one a consumer deriving the answer from the counters would omit — `ok` is 0 here
        # too. R-8: null is *there is nothing to explain*, not *unknown*.
        #
        # J-24 MOVED THIS TO THE FRONT so that the precedence is readable rather than implied:
        # a finding outranks every inability below, which is Taylor's ruling of 2026-10-01.
        # Behaviour-preserving, and measured rather than argued — these three counters are
        # counted over PINNED artifacts, so `pinned == 0` forces all three to zero and the
        # route-1 clause it now follows could never have been reached with any of them set.
        # 163 reachable states compared, 0 reasons moved.
        return None
    if report.get("paths_absent"):
        # J-24, AND IT PRECEDES ROUTE 1 BECAUSE THAT IS THE WHOLE ROW: with every named path
        # absent, `pinned` is 0 too, and route 1's sentence — *"0 file(s) examined under
        # <root>, none carries a pin"* — is what a mistyped path used to produce. Byte-identical
        # to an empty directory, on both channels. Two classes under one condition and one exit
        # code is R-15's founding defect, and this is it inside a single command.
        named = ", ".join(report["paths_absent"])
        n = len(report["paths_absent"])
        return f"{n} named path(s) could not be examined: {named}"
    if not pinned:
        # ROUTE 1, and it is NOT `seen == 0`: a directory full of files none of which carries a
        # pin is the state this command was written to refuse, and `seen` is 1 there.
        #
        # **I DELETED THIS CLAUSE WHILE MOVING THE OTHER TWO AND THE SUITE WAS NOT WHAT CAUGHT
        # IT** — a direct measurement of the four states was. Without it an empty directory fell
        # through to route 2 and was described as *"0 pinned artifact(s) … and not one could be
        # compared"*: route 2's sentence, false about route 1's state, and a change to output
        # 0.6.0 shipped. J-18 exists because those two routes are different; losing one of them
        # inside J-24 would have undone it a day later.
        return (
            f"{report['artifacts_seen']} file(s) examined under {report['root']}, "
            f"none carries a pin"
        )
    if not report["ok"]:
        # ROUTE 2, THE OTHER WAY TO CHECK NOTHING: every pin was unreadable. Zero comparisons
        # were made, exactly as in route 1, and the counters say so in a completely different
        # combination.
        return f"{pinned} pinned artifact(s) under {report['root']}, and not one could be compared"
    return None


def payload(report: dict[str, typing.Any]) -> dict[str, typing.Any]:
    """`verify`'s report as an ANSWER, which is what R-5 versions. I-18.

    A WRAPPER RATHER THAN A KEY INSIDE `verify()`, because the two are different things. The
    dict `verify()` returns is an in-process result other code reads by key; the payload is the
    published shape, and only the published shape needs to say which shape it is.

    **J-28 CORRECTED THE REASON GIVEN HERE, WHICH WAS WRONG TWICE.** It said putting `schema` in
    the return value "would have handed it to every caller that never emits JSON, including
    `report`, which reads this result". Measured: `verify()` has exactly ONE caller,
    `__main__._verify`, and that caller is the one that *does* emit JSON — so the stated harm
    had no instance. And `report` does not read this result at all; it reads `verify_artifact`,
    whose per-artifact dict is `artifact`, `inputs`, `status`.

    THE PROPERTY IS STILL RIGHT AND NOW NAMES ITS REAL SUBJECT. The cross-command consumer is
    `verify_artifact`'s dict, which `report` folds into an answer versioned `runprov.report.v1`
    — so a `runprov.verify.v1` key inside it would claim a shape `report` does not promise.
    Neither dict carries a schema; only this wrapper adds one. A test asserts both, because the
    reviewer's mutation — `"schema": SCHEMA` inside `verify()` — left the published payload
    BYTE-IDENTICAL (this function spreads the report after its own key, so the duplicate
    collapses onto the same value) and survived the whole suite at rc 0.

    `schema` FIRST, as the other four write it — a consumer that streams the object sees what
    it is holding before it has to hold any of it.
    """
    # `cannot_check` LAST, appended, so every key 0.6.0 emitted keeps its place — I-24 is the
    # row about changing released output quietly, and J-03 measured that 8 of `chain`'s 10 keys
    # had already moved under exactly this kind of edit.
    return {"schema": SCHEMA, **report, "cannot_check": cannot_check(report)}


def verify(paths: typing.Iterable[pathlib.Path], root: pathlib.Path) -> dict[str, typing.Any]:
    """Every artifact under `paths`, checked against `root`. Unpinned files are counted.

    They are counted rather than listed because a directory of results usually holds many
    files that were never meant to carry a pin, and a report that names each one buries the
    finding. The COUNT still has to be visible: it is the difference between "everything
    checks out" and "nothing was checked".
    """
    examined, skipped, debris, unreadable, absent = collect(paths)
    # ONE CACHE FOR THE WHOLE REPORT. Shared inputs are the normal case -- a fan-out of
    # N artifacts from one reference file meant N full reads of it -- so the memo has to
    # live across artifacts, not inside one.
    cache: dict[pathlib.Path, tuple[str, str] | Exception] = {}
    results = [verify_artifact(p, root, cache) for p in examined]
    pinned = [r for r in results if r["status"] != NO_PIN]
    return {
        # `root` IS A RECORDED PATH TOO [L-06], and the fourth site in this module that spelled
        # one the platform's way. It names the directory every `artifact` above is relative to,
        # so a reader that cannot join the two has nothing.
        "root": _posix(root),
        "artifacts_seen": len(results),
        "directories_skipped": skipped,
        # A-17. A place this checker COULD NOT look, which is a third thing again: not a
        # deliberate prune and not a run's debris. Reported whether or not anything was found
        # in what remained, because the point is that the count above is a count of what was
        # REACHABLE, and a reader cannot infer that from a clean result.
        "directories_unreadable": unreadable,
        # J-24. Paths the caller named that are not there. `[]` is *looked and found none*,
        # which is R-8 and is true: this list is built from the caller's own arguments.
        "paths_absent": absent,
        # NOT FOLDED INTO `directories_skipped`. One is a place this checker chose not to
        # look; the other is a file a run left behind when it died. A reader repairs those
        # two facts differently, so a single number for both would be the wrong number
        # twice.
        "write_debris": debris,
        "artifacts_pinned": len(pinned),
        # GONE is counted apart from STALE even though both fail the check. They are
        # different repairs -- a stale artifact is rebuilt, a gone input is FOUND -- and
        # collapsing them printed "1 STALE" over an artifact whose line said GONE.
        "ok": sum(1 for r in pinned if r["status"] == OK),
        "stale": sum(1 for r in pinned if r["status"] == STALE),
        # ITS OWN COUNT, not folded into `stale`. A stale artifact is rebuilt; an altered
        # one was edited by somebody, and rebuilding it would destroy the edit.
        "altered": sum(1 for r in pinned if r["status"] == ALTERED),
        # HOW MANY COULD BE ASKED AT ALL, because "0 altered" over artifacts that carry
        # no body digest says nothing, and looks exactly like "nothing was tampered
        # with". Every artifact written before this field existed counts here.
        "body_checked": sum(1 for r in pinned if r.get("body_checked")),
        "gone": sum(1 for r in pinned if r["status"] == GONE),
        "unverifiable": sum(1 for r in pinned if r["status"] == UNVERIFIABLE),
        # COUNTED ALONGSIDE THE STATES, not folded into one, because it is not a state: an
        # artifact can be OK and still declare that its pin may understate the run. It is on
        # the summary for the same reason UNVERIFIABLE is — a per-artifact note is easy to
        # scroll past, and the summary line is the one thing every reader reads.
        "partial_pins": sum(1 for r in pinned if r.get("pin_partial")),
        "artifacts": pinned,
    }


def render_report(report: dict[str, typing.Any]) -> str:
    """The text view: one line per artifact, then one line per input that is not OK.

    NAMED FOR WHAT IT RENDERS. `render` collided with `environment.render`, and `__main__`
    imported one of them bare — `render(report)` at the call site gave the reader no clue
    which of the package's renderers was meant, with `show.render_run`, `show.render_project`
    and `show.render_yaml` also in scope.

    An OK input is not listed. A check whose passing output is proportional to the size of
    the corpus is a check whose output nobody reads, and the count in the summary already
    says how many passed.
    """
    out = []
    for art in report["artifacts"]:
        # THE CHAIN, BECAUSE TRANSITIVITY IS CONDITIONAL AND WAS INVISIBLE. `pins` and
        # `scripts` were computed, carried in the report and emitted in `--format json`, and
        # the text view — the one a person reads — dropped both. So the single fact that
        # decides whether an OK covers the whole lineage or only one generation was the one
        # fact the reader could not see. `[step2]` is one pin block; `[step2 ← step1]` is an
        # inherited chain. Printed for EVERY artifact, not only chained ones, because the
        # informative case is the SHORT one: a reader who expects transitivity needs to see
        # that this artifact has none.
        chain = " ← ".join(f"{s!r}" for s in art.get("scripts") or [])
        suffix = f"  [{chain}]" if chain else ""
        out.append(f"{art['status']:12} {art['artifact']}{suffix}")
        for note in art.get("pin_truncated", []):
            out.append(f"             !! pin {note}")
        for via in art.get("pin_partial", []):
            out.append(
                f"             !! this pin covers only what {via!r} registered BEFORE "
                f"writing it; the run may have read more"
            )
        for i in art["inputs"]:
            if i["status"] == OK:
                continue
            detail = i.get("reason") or f"pinned {i['pinned']}, now {i.get('found', '?')}"
            out.append(f"             {i['status']:12} {i['name']}  ({detail})  via {i['via']!r}")
    # THE EMISSION POINT OF THIS PAGE [Audit M, escape-1]. The live channel is the
    # artifact's OWN FILENAME, read off the disk by the walk: a newline in it forges a
    # standalone `OK  out/clean.tsv` verdict line inside a page whose real verdict is STALE
    # and whose exit code is 1 — reproduced. `i['name']` is already escaped at WRITE time by
    # `run._safe_for_pin`, and `via`/`scripts` go through `{!r}`, so this covers the one
    # channel that is live today AND every field this page gains later.
    #
    # THIS PAGE IS THE ONE THE SHIPPED ACTION PRINTS: `action.yml:59` runs
    # `python -m runprov verify $root` inside `echo "::group::runprov verify"`, and
    # `.pre-commit-hooks.yaml:30` runs it too.
    return "\n".join(printable_lines(out)) + ("\n" if out else "")
