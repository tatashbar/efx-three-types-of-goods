"""Run checker 2 on every certificate of manifest_186.txt.
Usage: python run_checker2.py [processes]      (default: one process)
Each certs/*.json.gz is unpacked to a temporary file; its SHA-256 and the numbers of agents and of goods
inside it are compared with the manifest row; then the checker is run on it."""
import gzip
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

here = os.path.dirname(os.path.abspath(__file__))
rows = [l.split() for l in open(os.path.join(here, "manifest_186.txt")).read().splitlines()[1:] if l.strip()]
procs = int(sys.argv[1]) if len(sys.argv) > 1 else 1
t0 = time.time()


def check(r):
    base = "cert_n%s_%s_%s_%s.json" % (r[0], r[2], r[3], r[4])
    data = gzip.open(os.path.join(here, "certs", base + ".gz")).read()
    if hashlib.sha256(data).hexdigest() != r[8]:
        print("REJECTED  " + base + "  (hash differs from the manifest)", flush=True)
        return 0
    cert = json.loads(data)
    if cert["n"] != int(r[0]) or list(cert["m"]) != [int(r[2]), int(r[3]), int(r[4])]:
        print("REJECTED  " + base + "  (agents or goods inside the file differ from the manifest row)", flush=True)
        return 0
    del cert
    with tempfile.TemporaryDirectory() as tmp:
        name = os.path.join(tmp, base)
        with open(name, "wb") as f:
            f.write(data)
        del data
        out = subprocess.run([sys.executable, os.path.join(here, "checker2", "verify2.py"), name, "0"],
                             capture_output=True, text=True).stdout
    good = "PART 1 OK" in out
    print(("accepted  " if good else "REJECTED  ") + base, flush=True)
    return int(good)


with ThreadPoolExecutor(max_workers=procs) as ex:
    ok = sum(ex.map(check, rows))
print("%d of %d certificates accepted by checker 2 in %.0f seconds" % (ok, len(rows), time.time() - t0))
