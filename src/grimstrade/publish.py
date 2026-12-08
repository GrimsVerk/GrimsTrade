"""Private record files (data-exit-1; docs/data-sources.md, "The runner's data path").

Dormant until the Actions secret `MARKETDATA_API_KEY` is set (`marketdata.key`). With it set, the
daily job keeps the record files that hold vendor numbers (`PRIVATE`: the bars, the stored
distributions, the revision log) out of the public `paper-trail` branch from that day on: the
vendors' licences allow storing their data for our own use, not republishing it. What the
branch gets instead, per private file, is `data/digests/<file>.sha256`: one keyed SHA-256
(HMAC) per line added since the switch, in order, append-only. Keyed, with a random key that
lives only in the private store (`KEY`), because a plain hash of a public price row could be
checked against the vendor's data by anyone holding it, and a licence may count that as data
"that can be used to identify" the vendor's (docs/data-sources.md). The lines themselves live
in a private store (`--private DIR`, an Actions cache of this repo, like the hourly-bar store;
nobody outside can download it).

A day in the job, with the secret set:
1. `overlay`: before the run, put the private lines back under the record checkout. Refused
   (exit 2, nothing written) unless each private file starts with the public file as it is on
   the branch and its further lines hash, in order, to the digests on the branch: a store that
   is missing, short or changed stops the record instead of being believed. Lines past the
   digests (a run whose push failed after the store was saved) are dropped: no digest vouches
   for them, and the next fetch brings those days again.
2. The run, unchanged, on the full record (every check and replay sees every bar).
3. `split`: copy each private file into the store, append the digests of its new lines, and
   put the public file back as the branch has it, so the commit adds digests, never vendor rows.
4. `guard`, in the commit step: refuses to let a commit through while any private file differs
   from the branch's version.

The files on the branch stop growing on the switch day and stay as they are (their history is
not rewritten). Without the secret none of this runs.
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import secrets
import shutil
import subprocess
import sys
from collections.abc import Iterable
from pathlib import Path

from grimstrade import data

DIGESTS = Path("data/digests")
KEY = Path("digest.key")  # in the private store only: the HMAC key, 64 hex digits


def private_paths(symbols: Iterable[str] = data.UNIVERSE) -> list[Path]:
    """The record files that hold vendor numbers: kept off the public branch in private mode."""
    bars = [data.bars_path(Path(), s) for s in symbols]
    return [*bars, data.DIVIDENDS, data.REVISIONS]


PRIVATE = private_paths()


class StoreRefused(Exception):
    """The private store can't be believed or used; the record must not run on it."""


def digest_path(rel: Path) -> Path:
    return DIGESTS / f"{rel.as_posix().replace('/', '__')}.sha256"


def line_digests(text: bytes, key: bytes) -> list[str]:
    """One HMAC-SHA-256 (hex) per line of `text`, the newline left out. `text` must end with
    one."""
    if text and not text.endswith(b"\n"):
        raise StoreRefused("a private file ends inside a line (a write cut short)")
    return [hmac.new(key, line, hashlib.sha256).hexdigest() for line in text.split(b"\n")[:-1]]


def store_key(root: Path, private: Path, paths: Iterable[Path], create: bool) -> bytes:
    """The private store's HMAC key. Made (with `create`) only while the record has no digest
    at all; a missing key once digests exist means the store was lost: StoreRefused."""
    path = private / KEY
    if path.exists():
        text = path.read_text().strip()
        if len(text) != 64:
            raise StoreRefused("the private store's digest key is not 64 hex digits")
        return bytes.fromhex(text)
    if any(_digests(root, rel) for rel in paths):
        raise StoreRefused("the private store has no digest key, yet the record lists digests")
    if not create:
        return b""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(secrets.token_hex(32) + "\n")
    return bytes.fromhex(path.read_text().strip())


def _read(path: Path) -> bytes:
    return path.read_bytes() if path.exists() else b""


def _digests(root: Path, rel: Path) -> list[str]:
    return _read(root / digest_path(rel)).decode().split()


