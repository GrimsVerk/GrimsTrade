"""Private datasets by opaque id (P1, P2, P10, ...): their paths, file names and hosts.

Owner rule (2026-12-08): a data source that is not fully free and open is never named in this
public repo. Code refers to it only by its id from the private registry; every folder, file name,
host or other value that would name it lives in `<private_dir>/datasets.toml`, one TOML section
per id (`[P10] index_dir = "..."`). `private_dir` comes from the gitignored `local.toml` (a
relative value is relative to that file; see `local.toml.example`). Paths there are relative to
the cache root. Nothing here prints a value: the errors name only the id and the key.

The daily runner does not use this module.
"""

from __future__ import annotations

import os
import tomllib
from pathlib import Path
from typing import Any

from grimstrade.cache import LOCAL_CONFIG

REGISTRY = "datasets.toml"


class PrivateDataError(SystemExit):
    """The private registry, an id's section or a key is missing (message names id and key)."""


def registry_path(config: Path = LOCAL_CONFIG) -> Path:
    """`<private_dir>/datasets.toml`, `private_dir` from `config` (relative to that file)."""
    if not config.exists():
        raise PrivateDataError(
            f"{config.name} missing: copy local.toml.example and set private_dir"
        )
    with config.open("rb") as f:
        pdir = tomllib.load(f).get("private_dir")
    if not pdir:
        raise PrivateDataError(f"{config.name} has no private_dir (see local.toml.example)")
    return config.parent / os.path.expanduser(str(pdir)) / REGISTRY


def section(pid: str, config: Path = LOCAL_CONFIG) -> dict[str, Any]:
    """The `[pid]` table of the private registry."""
    reg = registry_path(config)
    if not reg.exists():
        raise PrivateDataError(
            f"{REGISTRY} not found in private_dir (set private_dir in local.toml)"
        )
    with reg.open("rb") as f:
        table = tomllib.load(f).get(pid)
    if not isinstance(table, dict):
        raise PrivateDataError(f"{REGISTRY} has no [{pid}] section")
    return table


def value(pid: str, key: str, config: Path = LOCAL_CONFIG) -> Any:
    """One value of the private registry, e.g. `value("P10", "index_dir")`."""
    table = section(pid, config)
    if key not in table:
        raise PrivateDataError(f"{REGISTRY} [{pid}] has no key {key!r}")
    return table[key]


def text(pid: str, key: str, config: Path = LOCAL_CONFIG, **fmt: str) -> str:
    """A string value, with `{name}`-style fields filled from `fmt`."""
    return str(value(pid, key, config)).format(**fmt)
