"""Stream rollout lines through the system Zstandard library."""

import ctypes as c
from ctypes.util import find_library


class Buffer(c.Structure):
    _fields_ = [('data', c.c_void_p), ('size', c.c_size_t), ('pos', c.c_size_t)]


def lines(path):
    try:
        lib = c.CDLL(find_library('zstd') or 'libzstd.so.1')
    except OSError as error:
        raise OSError('Zstandard support unavailable') from error

    def bind(name, result, *args):
        fn = getattr(lib, 'ZSTD_' + name)
        fn.restype = result
        fn.argtypes = args
        return fn

    create = bind('createDStream', c.c_void_p)
    free = bind('freeDStream', c.c_size_t, c.c_void_p)
    init = bind('initDStream', c.c_size_t, c.c_void_p)
    decode = bind('decompressStream', c.c_size_t, c.c_void_p, c.POINTER(Buffer), c.POINTER(Buffer))
    failed = bind('isError', c.c_uint, c.c_size_t)
    decoder = create()
    if not decoder:
        raise OSError('Zstandard allocation failed')
    try:
        if failed(init(decoder)):
            raise OSError('Zstandard initialization failed')
        out = c.create_string_buffer(131072)
        pending = bytearray()
        remaining = 1
        with path.open('rb') as stream:
            while chunk := stream.read(131072):
                data = c.create_string_buffer(chunk)
                source = Buffer(c.addressof(data), len(chunk), 0)
                while source.pos < source.size:
                    dest = Buffer(c.addressof(out), len(out), 0)
                    remaining = decode(decoder, c.byref(dest), c.byref(source))
                    if failed(remaining):
                        raise OSError('Zstandard decompression failed')
                    parts = out.raw[:dest.pos].split(b'\n')
                    pending.extend(parts[0])
                    if len(parts) > 1:
                        yield pending.decode() + '\n'
                        for part in parts[1:-1]:
                            yield part.decode() + '\n'
                        pending = bytearray(parts[-1])
            if remaining:
                raise OSError('Incomplete Zstandard frame')
            if pending:
                yield pending.decode()
    finally:
        free(decoder)
