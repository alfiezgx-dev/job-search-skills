# Contributing

The best contribution is a tricky, **fictional** job search decision with a clear expected outcome. Try a reposted listing, a change of denominator, a conflicting location or two receipts for the same job. [Open a case](https://github.com/alfiezgx-dev/job-search-skills/issues/new?template=example.md).

- Protect applicants. Never submit personal data, real messages, employer-specific credentials, production logs or analytics. Recreate bugs with fictional facts and reserved example domains.
- Keep the core offline, dependency-free and compatible with Python 3.10+. Preserve each skill's independent usability.
- Add a failing example before fixing a bug. Explain what decision changed in the pull request. Update both guides when commands change.
- To change the public example, edit only the synthetic fixtures or board template. Rebuild with `python3 hunt.py demo --out docs/index.html --replace`. Never write a personal board into `docs/`.
- Run `python3 -m unittest discover -s tests -v` from the project root. Keep documentation links relative, except links to hosted examples and external tools.
- For vulnerability reports avoid public personal details and use GitHub private reporting if available. A public issue can describe a general concern without disclosing sensitive content.

## Regenerate the fictional packet

Generate a new preview from the fictional fixture in a temporary directory. Review the content before replacing the public example.

```sh
folder="$(mktemp -d)"
python3 skills/job-search/scripts/packet.py examples/packet.json --out "$folder/packet.html"
diff -u docs/packet.html "$folder/packet.html"
```

The tests check the names of public files, reserved example domains, regenerated output and documentation links. They cannot detect every piece of personal information. Review the entire diff and all images before committing.

## Test a shortlist change

Keep `examples/portfolio.json` and `examples/questions.json` fictional. After editing the template or case, run `python3 examples/render_decisions.py` and check both languages. The public page must match the engine output. Keep the two bundled copies of `shortlist.py` identical so either skill can run independently. Use [the replay benchmark](benchmarks/README.md) to compare decision sets before citing any speed changes.
