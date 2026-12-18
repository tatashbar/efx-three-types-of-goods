# EFX allocations for three types of goods: exact certificates (v1.1)

Archived on Zenodo: https://doi.org/10.5281/zenodo.24639718 (all versions). Version 1.1: https://doi.org/10.5281/zenodo.24671958 . Version 1.0: https://doi.org/10.5281/zenodo.24639719 .

Version 1.1 (30 November 2026) changes only the wording of the section "How this work was carried out": The Studio is now named in its first sentence. No statement, proof, number, certificate or program has changed.

## What this repository contains

| Path | Content |
|---|---|
| `paper/efx_three_types.pdf` | the note (6 pages), version v1.1, 30 November 2026 |
| `paper/efx_three_types.tex` | its LaTeX source; build with `pdflatex efx_three_types.tex` run twice |
| `verification/` | 186 certificates (gzip-compressed JSON), two checkers that share no code, the search program, a manifest with hashes, and a README with one command per claim |
| `LICENSE` | CC BY 4.0 for the note and the certificates, MIT for the programs |
| `.zenodo.json` | metadata for the archived release |

## The statement, in plain words

Indivisible goods are to be divided among agents whose values add up over goods. An allocation is EFX
if no agent envies another agent's bundle once any single good is removed from it. Whether such an
allocation always exists is open for four or more agents. Here the goods come in three types, all
copies of a type being identical for everyone (a case listed as open by Gorantla, Marwaha and
Velusamy in 2022 and asked again by Davidiuk, Dementiev, Ignatiev and Sagunov in 2026).

Result: when the goods are of at most three types, an EFX allocation exists for every choice of
nonnegative real values (zeros, ties and identical agents allowed; any good of the envied bundle may
be removed) for

* four agents and at most 15 goods,
* five agents and at most 12 goods,
* six agents and at most 10 goods.

## Status of each claim

| Claim | Status |
|---|---|
| The result above (186 certificates: every number of agents and every way of splitting the goods into three types in the range) | certified by exact arithmetic and re-verified by an independently written program (two Python checkers that share no code and use different methods); not checked in a proof assistant |
| The mathematics of the certificate method (why an accepted certificate proves the statement) | checked step by step a second time, with AI assistance; not yet peer reviewed |
| The procedure finds the chores counterexample of He and Tao without being given it | computation; the non-existence at that instance is certified by an enumeration with a separate checker, and was also confirmed by a separately written enumeration, which also reproduced the scan around that instance (32 of 5,280 instances without an EFX allocation, the same ones) |
| Part of the range was known before, in greater generality: four agents up to 9 goods (Alkassar, Fouz, Mehlhorn; preprint, solver certificates); five agents up to 8 and six agents up to 9 goods (Mahara, at most n + 3 goods) | NOT ours and not verified by us; the result above does not use them, since every size has its own certificates |
| Beyond those results, as far as we know: four agents with 10 to 15 goods, five agents with 9 to 12, six agents with 10 | we did not find an earlier statement for these sizes (see "What is not established") |
| Remarks on what a proof for all sizes would need | discussion, not results |

## What is not established

* Existence for arbitrary numbers of goods, even for four agents and three types.
* Anything about EFX together with Pareto optimality.
* Novelty: we did not find an earlier statement covering three types of goods beyond the known results
  above.
* Peer review: the results have not yet been peer reviewed.

## How this work was carried out

The work in this paper was carried out by the author with the use of the AI system Claude (Anthropic) and his own tool, Economic Modeling Studio ("The Studio"), https://github.com/tatashbar/Economic-Modeling-Studio, under the author's direction and step-by-step guidance. The author chose the problem, directed the work at each stage,
decided which results to pursue and set the standards of verification: a claim was kept only after it had been
checked a second time and confirmed by exact computation. Under that direction the AI system was
used to derive and check proofs, to write the programs, to run the computations and to draft the text. The author has read the statements of the results and followed the overall structure of the proofs, but has not checked every argument line by line. The line-by-line verification was delegated to separate AI-assisted checks of the arguments, with corrections where needed. The author is responsible for the content and for any
errors. The results have not yet been peer reviewed.

## How to cite

Tohid Atashbar, "EFX allocations for three types of goods: exact certificates for four agents up to
15 goods, five agents up to 12 goods and six agents up to 10 goods", version v1.1, 30 November 2026.
https://doi.org/10.5281/zenodo.24639718

## Licence

The note and the certificates are licensed under CC BY 4.0; the programs under the MIT licence. See LICENSE.

> This repository is part of my **experiments** with [my AI Studio](https://github.com/tatashbar/Economic-Modeling-Studio), using different AI models ([summary of all repositories](https://github.com/tatashbar/tatashbar/blob/main/REPOSITORIES.md)). I choose each problem, suggest how to attack it, and guide the work step by step. I follow the main reasoning, and accept it, reject it, or suggest another way. I usually do not read every line of the texts or the code, except in specific cases. So if you ask me later about a specific line, I will most probably need to go back and read it to refresh my memory. Any errors are mine. The results are not yet peer reviewed.
