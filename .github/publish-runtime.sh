#!/usr/bin/env bash
# Runs on the release runner after the image has passed its tests and scans.
set -euo pipefail

package=${IMAGE_REPO##*/}
VERSION="sha-${GITHUB_SHA:0:12}"
docker tag "$IMAGE" "$IMAGE_REPO:$VERSION"
IMAGE="$IMAGE_REPO:$VERSION"
endpoint="https://api.github.com/users/$GITHUB_REPOSITORY_OWNER/packages/container/$package"
metadata="$RUNNER_TEMP/package.json"
read_package() {
  curl --silent --show-error --output "$metadata" --write-out '%{http_code}' \
    --header "Authorization: Bearer $GH_TOKEN" "$endpoint"
}

case "$(read_package)" in
  200) jq -e '.visibility == "private"' "$metadata" >/dev/null ;;
  404)
    # GHCR creates a new package as private. Also rule out an anonymously
    # readable package when the Actions token cannot see package metadata.
    status=$(curl --silent --show-error --output /dev/null --write-out '%{http_code}' \
      --get --data-urlencode 'service=ghcr.io' \
      --data-urlencode "scope=repository:${IMAGE_REPO#ghcr.io/}:pull" https://ghcr.io/token)
    [[ "$status" == 401 || "$status" == 403 ]] ;;
  *) echo 'Package metadata unavailable' >&2; exit 1 ;;
esac
printf '%s' "$GH_TOKEN" | docker login ghcr.io -u "$GITHUB_ACTOR" --password-stdin
trap 'docker logout ghcr.io >/dev/null' EXIT
if docker buildx imagetools inspect "$IMAGE" > /dev/null 2>"$RUNNER_TEMP/tag-status"; then
  echo "Version $VERSION already exists. Skipping publication."
  exit 0
fi
if ! grep -Fqx "ERROR: $IMAGE: not found" "$RUNNER_TEMP/tag-status"; then
  grep -Eio 'denied|unauthorized|forbidden|manifest unknown|not found|permission|403|401' "$RUNNER_TEMP/tag-status" || true
  echo 'Registry did not confirm an absent version' >&2
  exit 1
fi
docker push "$IMAGE" | tee "$RUNNER_TEMP/ghcr-push.log"
digest=$(sed -nE 's/.*digest: (sha256:[a-f0-9]{64}).*/\1/p' "$RUNNER_TEMP/ghcr-push.log" | tail -1)
[[ "$digest" =~ ^sha256:[a-f0-9]{64}$ ]]
remote_digest=$(docker buildx imagetools inspect "$IMAGE" | awk '/^Digest:/ {print $2}')
[[ "$remote_digest" == "$digest" ]]
docker pull "$IMAGE_REPO@$digest"
[[ "$(read_package)" == 200 ]]
jq -e '.visibility == "private"' "$metadata" >/dev/null
docker tag "$IMAGE" "$IMAGE_REPO:latest"
docker push "$IMAGE_REPO:latest"
[[ "$(docker buildx imagetools inspect "$IMAGE_REPO:latest" | awk '/^Digest:/ {print $2}')" == "$digest" ]]
echo "Verified private image \`$IMAGE_REPO@$digest\`" >> "$GITHUB_STEP_SUMMARY"
