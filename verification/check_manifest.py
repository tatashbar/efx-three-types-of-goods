"""Check the SHA-256 hashes of the (unpacked) certificates against manifest_186.txt.
Usage: python check_manifest.py"""
import gzip
import hashlib
import os

here = os.path.dirname(os.path.abspath(__file__))
rows = [l.split() for l in open(os.path.join(here, "manifest_186.txt")).read().splitlines()[1:] if l.strip()]
bad = 0
for r in rows:
    base = "cert_n%s_%s_%s_%s.json" % (r[0], r[2], r[3], r[4])
    if hashlib.sha256(gzip.open(os.path.join(here, "certs", base + ".gz")).read()).hexdigest() != r[8]:
        bad += 1
        print("HASH MISMATCH", base)
print("%d certificates, %d hash mismatches" % (len(rows), bad))
