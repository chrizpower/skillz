"""Open plain and Zstandard rollout files as read-only text streams."""

from contextlib import closing, contextmanager
from io import TextIOWrapper
import subprocess

from zstd_lines import lines


@contextmanager
def rollout_stream(path, *, header_only=False):
    if path.suffix != '.zst':
        with path.open(encoding='utf-8') as stream:
            yield stream
        return
    try:
        from compression import zstd
    except ImportError:
        try:
            process = subprocess.Popen(['zstd', '-dc', '--', str(path)],
                                       stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        except FileNotFoundError:
            with closing(lines(path)) as stream:
                yield stream
            return
        try:
            with TextIOWrapper(process.stdout, encoding='utf-8') as stream:
                yield stream
            if not header_only and process.wait():
                raise OSError('Zstandard decompression failed')
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()
    else:
        try:
            with zstd.open(path, 'rt', encoding='utf-8') as stream:
                yield stream
        except (zstd.ZstdError, EOFError) as error:
            raise OSError('Zstandard decompression failed') from error
