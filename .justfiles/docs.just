# Documentation management

docs_root := env("CLI_DOCS_ROOT", "docs/cli-reference")
cli_profile := env("CLI_PROFILE", "stable")
cli_release_channel := env("CLI_RELEASE_CHANNEL", "")
base_url := env("HUGO_BASEURL", "https://fest.build")
normalize_script := "scripts/normalize_cli_docs.py"
serve_host := env("HUGO_SERVE_HOST", "127.0.0.1")
serve_port := env("HUGO_SERVE_PORT", "1313")
serve_live_reload_port := env("HUGO_LIVERELOAD_PORT", "1314")
submodule_go_env := "GOWORK=off"

# Show available docs commands
[private]
default:
    @just --list --unsorted --justfile {{source_file()}}

# Generate docs for the suite CLIs (Obey references are checked in)
[no-cd]
all: fest camp festival-installer
    @echo "All CLI docs generated in {{docs_root}}/"

# Generate fest CLI docs
[no-cd]
fest:
    #!/usr/bin/env bash
    set -euo pipefail
    if [ -n "{{cli_release_channel}}" ]; then
        bash scripts/check_release_channel_tags.sh "{{cli_release_channel}}"
    fi
    fest_gendocs_flags=()
    case "{{cli_profile}}" in
        stable)
            (cd fest && {{submodule_go_env}} just build quick-stable)
            if ./fest/bin/fest gendocs --help 2>&1 | grep -q -- '--stable'; then
                fest_gendocs_flags+=(--stable)
            fi
            ;;
        dev) (cd fest && {{submodule_go_env}} just build quick-dev) ;;
        *)
            echo "ERROR: CLI_PROFILE must be 'stable' or 'dev' (got: {{cli_profile}})"
            exit 1
            ;;
    esac
    mkdir -p {{docs_root}}/fest
    ./fest/bin/fest gendocs --output {{docs_root}}/fest --format markdown "${fest_gendocs_flags[@]}"
    rm -f {{docs_root}}/fest/fest-reference.md
    python3 {{normalize_script}} {{docs_root}}/fest
    echo "fest docs generated"

# Generate camp CLI docs
[no-cd]
camp:
    #!/usr/bin/env bash
    set -euo pipefail
    if [ -n "{{cli_release_channel}}" ]; then
        bash scripts/check_release_channel_tags.sh "{{cli_release_channel}}"
    fi
    case "{{cli_profile}}" in
        stable) (cd camp && {{submodule_go_env}} just build quick-stable) ;;
        dev) (cd camp && {{submodule_go_env}} just build quick-dev) ;;
        *)
            echo "ERROR: CLI_PROFILE must be 'stable' or 'dev' (got: {{cli_profile}})"
            exit 1
            ;;
    esac
    mkdir -p {{docs_root}}/camp
    ./camp/bin/camp gendocs --output {{docs_root}}/camp --format markdown
    python3 {{normalize_script}} {{docs_root}}/camp
    echo "camp docs generated"

# Generate festival hub CLI docs
[no-cd]
festival-installer:
    #!/usr/bin/env bash
    set -euo pipefail
    if [ -n "{{cli_release_channel}}" ]; then
        bash scripts/check_release_channel_tags.sh "{{cli_release_channel}}"
    fi
    case "{{cli_profile}}" in
        stable | dev) ;;
        *)
            echo "ERROR: CLI_PROFILE must be 'stable' or 'dev' (got: {{cli_profile}})"
            exit 1
            ;;
    esac
    (cd festival-installer && {{submodule_go_env}} just build)
    mkdir -p {{docs_root}}/festival
    ./festival-installer/bin/festival gendocs --output {{docs_root}}/festival --format markdown
    python3 {{normalize_script}} {{docs_root}}/festival
    echo "festival-installer docs generated"

# Refresh Obey reference from the public v0.14.0 stable binary (no private source needed)
[no-cd]
obey binary:
    #!/usr/bin/env bash
    set -euo pipefail
    binary={{quote(binary)}}
    if [ "$("$binary" --version)" != "obey version 0.14.0" ]; then
        echo "ERROR: use the public Obey v0.14.0 binary for this reference" >&2
        exit 1
    fi
    mkdir -p {{docs_root}}/obey
    "$binary" gendocs --output {{docs_root}}/obey --format markdown
    python3 -c 'from pathlib import Path; [p.write_text(p.read_text().replace(chr(0x2014), ";")) for p in Path("{{docs_root}}/obey").glob("obey*.md")]'
    python3 {{normalize_script}} {{docs_root}}/obey

# Serve docs locally with live reload
[no-cd]
serve: all
    hugo server -D --source . --bind {{serve_host}} --port {{serve_port}} --liveReloadPort {{serve_live_reload_port}}

# Build docs for production (override domain: HUGO_BASEURL="https://example.com" just docs build)
[no-cd]
build: all
    hugo --gc --minify --cleanDestinationDir --source . --baseURL "{{base_url}}"
    npx pagefind --site public

# Index docs for search (run after 'just docs build' or for local dev)
[no-cd]
index: all
    hugo --gc --minify --cleanDestinationDir --source . --baseURL "{{base_url}}"
    npx pagefind --site public
