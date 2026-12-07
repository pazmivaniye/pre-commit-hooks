#!/usr/bin/env python3
"""Make sure that each line begins with a multiple of 4 spaces."""

__all__ = ['main']

import io as _io
import re as _re
import signal as _signal
import sys as _sys
import typing as _typing

_modulus = 4
_tab_len = 8

def _cout(msg: str, /) -> None:
    """Write to stdout and flush.

    Parameters
    ----------
    msg : str
        Message to write.
    """
    print(msg, flush = True)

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
        _cout('Checking %i files for simple indentation issues'%(len(paths)))
    else:
        verbose = False
        paths = args
    for path in paths:
        if verbose:
            _cout('Checking "%s"'%(path))
        with open(path) as in_file:
            contents = in_file.read()
        matched = False
        for line in _io.StringIO(contents):
            if _re.match('^\\s+', line):
                matched = True
                break
        if not matched:
            continue
        if verbose:
            _cout('Fixing "%s"'%(path))
        with open(path, 'w') as out_file:
            for line in _io.StringIO(contents):
                spaces = _re.match('^\\s+', line.rstrip('\n'))
                if spaces:
                    num_chars = len(spaces.group())
                    num_spaces = sum(_tab_len if n == '\t' else 1 for n in
                        spaces.group())
                    if num_spaces%_modulus:
                        num_spaces = int(round(num_spaces/_modulus))*_modulus
                    line = ' '*num_spaces + line[num_chars:]
                out_file.write(line)
    return 0

if __name__ == '__main__':
    if hasattr(_signal, 'SIGPIPE'):
        _signal.signal(_signal.SIGPIPE, _signal.SIG_DFL)
    raise SystemExit(main())
