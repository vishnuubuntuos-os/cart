#!/usr/bin/env python3
"""
Back up the entire project into a single timestamped .zip and log every
backup to BACKUP_LOG.md in the backup folder.

    python backup.py                # zip without stopping the server (default)
    python backup.py --stop-server  # stop matching project server first (Linux only)
    python backup.py -o /media/usb  # write the zip somewhere else
    python backup.py --list         # list existing backups

The backup is a FULL copy meant for restoring — it includes db.sqlite3,
media/, logs/ and .env. Only regenerable junk (__pycache__, *.pyc, venv/,
.git/, staticfiles/) is left out.

After every successful backup, one line is appended to BACKUP_LOG.md in the
backup folder so you always know what each zip contains and what changed.

Stdlib only — no pip install required.
"""
import argparse
import os
import signal
import socket
import subprocess
import sys
import time
import zipfile
from datetime import datetime
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
PROJECT_NAME = PROJECT_DIR.name
DEFAULT_OUT_DIR = PROJECT_DIR.parent / f'{PROJECT_NAME}-backups'
SERVER_PORT = 8888

SKIP_DIRS = {
    '__pycache__', '.git', '.hg', '.svn',
    'venv', 'env', '.venv', 'runvenv', 'winvenv', 'node_modules',
    '.mypy_cache', '.pytest_cache', '.ruff_cache', '.tox',
    'staticfiles', '.idea', '.vscode', '.kiro',
}
SKIP_FILE_PATTERNS = ('*.pyc', '*.pyo', '*.swp', '*.swo', '*~',
                      '.DS_Store', 'Thumbs.db', '*.sqlite3-journal')

SERVER_SIGNATURES = (
    ('manage.py', 'runserver'),
    ('gunicorn', 'lakrish_mart'),
    ('daphne', 'lakrish_mart'),
    ('uvicorn', 'lakrish_mart'),
)


# ── git helpers ───────────────────────────────────────────────────────────────

def _git(*args):
    """Run a git command and return stdout, or '' on failure."""
    try:
        result = subprocess.run(
            ['git', '-C', str(PROJECT_DIR)] + list(args),
            capture_output=True, text=True, timeout=15
        )
        return result.stdout.strip()
    except Exception:
        return ''


def git_commit_hash():
    return _git('rev-parse', '--short', 'HEAD') or 'unknown'


def git_commit_subject():
    return _git('log', '-1', '--format=%s') or 'unknown'


def git_branch():
    return _git('rev-parse', '--abbrev-ref', 'HEAD') or 'unknown'


def git_status_summary():
    """'clean' if nothing uncommitted, else 'N uncommitted change(s)'."""
    status = _git('status', '--porcelain')
    if not status:
        return 'clean'
    lines = [l for l in status.splitlines() if l.strip()]
    return f'{len(lines)} uncommitted change(s)'


def git_log_since(since_hash):
    """One-line git log from since_hash to HEAD. Empty if no previous backup."""
    if not since_hash or since_hash == 'unknown':
        return []
    log = _git('log', f'{since_hash}..HEAD', '--oneline', '--no-merges')
    return [l.strip() for l in log.splitlines() if l.strip()]


def git_uncommitted_files():
    """List of uncommitted file paths (max 20)."""
    status = _git('status', '--porcelain')
    if not status:
        return []
    files = []
    for line in status.splitlines():
        line = line.strip()
        if line:
            files.append(line)
    return files[:20]


# ── read/write the log ────────────────────────────────────────────────────────

LOG_FILE = 'BACKUP_LOG.md'


def _last_backup_hash(log_path: Path):
    """Read the git hash from the most recent entry in BACKUP_LOG.md."""
    if not log_path.exists():
        return None
    for line in reversed(log_path.read_text(encoding='utf-8').splitlines()):
        if line.startswith('- **Git commit:**'):
            # Line format: - **Git commit:** `abc1234` — subject
            part = line.split('`')
            if len(part) >= 2:
                return part[1].strip()
    return None


