"""Unpack one certificate.  Usage: python unpack.py certs/cert_n4_4_3_3.json.gz c.json"""
import gzip
import sys

with open(sys.argv[2], "wb") as f:
    f.write(gzip.open(sys.argv[1]).read())
print("written", sys.argv[2])
