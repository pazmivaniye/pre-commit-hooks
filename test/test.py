#!/usr/bin/env python3
"""Run tests on each pre-commit hook."""

__all__ = ['main']

import importlib as _importlib
import json as _json
import pathlib as _pathlib
import signal as _signal
import sys as _sys
import typing as _typing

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
    if args:
        _cerr('ValueError: This program does not accept arguments.')
        return 1

    test_dir = _pathlib.Path(__file__).parent.resolve()
    root_dir = test_dir.parent
    src_dir = root_dir / 'src'
    _sys.path.insert(0, str(src_dir))

    with open(test_dir / 'tests.json') as in_file:
        tests = _json.load(in_file)

    temp_dir = test_dir / 'temp'
    _cout('Creating "%s"'%(temp_dir))
    temp_dir.mkdir(exist_ok = True)

    for script_name in tests:
        _cout('Testing hook %s'%(script_name))
        module = _importlib.import_module(script_name)
        paths = []
        for file_name in tests[script_name]['files']:
            paths.append(temp_dir / file_name)
            if tests[script_name]['files'][file_name] is not None:
                _cout('Creating "%s"'%(paths[-1]))
                with open(paths[-1], 'w') as out_file:
                    out_file.write(tests[script_name]['files'][file_name])
        try:
            ret = module.main(['-v'] + [str(n) for n in paths])
        except Exception as e:
            _cerr('%s: Uncaught exception in hook %s: %s'%(type(e).__name__,
                script_name, e))
            return 1
        else:
            if ret != tests[script_name]['ret']:
                _cerr('ValueError: Expected return value %i for hook %s but got'
                    ' %i.'%(tests[script_name]['ret'], script_name, ret))
                return 1

    _cout('Removing "%s"'%(temp_dir))
    for n in temp_dir.iterdir():
        n.unlink()
    temp_dir.rmdir()

    return 0

if __name__ == '__main__':
    if hasattr(_signal, 'SIGPIPE'):
        _signal.signal(_signal.SIGPIPE, _signal.SIG_DFL)
    raise SystemExit(main())
