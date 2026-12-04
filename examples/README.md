# Examples

Four short texts to try the checker on.

- `before.txt` is a stiff machine draft.
- `good-rewrite.txt` says the same thing in plainer words. Every fact is still there.
- `added-claim.txt` keeps every fact but slips in an opinion nobody stated: "Staff found the new system encouraging".
- `bad-rewrite.txt` reads well but changed the facts: a number, a month, a citation, a quotation, and how sure the claims are.

The good rewrite passes:

```bash
python3 scripts/ownwords check examples/before.txt examples/good-rewrite.txt
```

The bad rewrite fails, and the checker lists each thing that changed:

```bash
python3 scripts/ownwords check examples/before.txt examples/bad-rewrite.txt
```

The rewrite with the added opinion does not fail, because no fact changed. The checker points at the new part and asks a person to look:

```bash
python3 scripts/ownwords check examples/before.txt examples/added-claim.txt
```

To see every word that changed, or to save the result as a page:

```bash
python3 scripts/ownwords check examples/before.txt examples/added-claim.txt --diff
```

```bash
python3 scripts/ownwords check examples/before.txt examples/added-claim.txt --html report.html
```

Run these from the top folder of the project.
