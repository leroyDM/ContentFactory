"""Verification-only Python network guard; not an OS firewall.

Enable HISTORYFORGE_OFFLINE_TEST=1 and put this directory on PYTHONPATH.
The guard is inherited by Python speech/render workers, allowing loopback only.
"""
import os
import sys

if os.environ.get('HISTORYFORGE_OFFLINE_TEST') == '1':
    def offline_audit(event,args):
        if event in {'socket.connect','socket.sendto'}:
            address = args[1] if event=='socket.connect' else args[-1]
            if not isinstance(address,tuple) or address[0] not in {'127.0.0.1','::1'}:
                raise RuntimeError('Offline verification blocked a non-loopback connection.')
        elif event=='socket.getaddrinfo' and args[0] not in {'127.0.0.1','::1','localhost',None}:
            raise RuntimeError('Offline verification blocked external DNS.')
    sys.addaudithook(offline_audit)
    os.environ['HISTORYFORGE_OFFLINE_GUARD_ACTIVE']='1'
