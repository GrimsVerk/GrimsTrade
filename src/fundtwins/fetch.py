"""Polite, resumable downloads from the US filings site.

The site asks programs to name a contact. The owner's line for that is read from a private file
outside the repository and goes to ``CONTACT_HOSTS`` only, redirects included.

One request at a time, at least ``MIN_GAP`` seconds apart (the site allows ten a second), robots.txt
checked first, and any refusal (401, 403, 429) stops the whole run: we never retry around it.
"""

from __future__ import annotations

import fcntl
import struct
import time
import urllib.error
import urllib.request
import urllib.robotparser
import zlib
from collections.abc import Iterator
from dataclasses import dataclass
from http.client import HTTPMessage
from pathlib import Path
from typing import IO
from urllib.parse import urlsplit

AGENT = "fund-research-client/0.1"
MIN_GAP = 1.0
CHUNK = 1 << 20


CONTACT_HOSTS = {"www.sec.gov", "data.sec.gov"}


class SameHost(urllib.request.HTTPRedirectHandler):
    """Follows a redirect only within the host that was asked, so no header reaches another."""

    def redirect_request(
        self,
        req: urllib.request.Request,
        fp: IO[bytes],
        code: int,
        msg: str,
        headers: HTTPMessage,
        newurl: str,
    ) -> urllib.request.Request | None:
        if urlsplit(newurl).netloc != urlsplit(req.full_url).netloc:
            return None
        return super().redirect_request(req, fp, code, msg, headers, newurl)


_open = urllib.request.build_opener(SameHost).open


class Refused(RuntimeError):
    """The site said no. Stop and tell the owner."""


class Client:
    def __init__(self, contact: Path | None = None, gap: float = MIN_GAP) -> None:
        self.contact = contact.read_text(encoding="utf-8").strip() if contact else ""
        self.gap = gap
        # Shared by every program that uses this contact file, so together they keep to the gap.
        self.clock = contact.with_suffix(".clock") if contact else None
        self.last = 0.0
        self.requests = 0
        self.bytes = 0
        self.robots: dict[str, urllib.robotparser.RobotFileParser] = {}

    def agent(self, url: str) -> str:
        if self.contact and url.startswith("https://") and urlsplit(url).netloc in CONTACT_HOSTS:
            return self.contact
        return AGENT

    def pause(self) -> None:
        """Waits for this request's turn."""
        self.requests += 1
        if self.clock is None:
            time.sleep(max(0.0, self.last + self.gap - time.time()))
            self.last = time.time()
            return
        with self.clock.open("a+") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            f.seek(0)
            last = float(f.read() or 0)
            time.sleep(min(self.gap, max(0.0, last + self.gap - time.time())))
            f.truncate(0)
            f.write(str(time.time()))

    def _open(self, url: str, headers: dict[str, str] | None = None, tries: int = 4) -> bytes:
        for attempt in range(tries):
            self.pause()
            req = urllib.request.Request(
                url, headers={"User-Agent": self.agent(url), **(headers or {})}
            )
            try:
                with _open(req, timeout=120) as r:
                    data: bytes = r.read()
                self.bytes += len(data)
                return data
            except urllib.error.HTTPError as e:
                if e.code in (401, 403, 429):
                    raise Refused(f"{e.code} for {url}") from e
                if e.code == 404 or attempt == tries - 1:
                    raise
            except (urllib.error.URLError, TimeoutError, ConnectionError):
                if attempt == tries - 1:
                    raise
            time.sleep(5 * (attempt + 1))
        raise AssertionError("unreachable")

    def allowed(self, url: str) -> bool:
        host = urlsplit(url).netloc
        if host not in self.robots:
            rp = urllib.robotparser.RobotFileParser()
            try:
                text = self._open(f"https://{host}/robots.txt").decode("utf-8", "replace")
            except urllib.error.HTTPError as e:
                if e.code != 404:
                    raise
                text = ""
            rp.parse(text.splitlines())
            self.robots[host] = rp
        return self.robots[host].can_fetch(AGENT, url)

    def get(self, url: str, headers: dict[str, str] | None = None) -> bytes:
        if not self.allowed(url):
            raise Refused(f"robots.txt disallows {url}")
        return self._open(url, headers)

    def span(self, url: str, start: int, end: int) -> bytes:
        """Bytes ``start``..``end`` inclusive."""
        data = self.get(url, {"Range": f"bytes={start}-{end}"})
        if len(data) != end - start + 1:
            raise OSError(f"asked {end - start + 1} bytes, got {len(data)}: no range support?")
        return data

    def save(self, url: str, path: Path) -> Path:
        """Download once; a finished file is never fetched again."""
        if path.exists():
            return path
        path.parent.mkdir(parents=True, exist_ok=True)
        part = path.with_suffix(path.suffix + ".part")
        part.write_bytes(self.get(url))
        part.rename(path)
        return path


