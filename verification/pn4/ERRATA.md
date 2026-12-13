# PN4 · Notes on the sanitized v1.0.0 archive

The [concept DOI](https://doi.org/10.5281/zenodo.25047013) follows releases. These notes refer to [Zenodo 25047014](https://doi.org/10.5281/zenodo.25047014). The original deposit is unchanged.

## E001 · Different hash domains in the optional tree check

The bundled `PN4_Lean4_tree_crosscheck.zip` contains `crosscheck.py`. It first checks the public ZIP and its manifest. It then compares the public files against `audit/frozen-source.json`, a historical record of the original Windows build. On the public edition this second comparison stops with `ValueError: Replay.ps1`. The public release notes explain the hash translation, but the old checker does not apply it.

The [companion checker](check_pn4_public.py) reads the intact public materials ZIP. It pins the outer digest and both inner digests, checks the outer checksums and the full Lean ZIP manifest, then compares 420 frozen entries. For 404 entries it requires direct equality. The other 16 must match the precise path and both hashes in `公开版哈希对照.csv`. It rejects any such substitution for a `.lean` file. It reads data only and never runs downloaded programs.

The preflight comparison against the original archive found all 1,192 Lean files byte-identical. That comparison required access to the original. The public checker alone cannot independently establish the history of unpublished files. The two archive digests in the [new receipt](receipts/tree-crosscheck.json) refer to the sanitized files. All other fields matched the historical receipt, including the root source hash and the 13,169,004 decoded bytes of tree data.

## E002 · Redacted paths in the Windows examples

The public `ReplayFull.ps1` and `VerifyRoot.ps1` default to a placeholder for Python. The sample dependency directory is also a placeholder. Set both `-Python` and `-DependencyCache` explicitly as in [the replay guide](REPRODUCE.md). Use a fresh output directory for the public edition. Do not reuse a snapshot from a different source tree.

The original Windows build succeeded according to archived logs. The public structural check succeeded separately. An end-to-end build of the sanitized Windows distribution still needs confirmation. Neither the original logs nor the Python check alone establish that the distributed scripts rebuild successfully.
