"""Filesystem session index: versioned manifests, Markdown handoffs, append-only events.

Layout under the state root:
  manifests/<id>.json   one manifest per session, replaced atomically
  handoffs/<id>.md      user-authored handoff
  events/<id>/*.json    immutable event files with unique names
  locks/<id>.lock       per-session flock
  text/<id>.md          the readable transcript (rendered, secrets masked); what `show` prints
  sources.json          last scan result per native source
Temporary files start with '.' and are ignored by readers.
"""
import contextlib
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import time
import uuid

VERSION = 1
ID_RE = re.compile(r'^[a-z]+-[0-9a-f]{20}$')
MAX_HANDOFF = 64 * 1024


class RevisionConflict(Exception):
    pass


def default_root():
    return Path(os.environ.get('AI_SESSION_STATE') or Path.home() / '.local/state/raspy/sessions')


# The last second of the year 9999: a later time is no time of a session. A record comes from the
# files of each indexed home, also the home of an agent, so its time is not trusted.
LAST_SECOND = 253402300799.0


def stamp(value):
    """The time of a record as seconds since 1970, or 0 when the value is not a time. Claude Code
    and Pi write ISO text; Codex writes a number of seconds (or of milliseconds). A value that is
    not finite or is after the year 9999 is not a time: the time functions of the system refuse it."""
    if isinstance(value, str) and re.fullmatch(r'[0-9]+(\.[0-9]+)?', value.strip()):
        value = float(value)
    seconds = 0.0
    if isinstance(value, str):
        try:
            parsed = datetime.fromisoformat(value.strip().replace('Z', '+00:00'))
            seconds = (parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)).timestamp()
        except (ValueError, OverflowError):
            return 0.0
    elif isinstance(value, (int, float)) and not isinstance(value, bool) and value > 0:
        try:
            seconds = value / 1000 if value > 1e11 else float(value)
        except OverflowError:   # an integer too large for a float
            return 0.0
    return seconds if 0 < seconds <= LAST_SECOND else 0.0


def iso(value):
    """The time of a record as ISO text in UTC, or '' when the value is not a time."""
    seconds = stamp(value)
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(seconds)) if seconds else ''


def session_id(runtime, store, native_id):
    digest = hashlib.sha256(f'{runtime}\0{store}\0{native_id}'.encode()).hexdigest()[:20]
    return f'{runtime}-{digest}'


def check_id(sid):
    if not isinstance(sid, str) or not ID_RE.match(sid):
        raise ValueError(f'invalid session id: {sid!r}')
    return sid


class Store:
    def __init__(self, root=None):
        self.root = Path(root) if root else default_root()
        # Owner-only by mode; the group (each user's own, with no other member) is readable so that a
        # read grant the owner gives by ACL (Assistant reading the owner's index for hours) takes effect: a
        # mode with no group bits sets the ACL mask to nothing and cancels every grant.
        for sub in ('manifests', 'handoffs', 'events', 'locks', 'text'):
            (self.root / sub).mkdir(parents=True, exist_ok=True, mode=0o750)
        os.chmod(self.root, 0o750)

    def _write_atomic(self, path, data):
        tmp = path.parent / f'.{path.name}.{os.getpid()}.{uuid.uuid4().hex}.tmp'
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o640)
        try:
            with os.fdopen(fd, 'w') as handle:
                handle.write(data)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(tmp, path)
        finally:
            with contextlib.suppress(FileNotFoundError):
                os.unlink(tmp)

    @contextlib.contextmanager
    def lock(self, sid):
        fd = os.open(self.root / 'locks' / f'{check_id(sid)}.lock', os.O_RDWR | os.O_CREAT, 0o600)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            yield
        finally:
            os.close(fd)

    def get(self, sid):
        path = self.root / 'manifests' / f'{check_id(sid)}.json'
        try:
            data = json.loads(path.read_text())
        except (FileNotFoundError, ValueError):
            return None
        return data if data.get('version') == VERSION else None

    def all(self):
        out = []
        for path in sorted((self.root / 'manifests').glob('*.json')):
            if path.name.startswith('.') or not ID_RE.match(path.stem):
                continue
            item = self.get(path.stem)
            if item:
                out.append(item)
        return out

    def put(self, manifest, expect_revision=None):
        """Write under the caller's lock; bumps revision, fails on a stale expectation."""
        current = self.get(manifest['id'])
        revision = current['revision'] if current else 0
        if expect_revision is not None and expect_revision != revision:
            raise RevisionConflict(f'revision is {revision}, expected {expect_revision}')
        manifest = dict(manifest, version=VERSION, revision=revision + 1)
        self._write_atomic(self.root / 'manifests' / f"{manifest['id']}.json",
                           json.dumps(manifest, indent=2, sort_keys=True) + '\n')
        return manifest

    def event(self, sid, kind, **fields):
        folder = self.root / 'events' / check_id(sid)
        folder.mkdir(exist_ok=True, mode=0o700)
        name = f'{time.time_ns():020d}-{os.getpid()}-{uuid.uuid4().hex[:12]}.json'
        self._write_atomic(folder / name,
                           json.dumps(dict(fields, kind=kind, at=time.time()), sort_keys=True) + '\n')

    def events(self, sid):
        folder = self.root / 'events' / check_id(sid)
        return [json.loads(p.read_text()) for p in sorted(folder.glob('[0-9]*.json'))] if folder.is_dir() else []

    def read_handoff(self, sid):
        path = self.root / 'handoffs' / f'{check_id(sid)}.md'
        return path.read_text() if path.exists() else None

    def write_handoff(self, sid, text, expect_revision):
        if len(text.encode()) > MAX_HANDOFF:
            raise ValueError(f'handoff exceeds {MAX_HANDOFF} bytes')
        with self.lock(sid):
            manifest = self.get(sid)
            if manifest is None:
                raise KeyError(sid)
            manifest = self.put(dict(manifest, has_handoff=True), expect_revision)
            self._write_atomic(self.root / 'handoffs' / f'{sid}.md', text)
            self.event(sid, 'handoff', revision=manifest['revision'])
            return manifest

    def read_text(self, sid):
        path = self.root / 'text' / f'{check_id(sid)}.md'
        return path.read_text() if path.exists() else None

    def write_text(self, sid, text):
        self._write_atomic(self.root / 'text' / f'{check_id(sid)}.md', text)

    def sources(self):
        try:
            return json.loads((self.root / 'sources.json').read_text())
        except (FileNotFoundError, ValueError):
            return {}

    def save_sources(self, data):
        self._write_atomic(self.root / 'sources.json', json.dumps(data, indent=2, sort_keys=True) + '\n')
