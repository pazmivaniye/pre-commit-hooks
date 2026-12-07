#!/usr/bin/env python3
"""Mark lines longer than 80 characters."""

__all__ = ['main']

import signal as _signal
import sys as _sys
import typing as _typing

_max_len = 80
_tab_len = 8

def _cout(msg: str, /) -> None:
    """Write to stdout and flush.

    Parameters
    ----------
    msg : str
        Message to write.
    """
    print(msg, flush = True)

def _cerr(msg: str, /) -> None:
    """Write to stderr and flush.

    Parameters
    ----------
    msg : str
        Message to write.
    """
    print(msg, file = _sys.stderr, flush = True)

def main(args: _typing.Sequence[str] | None = None, /) -> int:
    """Run main.

    Parameters
    ----------
    args : Sequence[str] | None
        Command-line argument overrides. Defaults to `None`.

    Returns
    -------
    int
        Zero on success, nonzero on failure.
    """
    if args is None:
        args = _sys.argv[1:]
    if not args:
        return 0
    if args[0] in ['-v', '--verbose']:
        verbose = True
        paths = args[1:]
        _cout('Checking %i files for overlong lines'%(len(paths)))
    else:
        verbose = False
        paths = args
    failed = False
    for path in paths:
        if verbose:
            _cout('Checking "%s"'%(path))
        with open(path) as in_file:
            num = 0
            for line in in_file:
                num += 1
                line = line[0:-1]
                cur_len = 0
                for n in line:
                    if n == '\t':
                        cur_len += _tab_len
                    else:
                        cur_len += 1
                    if cur_len > _max_len:
                        failed = True
                        fmt = '%s:%i:%s'
                        if len(line) > _max_len + 3:
                            fmt += '...'
                            line = line[0:_max_len]
                        _cerr(fmt%(path, num, line))
                        break
    return int(failed)

if __name__ == '__main__':
    if hasattr(_signal, 'SIGPIPE'):
        _signal.signal(_signal.SIGPIPE, _signal.SIG_DFL)
    raise SystemExit(main())
