# Verification: EFX allocations for three types of goods

This folder backs every computational claim of the note "EFX allocations for three types of goods:
exact certificates for four agents up to 15 goods, five agents up to 12 goods and six agents up to
10 goods" (version v1). Everything runs from this folder; no path outside it is used.

## Contents

| Path | What it is |
|---|---|
| `certs/` | 186 certificates `cert_n{agents}_{m1}_{m2}_{m3}.json.gz` (gzip-compressed JSON), one per number of agents and multiplicity vector |
| `manifest_186.txt` | the list: agents, goods, multiplicities, leaves, conditions, depth, SHA-256 of the uncompressed JSON |
| `checker1/verify_cert.py` | checker 1 (extreme rays); Python standard library only |
| `checker2/verify2.py` | checker 2 (nonnegative combinations of normals); shares no code with checker 1 or with the search; standard library only |
| `run_checker1.py`, `run_checker2.py`, `check_manifest.py`, `unpack.py` | drivers; they unpack each certificate to a temporary file, compare its hash and its numbers of agents and goods with the manifest, and call the checker |
| `search/` | the search program that produced the certificates (`cert.py`, with `efx3.py` and `brute.py`) and the scan `chores_scan.py`; they need numpy and numba; NOT needed for verification |
| `chores/` | the validation on chores: a refutation file for the instance of He and Tao, its checker, and the output of the scan around that instance |

The range: four agents with 3 to 15 goods (102 certificates), five agents with 3 to 12 goods (53),
six agents with 3 to 10 goods (31); in each case every way of writing the number of goods as
m1 >= m2 >= m3 >= 1.

A certificate, once unpacked (`python unpack.py certs/NAME.json.gz NAME.json`), is a JSON object
`{"n": ..., "m": [m1, m2, m3], "tree": ...}`. The tree is nested lists:
`["S", agent, [d1, d2, d3], child_ge, child_lt]` splits that agent's cone by the plane v . d = 0 (first
child: v . d >= 0, second child: v . d <= 0); `["L", [bundle_1, ..., bundle_n]]` is a leaf with an
allocation, each bundle a list of three counts.

## Commands (one per claim)

Software used for the numbers below: Python 3.11.0; for `search/` also numpy 2.4.2 and numba 0.68.1.
The two drivers take an optional number of parallel processes, for example `python run_checker1.py 4`.

1. **Hashes.** `python check_manifest.py`
   Expected last line: `186 certificates, 0 hash mismatches`. Under a minute.
2. **Theorem 1 with checker 1.** `python run_checker1.py`
   Expected last line: `186 of 186 certificates accepted by checker 1 in ... seconds`. Measured from a fresh copy: 7,338 seconds (about two hours) with `python run_checker1.py 3`, that is, three processes, on a busy machine; with one process expect several hours.
3. **Theorem 1 with checker 2.** `python run_checker2.py`
   Expected last line: `186 of 186 certificates accepted by checker 2 in ... seconds`. Measured from a fresh copy: 3,106 seconds (about 52 minutes) with one process, on a busy machine.
   A single certificate with random profiles checked good by good: unpack it first with
   `python unpack.py certs/cert_n4_4_3_3.json.gz c.json`
   then run `python checker2/verify2.py c.json 1500`
4. **Validation on chores (Section 5 of the note).**
   `python chores/check_refutation.py chores/refutation_hetao_chores_n4.txt`
   Expected: `REFUTATION VERIFIED: chores, n=4, m=[3, 5, 5], V=[[20, 1, 7], [20, 1, 7], [20, 7, 1], [20, 7, 1]]: all 62720 type-count allocations violate EFX`. A few seconds.
   To regenerate that file: `python chores/refute.py out.txt --chores 4 3 5 5 20 1 7 20 1 7 20 7 1 20 7 1`
   The scan around that instance (5,280 instances, 32 without an EFX allocation, all with dear cost at
   least 20): run `python chores_scan.py` inside `search/` (needs numpy and numba; about a minute); the
   expected output is `chores/chores_scan_output.txt`.
5. **Optional: rerun a search** (needs numpy and numba; run inside `search/`).
   `python cert.py 4 4 3 3` writes `certs/cert_n4_4_3_3.json` inside `search/` (13,480 leaves, under a minute).
   `python cert.py 4 3 5 5 --chores` stops at the instance of He and Tao (about two minutes).
   The trees produced on another machine may differ from the archived ones in the order of splits; any
   tree accepted by the checkers proves the same statement.

## What a successful run establishes

For each of the 186 pairs of a number of agents and a multiplicity vector: for every profile of
nonnegative real additive valuations of that many agents over three types of goods with those
multiplicities, some allocation is envy-free up to any good (strong form: any good of the envied
bundle may be removed). Why: the leaves of the tree cover the whole domain (each split replaces a cone
by two closed halves), and at each leaf every condition of the allocation, which is linear in a single
agent's values, holds on that agent's cone. The checkers verify exactly these two facts, in exact
integer arithmetic.

It does not establish anything for other numbers of agents or of goods, and nothing here is checked in
a proof assistant.

## Size

The 186 certificates take 683 MB as plain JSON and are stored here compressed, one `.json.gz` file per
certificate. The hashes in the manifest are those of the uncompressed files.

## Licence

The programs in this folder are under the MIT licence; the certificates and the manifest are data under
CC BY 4.0. See the file LICENSE at the root of the repository.
