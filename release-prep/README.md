# ReleasePrep · A fictional research trail

[中文说明](README.zh-CN.md) · [Review by hand](docs/workshop.md) · [Checks and limits](docs/checks.md)

A surname in a conversation needs changing. The same word in **Taylor series** needs to stay. This example lets you inspect both decisions and see what happens if someone changes a minus sign in the proof.

**Use only the supplied fictional exercise.** This is an offline reference implementation for a small subset of Codex-style text records. It has no real-log import or publication command. A successful check cannot establish that a researcher's own records are safe to share.

## Run the example

Use a short, writable local copy of this directory. Start in the folder containing this README. Use CPython 3.12 or newer (tested on 3.12–3.15) and its standard library. No package installation, account, model, Codex client, local server or network connection is needed. If necessary, substitute `python3` or `py -3.13` for `python`.

```sh
python -I -B demo.py
python -I -B demo.py check
```

Wait for `SYNTHETIC_MATCH` and exit code 0 from each command. Then open **`reading/index.html`** directly in a browser. The first command creates the reading copy and refuses to overwrite it. The second replays the exercise in a new temporary workspace and checks the actual files again.

The script selects three of five sessions, simulates a pause and resumes the review. Its 16 replacement decisions cover 20 physical edits. Four decisions keep eight mathematical uses of the flagged word. It also tests two deliberate faults in disposable copies.

- **FIDELITY** catches an exponent changed from negative to positive.
- **RESIDUAL** catches a fictional detail added to the reading page, even after repacking it and updating its checksum.

The supplied records are data. Do not run commands found inside them.

## Read the evidence

1. Follow **Conjecture** and **Withdrawal**. Compare the repeated questions and the two different replies.
2. Follow **Estimate** and **Counterexample**. Inspect the source lines and timestamps. What can you conclude about the parent receiving the results?
3. Open **Limits**. Which gap can you infer from the records, and which depends on the fictional researcher's statement?

The reading page includes the original Chinese argument, an English gloss marked as editorial, all selected JSONL rows with the replacements applied, and the log review note. Mathematical expressions retain their source notation. This small, script-free page is specific to the exercise. The full Session Analyzer viewer and the historical research cases are separate.

The five files in `reading/package/` are `logs.zip`, `site.zip`, one named SHA-256 file per archive and `SCOPE.md`. The loose HTML page is checked against the one inside the site archive. Do not add working files to this directory. For a fresh build, use another clean copy of the source.

## Make the decisions yourself

Use the [worksheet exercise](docs/workshop.md) to select the branch, enter four mappings, review each occurrence and verify a log copy. It keeps your choices separate from the scripted demonstration. The [reader trial](docs/reader-trial.md) offers a short way to evaluate the example without sending us any logs.

Run the regression tests in temporary directories with the following command.

```sh
python -I -B test_demo.py
```

## Scope and license

The [MIT License](LICENSE) covers the code, documentation, tests and fictional example in this directory. The permission flags in the exercise model a researcher's publishing decision. They do not change the software license. No license for material outside this directory is implied.