def write_log_entry(out_dir: Path, zip_name: str, file_count: int,
                    zip_size_bytes: int, raw_bytes: int):
    """Append one entry to BACKUP_LOG.md."""
    log_path = out_dir / LOG_FILE
    now = datetime.now()
    commit = git_commit_hash()
    subject = git_commit_subject()
    branch = git_branch()
    status = git_status_summary()

    # What changed since the previous backup
    prev_hash = _last_backup_hash(log_path)
    changes = git_log_since(prev_hash)
    uncommitted = git_uncommitted_files() if status != 'clean' else []

    def human(n):
        for unit in ('B', 'KB', 'MB', 'GB'):
            if n < 1024 or unit == 'GB':
                return f'{n:.0f} {unit}' if unit == 'B' else f'{n:.1f} {unit}'
            n /= 1024

    lines = []

    # First backup: write the header
    if not log_path.exists():
        lines += [
            f'# Backup Log — {PROJECT_NAME}',
            '',
            'One entry per backup, newest at the bottom. '
            'Each entry records what git commit the backup captured '
            'and what changed since the previous backup.',
            '',
            '---',
            '',
        ]

    lines += [
        f'## {now.strftime("%Y-%m-%d %H:%M:%S")} — `{zip_name}`',
        '',
        f'- **File:** `{zip_name}`',
        f'- **Size:** {human(zip_size_bytes)} ({human(raw_bytes)} uncompressed, '
        f'{file_count} files)',
        f'- **Git commit:** `{commit}` — {subject}',
        f'- **Branch:** `{branch}`',
        f'- **Working tree:** {status}',
    ]

    if changes:
        lines.append(f'- **Commits since last backup ({len(changes)}):**')
        for c in changes:
            lines.append(f'  - {c}')
    elif prev_hash:
        lines.append('- **Commits since last backup:** none (same commit as previous backup)')
    else:
        lines.append('- **Commits since last backup:** first backup — full project captured')

    if uncommitted:
        lines.append(f'- **Uncommitted files ({len(uncommitted)}):**')
        for f in uncommitted:
            lines.append(f'  - `{f}`')

    lines += ['', '---', '']

    with open(log_path, 'a', encoding='utf-8') as fh:
        fh.write('\n'.join(lines) + '\n')

    return log_path


# ── server stop ───────────────────────────────────────────────────────────────

def _iter_processes():
    proc = Path('/proc')
    if not proc.is_dir():
        return
    for entry in proc.iterdir():
        if not entry.name.isdigit():
            continue
        pid = int(entry.name)
        try:
            raw = (entry / 'cmdline').read_bytes()
        except (OSError, PermissionError):
            continue
        cmdline = raw.replace(b'\0', b' ').decode('utf-8', 'replace').strip()
        if not cmdline:
            continue
        try:
            cwd = os.readlink(entry / 'cwd')
        except (OSError, PermissionError):
            cwd = ''
        yield pid, cmdline, cwd


def find_server_pids():
    me = os.getpid()
    found = []
    for pid, cmdline, cwd in _iter_processes():
        if pid == me:
            continue
        if not any(all(word in cmdline for word in sig) for sig in SERVER_SIGNATURES):
            continue
        if cwd == str(PROJECT_DIR) or str(PROJECT_DIR) in cmdline:
            found.append((pid, cmdline))
    return found


def port_in_use(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.4)
        return sock.connect_ex(('127.0.0.1', port)) == 0


