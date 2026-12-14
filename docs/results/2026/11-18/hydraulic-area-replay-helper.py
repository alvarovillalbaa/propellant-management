"""Replay a pinned phase with Python socket and DNS access explicitly denied."""
import argparse
from pathlib import Path
import runpy
import socket
import sys

parser = argparse.ArgumentParser()
parser.add_argument('stage')
parser.add_argument('phase')
parser.add_argument('freeze')
parser.add_argument('study')
parser.add_argument('audit')
args = parser.parse_args()


class DeniedSocket(socket.socket):
    def connect(self, *unused, **unused_keywords):
        raise PermissionError('hydraulic replay network denied')

    def connect_ex(self, *unused, **unused_keywords):
        raise PermissionError('hydraulic replay network denied')


def denied(*unused, **unused_keywords):
    raise PermissionError('hydraulic replay DNS/network denied')


socket.socket = DeniedSocket
socket.create_connection = denied
socket.getaddrinfo = denied
probes = 0
for action in [lambda: socket.getaddrinfo('example.com', 443),
               lambda: socket.create_connection(('127.0.0.1', 9)),
               lambda: socket.socket().connect(('127.0.0.1', 9))]:
    try:
        action()
    except PermissionError:
        probes += 1
if probes != 3:
    raise RuntimeError('network denial probes failed')
stage = Path(args.stage).resolve()
sys.path.insert(0, str(stage))
sys.argv = [str(stage / 'study.py'), args.phase, '--freeze-sha256', args.freeze,
            '--study-sha256', args.study, '--audit-sha256', args.audit]
runpy.run_path(str(stage / 'study.py'), run_name='__main__')
print('Python socket/DNS denial probes passed: 3; no OS syscall sandbox claimed')