def published(root: Path, rel: Path) -> bytes:
    """`rel` as the record branch's newest commit has it (b"" if absent there)."""
    out = subprocess.run(
        ["git", "--no-replace-objects", "show", f"HEAD:{rel.as_posix()}"],
        cwd=root,
        capture_output=True,
        check=False,
    )
    return out.stdout if out.returncode == 0 else b""


def overlay(root: Path, private: Path, paths: Iterable[Path] = PRIVATE) -> dict[str, int]:
    """Step 1: put the private lines back under `root`. Returns {file: private lines used}.
    Raises StoreRefused (before writing anything) when the store does not match the digests."""
    paths = list(paths)
    key = store_key(root, private, paths, create=False)
    plan: list[tuple[Path, bytes]] = []
    used: dict[str, int] = {}
    for rel in paths:
        public, digests = _read(root / rel), _digests(root, rel)
        mine = private / rel
        if not mine.exists():
            if digests:
                raise StoreRefused(f"{rel}: the private store has no copy, yet the record "
                                   f"lists {len(digests)} digests for it")  # fmt: skip
            continue
        text = mine.read_bytes()
        if not text.startswith(public):
            raise StoreRefused(f"{rel}: the private copy does not continue the public file")
        extra = text[len(public) :]
        have = line_digests(extra, key)
        if have[: len(digests)] != digests:
            if len(have) < len(digests):
                raise StoreRefused(f"{rel}: the private copy has {len(have)} lines past the "
                                   f"public file, the record lists {len(digests)}")  # fmt: skip
            bad = next(i for i, (a, b) in enumerate(zip(have, digests, strict=False)) if a != b)
            raise StoreRefused(f"{rel}: private line {bad + 1} past the public file does not "
                               "match its digest")  # fmt: skip
        keep = b"".join(line + b"\n" for line in extra.split(b"\n")[: len(digests)])
        plan.append((rel, public + keep))
        used[rel.as_posix()] = len(digests)
    for rel, text in plan:
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_bytes(text)
    return used


def split(root: Path, private: Path, paths: Iterable[Path] = PRIVATE) -> dict[str, int]:
    """Step 3: move the private lines out from under `root` into `private` and append their
    digests. Returns {file: new lines}. Raises StoreRefused if a file no longer starts with the
    branch's version, or a digest file would change other than by growing."""
    paths = list(paths)
    key = store_key(root, private, paths, create=True)
    out: dict[str, int] = {}
    for rel in paths:
        work = root / rel
        if not work.exists():
            continue
        text, public = work.read_bytes(), published(root, rel)
        if not text.startswith(public):
            raise StoreRefused(f"{rel}: the run changed lines the branch already has")
        digests = line_digests(text[len(public) :], key)
        old = _digests(root, rel)
        if digests[: len(old)] != old:
            raise StoreRefused(f"{rel}: the private lines no longer match their digests")
        if len(digests) > len(old):
            dest = root / digest_path(rel)
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("a") as f:
                f.write("".join(d + "\n" for d in digests[len(old) :]))
        out[rel.as_posix()] = len(digests) - len(old)
        (private / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(work, private / rel)
        if public:
            work.write_bytes(public)
        else:
            work.unlink()
    return out


def guard(root: Path, paths: Iterable[Path] = PRIVATE) -> list[str]:
    """Step 4: the private files that differ from the branch's version (must be none)."""
    return [rel.as_posix() for rel in paths if _read(root / rel) != published(root, rel)]


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("step", choices=["overlay", "split", "guard"])
    p.add_argument("--root", type=Path, default=Path("trail"))
    p.add_argument("--private", type=Path, default=Path("private"))
    args = p.parse_args(argv)
    try:
        if args.step == "overlay":
            print(f"private store: {overlay(args.root, args.private)}")
        elif args.step == "split":
            print(f"private lines moved out, digests added: {split(args.root, args.private)}")
        elif left := guard(args.root):
            print(f"REFUSING TO COMMIT: private files differ from the branch: {left}")
            sys.exit(2)
    except StoreRefused as e:
        print(f"REFUSING: {e} (docs/data-sources.md, 'The runner's data path')", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
