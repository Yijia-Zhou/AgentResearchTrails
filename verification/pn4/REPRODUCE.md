# Reproducing the PN4 checks

The three procedures answer different questions. Only the last invokes Lean.

## 1. Inspect the claim

Use [Zenodo v1.0.1](https://doi.org/10.5281/zenodo.25647860) (materials ZIP byte-identical to historical `v1.0.0` `25047014`). Download the **materials** ZIP, 91,474,024 bytes. Keep it intact for step 2. The logs ZIP is optional.

Within the outer ZIP, locate `02 PN4 五维熵最小值/最终证明/PN4_Lean4_verified_7051735e4e8c.zip` below the top-level folder. Extract that inner ZIP into an empty, short local path for inspection. The root should contain `pn4_lean`, `pn4_global_review`, `audit` and `generated-tree`. Follow the [Lean guide](FORMALIZATION.md) from definitions to theorem types. The archived build and axiom logs document the original verification.

## 2. Recompute structural evidence

From `verification/pn4` use Python 3.9 or newer. The standard library suffices. Substitute the downloaded file's path if necessary.

```sh
python -I check_pn4_public.py agentresearchtrails-pn4-materials-2026-12-09.zip --expect receipts/tree-crosscheck.json
```

The [workflow](../../.github/workflows/verify-pn4.yml) runs the same check with a fresh download. Expected outer SHA-256:

```text
7c456df7d95bd5e758fdcbbc487186da82884ca29b8a03cd8a2630cecc10c4d5
```

Success means exit code zero and JSON matching [the receipt](receipts/tree-crosscheck.json). The script validates manifests, translates the [documented hash differences](ERRATA.md), compares the nested and separate review archives, reconstructs the tree from Lean source and matches the independent tree bytes. It checks 821 historical tree module receipts and coverage ranges for 3,312 numerical batches. The numerical arrays in the receipt give batch count followed by total records.

Expected counts are 5,387,228 strict, 1,131,134 excluded and 66,268 cap leaves. An archive mismatch may indicate a different release or an HTML download error. Obtain the pinned file again before investigating further. A receipt discrepancy warrants examination of the changed fields. Do not overwrite the expected values to make a check pass.

This procedure neither evaluates the numerical inequalities nor rechecks proof terms.

## 3. Full native Windows replay

**Recorded runs.** The 4 December run in `pn4_lean/STATUS_ZH.md` took about 7 hours 26 minutes including pauses and a resume. The [14 December public archive replay](receipts/windows-replay-2026-12-14/REPLAY.md) took about 6 hours 15 minutes on the same Windows machine, with no resume or changes to the distributed scripts. The commands below supply the paths redacted from the public archive.

Use native Windows, PowerShell 7 (recorded 7.6.10), Git, Python with pywin32 (recorded Python 3.9.13), and elan with `leanprover/lean4:v4.37.0-rc1`. The mathlib revision is `31ce06eaadf4a200c0e1407c5f10953cf606b8f8`. All package revisions come from `pn4_lean/lake-manifest.json`. The scripts use Windows Job Objects, junctions and native executables. The Linux Python check above does not exercise them.

### Prepare dependencies

Start at the extracted inner ZIP root. Use a dedicated Python environment. Install pywin32 there if needed. Make sure the selected interpreter can import `win32job`. If you already have matching built dependencies, set `$packages` to their absolute `.lake/packages` path and skip the bootstrap block.

```powershell
$ErrorActionPreference = 'Stop'
$py = (Get-Command python.exe -CommandType Application).Source
& $py -c 'import win32job'
if ($LASTEXITCODE) { throw 'Install pywin32 in the selected interpreter' }
$env:PYTHONUTF8 = '1'
$root = (Get-Location).Path
$bin = Join-Path $env:USERPROFILE '.elan/toolchains/leanprover--lean4---v4.37.0-rc1/bin'
```

Suggested bootstrap for an empty cache, using a separate copy so the extracted sources stay unchanged. This requires network access to GitHub and mathlib caches. If elan is installed elsewhere, set `$bin` accordingly.

```powershell
$bootstrap = Join-Path $root 'dependency-bootstrap'
if (Test-Path $bootstrap) { throw 'Choose a fresh bootstrap directory' }
Copy-Item -Recurse -LiteralPath .\pn4_lean -Destination $bootstrap
Push-Location $bootstrap
try {
    elan toolchain install leanprover/lean4:v4.37.0-rc1
    if ($LASTEXITCODE) { throw 'Toolchain install failed' }
    & "$bin\lake.exe" exe cache get
    if ($LASTEXITCODE) { throw 'Check network or build pinned mathlib locally' }
    $packages = (Resolve-Path .\.lake\packages).Path
} finally {
    Pop-Location
}
```

Check each checkout against the original lockfile. Avoid updating dependency versions. If the binary cache is unavailable, a local `lake build Mathlib` in the bootstrap copy with the same pinned toolchain is a more expensive option.

```powershell
$lock = Get-Content -Raw .\pn4_lean\lake-manifest.json | ConvertFrom-Json
foreach ($p in $lock.packages) {
    $rev = git -C (Join-Path $packages $p.name) rev-parse HEAD
    if ($LASTEXITCODE -or $rev -ne $p.rev) { throw "Revision mismatch for $($p.name)" }
}
& "$bin\lean.exe" --version
if ($LASTEXITCODE -or !(Test-Path "$bin\leanchecker.exe")) { throw 'Check toolchain' }
```

### Build and verify

From the same extracted root, choose a destination that does not exist. The full script defaults to the review ZIP included inside the Lean package. Leave the default tree group size at 32.

```powershell
$run = @{
    Destination = Join-Path $root 'pn4-new-run'
    DependencyCache = $packages
    ToolchainBin = $bin
    Python = $py
}
.\pn4_lean\ReplayFull.ps1 -Stage Full @run
.\pn4_lean\VerifyRoot.ps1 @run
```

After an interrupted build use `.\pn4_lean\ReplayFull.ps1 -Stage Full -Resume @run` only for the same inputs and destination. Then run `VerifyRoot.ps1` again. A plain `lake build` of the library omits the generated certificate assembly.

Look under the destination for `tree-key-g32/receipts/MergedAll.log` and `receipts/TopAudit.log`, `receipts/RootRecheck.log` and their JSON records. Require successful exits, the expected theorem types, the [documented axiom lists](FORMALIZATION.md) and a clean `replaying MergedAll` entry. Check that the root object digests agree within the new run. The 14 December root object also matched the historical digest. Compare hashes across runs separately from the checks within each run. Review logs for local paths before sharing them.
