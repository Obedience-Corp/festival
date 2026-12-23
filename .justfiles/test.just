# Test commands

# Show available test commands
[private]
default:
    @just --list --unsorted --justfile {{source_file()}}

# Test all projects
[no-cd]
all: fest camp festival-installer release-operator release-notes plugin marketplace-publish completion-assets npm-windows-channel install-shell no-em-dash
    @echo "All tests passed"

# Fail if an em dash (U+2014) appears in tracked or untracked files this repo
# owns (still honors .gitignore). README.zh-CN.md is excluded: Chinese
# typography uses the em dash. Generated camp/fest CLI pages are included:
# cobra help strings are fixed in those repos, so regen must stay clean.
[no-cd]
no-em-dash:
    #!/usr/bin/env bash
    set -euo pipefail
    hits="$(git grep -n --untracked $'\xe2\x80\x94' -- \
        '*.sh' '*.js' '*.mjs' '*.yaml' '*.yml' '*.just' '*.json' '*.go' 'justfile' \
        'README.md' 'CHANGELOG.md' \
        'docs/cli-reference' \
        || true)"
    if [ -n "$hits" ]; then
        echo "em dash (U+2014) found:" >&2
        echo "$hits" >&2
        echo "" >&2
        echo "This repo does not allow em dashes in these files. Use a colon, a comma, parentheses, or two sentences instead." >&2
        exit 1
    fi
    echo "no em dashes found"

# Check mirrored camp/fest doc copies against their source repos
[no-cd]
doc-sync:
    bash scripts/check-doc-sync.sh

# Verify bundled camp/fest submodules resolve from a clean module cache rather
# than inheriting whatever happens to already be installed on the host.
[no-cd]
bundled-module-resolution:
    go -C tools/release-operator run . check-bundled-modules --repo-root ../..

# Verify stable/dev CLI doc generation uses the intended command surface
[no-cd]
docs-profile:
    bash scripts/test_cli_docs_profile.sh

# Verify bundled camp/fest submodules are pinned to exact tags for the selected
# release channel, and that those pins can carry the bundle version. This is the
# recipe .github/workflows/release.yaml runs before GoReleaser, so --require-bundle
# here is what makes a release impossible until camp and fest are re-pinned to
# builds that have internal/version.Bundle. Doc regeneration calls the same script
# without the flag, because refreshing docs is not a release.
[no-cd]
release-pins mode="stable":
    bash {{justfile_directory()}}/scripts/check_release_channel_tags.sh --require-bundle "{{mode}}"

# Build the pinned CLIs with the release Go version and fail if they would ship a
# known vulnerability that has a fix. Release preflight runs this before tagging.
[no-cd]
release-vulnerabilities:
    PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s "{{justfile_directory()}}/scripts" -p 'test_scan_release_vulnerabilities.py'
    PYTHONDONTWRITEBYTECODE=1 python3 "{{justfile_directory()}}/scripts/scan_release_vulnerabilities.py"

# Run the no-network beginner path smoke against repo-local camp and fest binaries
[no-cd]
beginner-path-smoke:
    bash scripts/smoke_beginner_path.sh

# Verify the marketplace publish path opens a pull request and never writes to main.
# Runs in a disposable container because the reconciler tests create git repositories.
[no-cd]
marketplace-publish:
    docker run --rm -v "{{justfile_directory()}}:/src:ro" python:3.13-bookworm bash -euc 'mkdir -p /work && cp -a /src/scripts /src/.github /work/ && cd /work && bash scripts/test_marketplace_publish.sh'

# Verify packaged completion filenames come from scripts/completion-clis.txt
[no-cd]
completion-assets:
    bash scripts/test_completion_assets.sh

# Keep npm's Windows exclusion explicit until a separate Windows npm port is proven
[no-cd]
npm-windows-channel:
    node scripts/test_npm_windows_channel.js

# Test fest
[no-cd]
fest:
    cd fest && just test all

# Test camp
[no-cd]
camp:
    cd camp && just test all

# Test the festival hub
[no-cd]
festival-installer:
    cd festival-installer && just test

# Test install.sh login-profile PATH writes (isolated HOME, no network)
[no-cd]
install-shell:
    bash scripts/test_install_shell.sh

# Test the release operator logic used by just release dev|rc|stable
[no-cd]
release-operator:
    cd tools/release-operator && go test ./...

# Test the release notes generator used to rewrite festival GitHub release bodies
[no-cd]
release-notes:
    cd tools/release-notes && go test ./...

# Test the Claude Code plugin bundle and hooks
[no-cd]
plugin:
    just plugin check

# Verify starter setup entry points in an isolated filesystem, without downloads.
[no-cd]
starter-setup:
    docker run --rm -v "{{justfile_directory()}}:/src:ro" node:24-bookworm bash -c 'cp -a /src /work && cd /work && bash scripts/test_starter_setup.sh && bash scripts/test_install_shell.sh'
