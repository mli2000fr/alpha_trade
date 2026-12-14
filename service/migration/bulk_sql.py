"""Bounded streaming for the full single-schema mysqldump format only.

Keep original bytes and ordering. Never change server globals, durability,
table locks or constraints. Only batch consecutive extended INSERTs bracketed
by the standard mysqldump data section in the default delimiter mode.
"""
from concurrent.futures import ThreadPoolExecutor
import re

BLOCK = 1024 * 1024
MAX_LINE = 2 * BLOCK
MAX_BYTES = 16 * BLOCK
MAX_STATEMENTS = 128
LOCK = re.compile(rb'LOCK TABLES (\x60[A-Za-z0-9_$]{1,64}\x60) WRITE;')
BEGIN_BATCH = b'SET @alpha_restore_ac=@@SESSION.autocommit;\nSET SESSION autocommit=0;\n'
END_BATCH = b'COMMIT;\nSET SESSION autocommit=@alpha_restore_ac;\n'


def grouped_lines(raw):
    """Pairs (output, original length). Never split a statement to inject a commit."""
    delimiter_ok = True
    previous_lock = prefix = None
    size = count = 0
    while line := raw.readline(MAX_LINE):
        complete = line.endswith(b'\n')
        # Only the small control lines need stripping, not multi-MB data.
        marker = line.rstrip(b'\r\n') if complete and len(line) < 256 else b''
        if (prefix and complete and line.startswith(prefix)
                and line.endswith((b');\n', b');\r\n'))):
            if count and (size + len(line) > MAX_BYTES or count >= MAX_STATEMENTS):
                yield b'COMMIT;\n', 0
                size = count = 0
            elif not count:
                yield BEGIN_BATCH, 0
            count += 1
            size += len(line)
            yield line, len(line)
            continue

        if count:
            yield END_BATCH, 0
            size = count = 0
        prefix = None
        if line[:10].upper().startswith(b'DELIMITER '):
            delimiter_ok = marker.upper() == b'DELIMITER ;'
        if previous_lock and marker == b'/*!40000 ALTER TABLE '+previous_lock+b' DISABLE KEYS */;':
            prefix = b'INSERT INTO '+previous_lock+b' VALUES ('
        lock = LOCK.fullmatch(marker) if delimiter_ok else None
        previous_lock = lock[1] if lock else None
        yield line, len(line)
        # Oversized records bypass batching, including every continuation chunk.
        while not complete:
            line = raw.readline(MAX_LINE)
            if not line:
                break
            complete = line.endswith(b'\n')
            yield line, len(line)
    if count:
        yield END_BATCH, 0


def blocks(raw):
    parts = []
    size = 0
    for part, consumed in grouped_lines(raw):
        parts.append(part)
        size += consumed
        if size >= BLOCK:
            yield b''.join(parts), size
            parts.clear()
            size = 0
    if parts:
        yield b''.join(parts), size


def pump(raw, sink, check, report):
    # At most one read ahead. Join the worker before closing the authenticated
    # source, including on cancellation, decoding failure and broken pipes.
    stream = blocks(raw)
    with ThreadPoolExecutor(max_workers=1, thread_name_prefix='restore-reader') as pool:
        future = pool.submit(next, stream, None)
        while (item := future.result()) is not None:
            check()
            future = pool.submit(next, stream, None)
            block, consumed = item
            sink.write(block)
            report(consumed)

