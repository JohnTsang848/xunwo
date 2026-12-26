#!/usr/bin/env python3
"""签发「寻我」解锁授权码。

私钥 tools/keys/license-private.pem 只在本地，不能提交到仓库。
"""
import argparse
import base64
import json
import sys
from datetime import datetime

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature

PEM = 'tools/keys/license-private.pem'


def b64u(b):
    return base64.urlsafe_b64encode(b).decode().rstrip('=')


def load_priv():
    with open(PEM, 'rb') as f:
        return serialization.load_pem_private_key(f.read(), password=None)


def sign(payload):
    key = load_priv()
    body = json.dumps(payload, ensure_ascii=False, separators=(',', ':')).encode()
    der = key.sign(body, ec.ECDSA(hashes.SHA256()))
    r, s = decode_dss_signature(der)
    raw = r.to_bytes(32, 'big') + s.to_bytes(32, 'big')
    return 'FD1.' + b64u(body) + '.' + b64u(raw)


def verify(code):
    _, body_b64, sig_b64 = code.strip().split('.')
    body = base64.urlsafe_b64decode(body_b64 + '=' * (-len(body_b64) % 4))
    raw = base64.urlsafe_b64decode(sig_b64 + '=' * (-len(sig_b64) % 4))
    der = decode_dss_signature(int.from_bytes(raw[:32], 'big'), int.from_bytes(raw[32:], 'big'))
    load_priv().public_key().verify(der, body, ec.ECDSA(hashes.SHA256()))
    return json.loads(body)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--name', default='')
    ap.add_argument('--device', default='')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--expire', default='')
    ap.add_argument('--verify', default='')
    a = ap.parse_args()

    if a.verify:
        print(json.dumps(verify(a.verify), ensure_ascii=False, indent=2))
        return

    if not a.all and not a.device:
        sys.exit('要么给 --device，要么给 --all（通用码）')
    if a.expire:
        datetime.strptime(a.expire, '%Y-%m-%d')
    payload = {'v': 1, 'n': a.name, 'd': '' if a.all else a.device.upper(), 'e': a.expire,
               'i': datetime.now().strftime('%Y%m%d%H%M%S')}
    print(json.dumps(payload, ensure_ascii=False))
    print(sign(payload))


if __name__ == '__main__':
    main()
