#!/usr/bin/env python3
"""Summarise outbound network activity from an strace log (connect/sendto/sendmmsg/write, -s 400).
Prints: DNS names queried (from DNS query packets), and non-loopback connect() targets with first-seen time.
Usage: parse_strace.py LABEL.strace [...]"""
import re, sys, ast

CONN = re.compile(r'^(\d+)\s+(\S+)\s+connect\(\d+, \{sa_family=AF_INET6?, sin6?_port=htons\((\d+)\),.*?(?:inet_addr\("([^"]+)"\)|inet_pton\(AF_INET6, "([^"]+)")')
BUF = re.compile(r'^(\d+)\s+(\S+)\s+(?:sendto|write|sendmmsg)\(\d+, (?:\[\{msg_hdr=\{.*?iov_base=)?("(?:[^"\\]|\\.)*")')
QNAME = re.compile(rb'((?:[\x01-\x3f][A-Za-z0-9_-]{1,63})+)\x00\x00[\x01\x1c\x41]\x00\x01')


def unesc(s):
    try:
        return ast.literal_eval('b' + s)
    except Exception:
        return b''


def qnames(b):
    out = []
    for m in QNAME.finditer(b):
        raw, i, parts = m.group(1), 0, []
        while i < len(raw):
            n = raw[i]; parts.append(raw[i + 1:i + 1 + n].decode('ascii', 'replace')); i += 1 + n
        out.append('.'.join(parts))
    return out


def loopback(ip):
    return ip.startswith('127.') or ip in ('::1', '0.0.0.0') or ip.startswith('::ffff:127.')


for path in sys.argv[1:]:
    dns, conns = {}, {}
    for line in open(path, errors='replace'):
        m = CONN.match(line)
        if m:
            ip = m.group(4) or m.group(5); port = m.group(3)
            if not loopback(ip):
                conns.setdefault((ip, port), m.group(2))
            continue
        m = BUF.match(line)
        if m and ('\\0\\0\\1\\0\\1' in m.group(3) or '\\0\\0\\34\\0\\1' in m.group(3) or 'A\\0\\1' in m.group(3)):
            for q in qnames(unesc(m.group(3))):
                dns.setdefault(q, m.group(2))
    print(f'## {path}')
    print('DNS queries:', ', '.join(f'{q} ({t})' for q, t in sorted(dns.items(), key=lambda x: x[1])) or 'none')
    print('Outbound connects:', ', '.join(f'{ip}:{p} ({t})' for (ip, p), t in sorted(conns.items(), key=lambda x: x[1])) or 'none')
