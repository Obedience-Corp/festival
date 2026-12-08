#!/usr/bin/env bash
# Exercises the release lookup when GitHub refuses the anonymous API (the
# hourly quota shared CI runners exhaust), without network access.
set -euo pipefail
repo_root="$(cd "$(dirname "$0")/.." && pwd)"
source "$repo_root/install.sh"
unset GITHUB_TOKEN GH_TOKEN
REPO=Obedience-Corp/festival
calls="$(mktemp)"
trap 'rm -f "$calls"' EXIT

# curl stub: the API always answers 403; the public pages answer from fixtures.
curl() {
    local url="${*: -1}"
    case "$url" in
        https://api.github.com/*)
            echo api >> "$calls"
            return 22 ;;
        https://github.com/Obedience-Corp/festival/releases/latest)
            printf 'https://github.com/Obedience-Corp/festival/releases/tag/v9.8.7' ;;
        https://github.com/Obedience-Corp/festival/releases/expanded_assets/v9.8.7)
            for name in checksums.txt festival-9.8.7-linux-x86_64.tar.gz festival-9.8.7-linux-arm64.tar.gz festival-9.8.7-macOS-all.tar.gz; do
                printf '<a href="/Obedience-Corp/festival/releases/download/v9.8.7/%s" rel="nofollow">%s</a>\n' "$name" "$name"
            done
            printf '<a href="/Obedience-Corp/festival/archive/refs/tags/v9.8.7.zip">Source code</a>\n' ;;
        *) return 22 ;;
    esac
}

fail() { echo "FAIL: $*" >&2; exit 1; }

for version in latest v9.8.7; do
    metadata="$(get_release_metadata "$version")" || fail "$version: no metadata after the API refused"
    [ "$(extract_tag_name "$metadata")" = v9.8.7 ] || fail "$version: tag $(extract_tag_name "$metadata")"
    [ "$(extract_asset_urls "$metadata" | wc -l)" -eq 4 ] || fail "$version: assets $(extract_asset_urls "$metadata")"
    [ "$(find_matching_archive_url "$metadata" linux x86_64)" = https://github.com/Obedience-Corp/festival/releases/download/v9.8.7/festival-9.8.7-linux-x86_64.tar.gz ] \
        || fail "$version: archive $(find_matching_archive_url "$metadata" linux x86_64)"
    [ "$(find_asset_url_by_name "$metadata" checksums.txt)" = https://github.com/Obedience-Corp/festival/releases/download/v9.8.7/checksums.txt ] \
        || fail "$version: checksums"
done
[ "$(wc -l < "$calls")" -eq 2 ] || fail "API was asked $(wc -l < "$calls") times, want once per lookup"

# A release with no listed assets is still a failure, not an empty install.
curl() { case "${*: -1}" in *expanded_assets*) printf '<p>none</p>\n' ;; *) return 22 ;; esac; }
if get_release_metadata v1.0.0 >/dev/null; then
    fail "an empty asset page was accepted"
fi
echo "PASS: release metadata falls back to the public release pages"
