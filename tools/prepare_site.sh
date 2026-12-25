#!/usr/bin/env bash
set -euo pipefail
: "${RUNNER_TEMP:?}" "${SITE_TAG:?}" "${SITE_SHA256:?}"
[[ "$SITE_TAG" =~ ^site-v[0-9]+\.[0-9]+\.[0-9]+$ ]]
base="https://github.com/Yijia-Zhou/AgentResearchTrails/releases/download/$SITE_TAG"
file=AgentResearchTrails-dist.zip
for asset in "$file.sha256" "$file"; do
  curl --proto '=https' --proto-redir '=https' -fsSL --retry 3 --max-time 600 "$base/$asset" -o "$RUNNER_TEMP/$asset"
done
python3 tools/verify_site_bundle.py "$RUNNER_TEMP/$file" "$SITE_SHA256"
if [[ "${1:-}" == --verify-only ]]; then
  python3 tools/verify_site_bundle.py --live
  printf 'Both live domains match **%s** (13 resources + custom HTTP 404 page each).  \nSHA-256: `%s`\n' "$SITE_TAG" "$SITE_SHA256" >> "$GITHUB_STEP_SUMMARY"
  exit 0
fi
npm install --prefix "$RUNNER_TEMP/cli" --no-audit --no-fund --ignore-scripts wrangler@4.173.1
"$RUNNER_TEMP/cli/node_modules/.bin/wrangler" deploy --dry-run --config wrangler.jsonc
printf 'Verified **%s**  \nSHA-256: `%s`\n' "$SITE_TAG" "$SITE_SHA256" >> "$GITHUB_STEP_SUMMARY"
