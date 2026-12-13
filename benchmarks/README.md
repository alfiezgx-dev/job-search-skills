# Does a correction require a full rescreen?

A candidate may have a few dozen claims, but a role usually depends on only a few of them. The updated engine evaluates the original shortlist once. It then reuses the result for questions that touch the same subset of a listing's evidence. It checks every copy of a vacancy independently and keeps the original blockers in force.

## Reproduce the comparison

Run from the project root using Python 3.10+ and the standard library.

```sh
python3 benchmarks/replay.py --jobs 60 --questions 3
python3 benchmarks/replay.py --jobs 150 --questions 8
python3 benchmarks/replay.py --jobs 400 --questions 16
```

The reference calls the [v1.0.0 screening function](https://github.com/alfiezgx-dev/job-search-skills/blob/v1.0.0/skills/shortlist-jobs/scripts/shortlist.py) separately for each scenario. Version 1 had no batch scenario command. The new implementation uses the same scoring rules. Each run compares the actual eligible keys, the added keys for every single question and unordered pair, and the affected keys for each claim withdrawal. It fails on different decisions. The included benchmark uses distinct vacancies. Separate tests exercise duplicate and overlapping postings.

| Fictional jobs | Questions | Scenarios | Full rescans | Incremental | Speed ratio |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 60 | 3 | 13 | 16.87 ms | 6.02 ms | 2.8× |
| 150 | 8 | 43 | 164.40 ms | 18.48 ms | 8.9× |
| 400 | 16 | 143 | 1,520.13 ms | 72.12 ms | 21.1× |

One Linux environment, CPython 3.12.16, seed 37. Median elapsed time of five runs per method, alternating order. The 143 scenarios consist of one baseline, 16 single questions, 120 pairs and six individual withdrawals. Timing excludes fixture generation, model inference, file I/O, network access and browser work. Starting the process and validating the comparison are outside the timed sections. The inputs are synthetic and sparse. Denser mappings can change the relative costs. Change the seed or the portfolio size and measure on your own machine.

**This measures local decision computation.** It says nothing about total search time, hiring outcomes or the performance of any third-party tool. There is no performance threshold in CI. Correctness matters on every machine.
