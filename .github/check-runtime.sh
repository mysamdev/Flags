#!/usr/bin/env bash
set -euo pipefail

archive="$RUNNER_TEMP/trivy.tar.gz"
scanner="$RUNNER_TEMP/ghcr-scanner"
mkdir -p "$scanner"
curl -fsSL --retry 3 https://github.com/aquasecurity/trivy/releases/download/v0.77.0/trivy_0.77.0_Linux-64bit.tar.gz -o "$archive"
echo "c9504e6ff8184b91e8e7266c84ad8538f76347f1e5488e07cb083855883cd9a6  $archive" | sha256sum --check
tar -xzf "$archive" -C "$scanner" trivy
report="$scanner/report.json"
"$scanner/trivy" fs --scanners secret --skip-dirs .git --no-progress --format json --output "$report" .
context_secrets=$(jq '[.Results[]?.Secrets[]?] | length' "$report")
"$scanner/trivy" image --image-src docker --scanners vuln,secret --image-config-scanners secret \
  --no-progress --format json --output "$report" "$IMAGE"
image_secrets=$(jq '[.Results[]?.Secrets[]?] | length' "$report")
blocking=$(jq '[.Results[]?.Vulnerabilities[]? | select(.Severity=="HIGH" or .Severity=="CRITICAL")] | length' "$report")
jq -r '[.Results[]?.Vulnerabilities[]? | select(.Severity=="HIGH" or .Severity=="CRITICAL") | .PkgName] | unique | join(", ")' "$report"
printf 'Source secret findings: %s. Image secret findings: %s. HIGH/CRITICAL vulnerabilities: %s.\n' \
  "$context_secrets" "$image_secrets" "$blocking" | tee -a "$GITHUB_STEP_SUMMARY"
(( context_secrets == 0 && image_secrets == 0 && blocking == 0 ))