@dataclass(frozen=True)
class Member:
    name: str
    method: int
    packed: int
    size: int
    offset: int


def directory(tail: bytes, total: int) -> tuple[int, int]:
    """(offset, length) of the central directory, from the last bytes of a zip file."""
    i = tail.rfind(b"PK\x05\x06")
    if i < 0:
        raise ValueError("no end-of-directory record")
    length, offset = struct.unpack("<II", tail[i + 12 : i + 20])
    if offset == 0xFFFFFFFF or length == 0xFFFFFFFF:
        j = tail.rfind(b"PK\x06\x06")
        if j < 0:
            raise ValueError("zip64 record out of reach")
        length, offset = struct.unpack("<QQ", tail[j + 40 : j + 56])
    if offset + length > total:
        raise ValueError("directory past the end of the file")
    return offset, length


def members(raw: bytes) -> list[Member]:
    out, i = [], 0
    while raw[i : i + 4] == b"PK\x01\x02":
        method = struct.unpack("<H", raw[i + 10 : i + 12])[0]
        packed, size, n, m, k = struct.unpack("<IIHHH", raw[i + 20 : i + 34])
        offset = struct.unpack("<I", raw[i + 42 : i + 46])[0]
        name = raw[i + 46 : i + 46 + n].decode("utf-8", "replace")
        extra = raw[i + 46 + n : i + 46 + n + m]
        j = 0
        while j + 4 <= len(extra):
            tag, length = struct.unpack("<HH", extra[j : j + 4])
            if tag == 1:
                body, p = extra[j + 4 : j + 4 + length], 0
                if size == 0xFFFFFFFF:
                    size, p = struct.unpack("<Q", body[p : p + 8])[0], p + 8
                if packed == 0xFFFFFFFF:
                    packed, p = struct.unpack("<Q", body[p : p + 8])[0], p + 8
                if offset == 0xFFFFFFFF:
                    offset = struct.unpack("<Q", body[p : p + 8])[0]
            j += 4 + length
        out.append(Member(name, method, packed, size, offset))
        i += 46 + n + m + k
    return out


class RemoteZip:
    """Reads single tables out of a large zip without downloading the rest of it."""

    def __init__(self, client: Client, url: str, total: int) -> None:
        self.client, self.url = client, url
        start = max(0, total - 70_000)
        offset, length = directory(client.span(url, start, total - 1), total)
        self.members = {
            m.name.split("/")[-1].lower(): m
            for m in members(client.span(url, offset, offset + length - 1))
        }

    def _pieces(self, m: Member, piece: int) -> Iterator[bytes]:
        head = self.client.span(self.url, m.offset, m.offset + 29)
        n, k = struct.unpack("<HH", head[26:30])
        pos, end = m.offset + 30 + n + k, m.offset + 30 + n + k + m.packed
        while pos < end:
            stop = min(end, pos + piece)
            yield self.client.span(self.url, pos, stop - 1)
            pos = stop

    def keep(self, name: str, path: Path) -> None:
        """Saves one table still packed, so it can be read later without the network."""
        if path.exists():
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        part = path.with_suffix(".part")
        with part.open("wb") as f:
            for data in self._pieces(self.members[name.lower()], 16 * CHUNK):
                f.write(data)
        part.rename(path)

    def stream(
        self, name: str, piece: int = 16 * CHUNK, kept: Path | None = None
    ) -> Iterator[bytes]:
        m = self.members[name.lower()]
        inflate = zlib.decompressobj(-15) if m.method == 8 else None
        for data in _read(kept) if kept and kept.exists() else self._pieces(m, piece):
            yield inflate.decompress(data) if inflate else data
        if inflate:
            yield inflate.flush()


def _read(path: Path) -> Iterator[bytes]:
    with path.open("rb") as f:
        while data := f.read(CHUNK):
            yield data


def size_of(client: Client, url: str) -> int:
    """Total size from a one-byte range request."""
    if not client.allowed(url):
        raise Refused(f"robots.txt disallows {url}")
    client.pause()
    req = urllib.request.Request(
        url, headers={"User-Agent": client.agent(url), "Range": "bytes=0-0"}
    )
    try:
        with _open(req, timeout=120) as r:
            rng = r.headers.get("Content-Range")
            if rng:
                return int(rng.split("/")[1])
            return int(r.headers["Content-Length"])
    except urllib.error.HTTPError as e:
        if e.code in (401, 403, 429):
            raise Refused(f"{e.code} for {url}") from e
        raise
