"""Starts a program and waits for it. If it stops only because the computer has no memory left (other programs use it), it is started again later. The seeds are fixed, so a repeated stage gives the same numbers. Every other error is returned at once.
again() does the same for one piece of work inside a stage, so that a long stage does not lose the pieces that are done"""
import gc, subprocess, time

SIGNS = ('MemoryError', 'WinError 1455', 'WinError 1450', 'WinError 8]', 'paging file is too small', 'Memory allocation still failed', 'Cannot allocate memory')
CODES = (0xC0000017, 0xC000012D, 0xC0000142)      # Windows: no memory, no room in the paging file, a library could not be loaded
TRIES, PAUSE = 36, 20                             # at most 12 minutes of waiting for one program


def short_of_memory(code, text):
    return bool(code) and (code % 2**32 in CODES or any(s in text for s in SIGNS))


def again(f, *a, tries=96, pause=5, **k):
    """f(*a, **k), repeated only after a MemoryError, for at most 8 minutes. f must set its own seeds and change nothing outside"""
    for i in range(tries):
        try:
            return f(*a, **k)
        except MemoryError:
            if i == tries - 1:
                raise
        gc.collect()
        time.sleep(pause)


def start(cmd, cwd=None, tries=TRIES, pause=PAUSE):
    """(exit code, stdout, stderr) of the last try"""
    for k in range(tries):
        if k:
            time.sleep(pause)
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf8', errors='replace', cwd=cwd)
            a = r.returncode, r.stdout, r.stderr
        except (MemoryError, OSError) as e:
            a = 1, '', f'{type(e).__name__}: {e}'
        if not short_of_memory(a[0], a[2]):
            return a
    return a[0], a[1], a[2] + f'\nThe computer had no free memory in {tries} tries. This says nothing about the numbers\n'