def _alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def stop_server():
    targets = find_server_pids()
    if not targets:
        if port_in_use(SERVER_PORT):
            print(f'  ! something is still listening on port {SERVER_PORT} '
                  f'but it is not this project — leaving it alone')
        else:
            print('  server not running')
        return []
    for pid, cmdline in targets:
        print(f'  stopping pid {pid}: {cmdline[:70]}')
        try:
            os.kill(pid, signal.SIGTERM)
        except (ProcessLookupError, PermissionError) as exc:
            print(f'    could not signal pid {pid}: {exc}')
    deadline = time.time() + 5
    while time.time() < deadline:
        if not any(_alive(pid) for pid, _ in targets):
            break
        time.sleep(0.2)
    for pid, _ in targets:
        if _alive(pid):
            print(f'    pid {pid} ignored SIGTERM — sending SIGKILL')
            try:
                os.kill(pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass
    time.sleep(0.3)
    if port_in_use(SERVER_PORT):
        print(f'  ! port {SERVER_PORT} is still busy')
    else:
        print(f'  server stopped, port {SERVER_PORT} free')
    return targets


# ── sqlite checkpoint ─────────────────────────────────────────────────────────

def checkpoint_sqlite():
    db = PROJECT_DIR / 'db.sqlite3'
    if not db.exists():
        return
    try:
        import sqlite3
        conn = sqlite3.connect(str(db))
        conn.execute('PRAGMA wal_checkpoint(TRUNCATE);')
        conn.close()
        print('  database checkpointed')
    except Exception as exc:
        print(f'  ! could not checkpoint database ({exc}) — zipping as-is')


# ── zip ───────────────────────────────────────────────────────────────────────

def should_skip_file(path: Path):
    return any(path.match(pattern) for pattern in SKIP_FILE_PATTERNS)


def collect_files(out_dir: Path):
    files = []
    for root, dirnames, filenames in os.walk(PROJECT_DIR):
        root_path = Path(root)
        dirnames[:] = [
            d for d in dirnames
            if d not in SKIP_DIRS and (root_path / d).resolve() != out_dir
        ]
        dirnames.sort()
        for filename in sorted(filenames):
            full = root_path / filename
            if should_skip_file(full) or not full.is_file() or full.is_symlink():
                continue
            files.append((full, full.relative_to(PROJECT_DIR)))
    return files


def human(size):
    for unit in ('B', 'KB', 'MB', 'GB'):
        if size < 1024 or unit == 'GB':
            return f'{size:.0f} {unit}' if unit == 'B' else f'{size:.1f} {unit}'
        size /= 1024


def make_zip(out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime('%Y-%m-%d_%H%M%S')
    label = f'{PROJECT_NAME}_{stamp}'
    zip_path = out_dir / f'{label}.zip'
    files = collect_files(out_dir.resolve())
    raw_bytes = sum(f.stat().st_size for f, _ in files)
    print(f'  {len(files)} files, {human(raw_bytes)} uncompressed')
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for i, (full, rel) in enumerate(files, 1):
            zf.write(full, arcname=str(Path(label) / rel))
            if i % 250 == 0:
                print(f'    ...{i}/{len(files)}')
    return zip_path, len(files), raw_bytes


def verify(zip_path: Path, expected_count):
    with zipfile.ZipFile(zip_path) as zf:
        bad = zf.testzip()
        if bad is not None:
            return f'CORRUPT — first bad entry: {bad}'
        if len(zf.namelist()) != expected_count:
            return f'entry count mismatch: {len(zf.namelist())} != {expected_count}'
    return None


def list_backups(out_dir: Path):
    if not out_dir.is_dir():
        print(f'No backups yet in {out_dir}')
        return
    zips = sorted(out_dir.glob(f'{PROJECT_NAME}_*.zip'))
    if not zips:
        print(f'No backups yet in {out_dir}')
        return
    print(f'\nBackups in {out_dir}:')
    for path in zips:
        when = datetime.fromtimestamp(path.stat().st_mtime).strftime('%Y-%m-%d %H:%M')
        print(f'  {path.name:<45} {human(path.stat().st_size):>10}   {when}')
    print(f'  ({len(zips)} total — nothing is auto-deleted)')
    log_path = out_dir / LOG_FILE
    if log_path.exists():
        print(f'  Change log: {log_path}')


# ── main ──────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description='Zip this whole project for backup.')
    parser.add_argument('-o', '--out-dir', default=str(DEFAULT_OUT_DIR),
                        help=f'where to write the zip (default: {DEFAULT_OUT_DIR})')
    parser.add_argument('--stop-server', action='store_true',
                        help='stop this project server before zipping (Linux only)')
    parser.add_argument('--keep-running', action='store_true',
                        help='legacy no-op — server is left running by default')
    parser.add_argument('--list', action='store_true',
                        help='list existing backups and exit')
    args = parser.parse_args()

    out_dir = Path(args.out_dir).expanduser().resolve()

    if args.list:
        list_backups(out_dir)
        return 0

    print(f'Backing up {PROJECT_DIR}')
    print(f'  git: {git_branch()} @ {git_commit_hash()} — {git_commit_subject()}')
    print(f'  working tree: {git_status_summary()}')

    print('\n[1/5] Server')
    if args.stop_server:
        stop_server()
    else:
        print('  leaving the server running (use --stop-server for an offline backup)')

    print('\n[2/5] Database')
    checkpoint_sqlite()

    print('\n[3/5] Archiving')
    started = time.time()
    zip_path, count, raw_bytes = make_zip(out_dir)

    print('\n[4/5] Verifying')
    problem = verify(zip_path, count)
    if problem:
        print(f'  ! {problem}')
        print(f'\nFAILED — {zip_path} is not trustworthy. Kept for inspection.')
        return 1

    size = zip_path.stat().st_size
    saved = (1 - size / raw_bytes) * 100 if raw_bytes else 0
    print(f'  ok — {count} entries readable')

    print('\n[5/5] Logging')
    log_path = write_log_entry(out_dir, zip_path.name, count, size, raw_bytes)
    print(f'  logged to {log_path}')

    print(f'\nDone in {time.time() - started:.1f}s')
    print(f'  {zip_path}')
    print(f'  {human(size)}  ({saved:.0f}% smaller than the {human(raw_bytes)} original)')

    list_backups(out_dir)
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print('\nInterrupted.')
        sys.exit(130)
