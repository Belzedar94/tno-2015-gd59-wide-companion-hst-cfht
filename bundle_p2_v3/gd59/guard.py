"""Keeps the measuring processes honest: no network, and no look at the sealed products they are compared with"""
import os, sys

NET = ('socket.connect', 'socket.getaddrinfo', 'socket.gethostbyname', 'socket.bind', 'socket.sendto')


def guard(root, products=True):
    """cannot be taken back in the same process"""
    n = lambda p: os.path.normcase(os.path.abspath(p))
    shut = tuple(n(os.path.join(root, d)) + os.sep for d in ('outputs', 'figures')) if products else ()
    one = {n(os.path.join(root, f)) for f in ('VERDICT.json', 'README.md', 'REPORT.md', 'RED_TEAM_AUDIT.md', 'R3_CHANGES_VS_ASTRA_R2.md')} if products else set()

    def hook(event, a):
        if event in NET:
            raise OSError('network blocked by the check')
        if event == 'open' and shut and isinstance(a[0], str):
            p = n(a[0])
            if p in one or p.startswith(shut):
                raise PermissionError('the measuring code tried to open a sealed product: ' + os.path.basename(p))
    sys.addaudithook(hook)
