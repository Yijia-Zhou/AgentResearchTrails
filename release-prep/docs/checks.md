# How the example is checked

[Overview](../README.md) · [Manual exercise](workshop.md)

## What is trusted

Start with a trusted, unmodified copy of the source, its pinned fictional ZIP and a local Python interpreter. The operator controls the workspace. Use a single writer and avoid shared or synchronised folders. The program does not authenticate the source distribution or defend against a party who can replace the verifier itself.

The sample contains five fictional sessions, a task card, an index and a post-check reference. The installer checks the archive before provisioning the six inbox files. During selection, the catalog uses the index, names and first metadata record of each session. The body check applies to the selected branch. The excluded bodies stay outside the reviewed copy. The scripted path uses the card and a scripted choice of timestamp to simulate a reviewer. It consults the reference content hashes only after building and rechecking the logs.

## What is checked

| Layer | Evidence |
|---|---|
| Selection | One root and its two direct children. Repeated identical submissions retain separate turns. |
| Review | Positions are bound to files, physical lines, JSON fields and decoded text. The worksheet covers mirrors, nested command arguments and retained terms. A pending or rejected group stops a build. |
| Fidelity | A second process checks the staged draft. A later check compares selected source bytes, allowed changes, relationships, ordered messages, the paired tool call and the review note against current evidence. |
| Build completion | The builder rechecks the copy in its final location against a temporary witness. Only then does it rename that witness to `private/witness.json`. The separate `check` command ignores pending and held witnesses, even when both rollback moves failed. See [recovery after a failed build](workshop.md#if-a-build-stops). |
| Reading copy | The scripted example writes an offline HTML page and five accompanying package files. The ZIP dialect uses stored members and checks names, layout and comments. The checker compares all six files against a fresh replay, including both sidecars. |
| Failure controls | A changed exponent invalidates a log. The second test adds a fictional unit to the archived HTML and recomputes the checksum. The scan still rejects the unit. Neither damaged copy is delivered. |

The four selected JSONL files include a three-line index and 29 session rows. The reader displays the eight message records and two tool records as individual entries. Every selected row, including mirrors and event metadata, is available under the corresponding session. The Chinese proof is preserved as recorded. The English gloss is a fixed editorial addition for this example.

## What remains outside these checks

Only designated strings and this fixture's scope are tested. There is no measurement of recall on private data. Attachments, arbitrary log versions, deeper trees, release authorization, scientific proof checking, external conversations, agent transcripts and real deployment are outside scope. The checker regenerates the site using the same renderer, so shared renderer mistakes require separate review. The two archives do not by themselves reproduce the local verification environment.

The exercise's `formal_log_scan` and `final_zip_scan` remain unset. The two publication flags stay false. The historical website was prepared separately. No claim is made that this program produced earlier research archives.

## Source and tests

The local text workflow, tests and selected token, ZIP and nested text checks come from the author's ReleasePrep work. This example adapts them for a standalone source tree. The scripted runner and reading page target only Smooth Functions. Its owner card, session data and comparison fixture are fictional. All are covered by the [local MIT license](../LICENSE). No third-party viewer, font, icon, Python distribution, Node runtime, original research log or private rule set is bundled.

Run `python -I -B test_demo.py` from the example root. It uses new temporary copies to run 51 workflow checks, 19 review checks and 14 packaging and reader tests. The reader tests check markup and local anchors. They do not establish visual quality or reader comprehension. The exercise is intended for a short local path. It has been run on Linux and Windows. A [workflow](../../.github/workflows/verify-release-prep.yml) repeats the demo and these tests on both systems when this directory changes. Other platforms need independent testing.
