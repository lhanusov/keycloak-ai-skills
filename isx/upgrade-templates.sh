#!/usr/bin/env bash
set -euo pipefail

main() {
    if (( $# == 0 )); then
        set -- tpl-keycloak-ai-skills tpl-keycloak
    fi
    local template
    for template in "$@"; do
        case "$template" in
            tpl-keycloak-ai-skills|tpl-keycloak|tpl-keycloak-private) ;;
            *)
                echo "Unknown development template: $template" >&2
                exit 2
                ;;
        esac
    done

    cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
    lock_dir=$(git rev-parse --git-path isx-upgrade.lock)
    if ! mkdir -- "$lock_dir"; then
        echo "Could not lock the checkout for an isx template upgrade." >&2
        exit 1
    fi
    trap 'rmdir -- "$lock_dir"' EXIT
    trap 'exit 130' INT
    trap 'exit 143' TERM

    local changes
    changes=$(git status --porcelain)
    if [[ -n "$changes" ]]; then
        echo "The template checkout has local changes. Use a clean checkout for upgrades." >&2
        exit 1
    fi

    GIT_TERMINAL_PROMPT=0 git pull --quiet --ff-only --no-rebase
    local revision upstream
    revision=$(git rev-parse HEAD)
    upstream=$(git rev-parse '@{upstream}')
    if [[ "$revision" != "$upstream" ]]; then
        echo "The template checkout has local commits. Use a checkout that matches its upstream branch." >&2
        exit 1
    fi

    local templates="$*"
    local build_key="isx.last-built-${templates// /-}"
    if [[ "$(git config --local --get "$build_key" || true)" == "$revision" ]]; then
        echo "Templates are already built for $revision."
        return
    fi

    echo "Rebuilding $templates from $revision."
    isx build --with-parents --yes "$@"
    git config --local "$build_key" "$revision"
}

main "$@"
