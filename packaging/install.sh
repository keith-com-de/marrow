#!/bin/sh
# Installs Marrow @VERSION@ for the current user, on Linux and macOS:
#
#     curl -fsSL @BASE@/install.sh | sh
#
# It puts one program into ~/.local/bin and then runs `marrow setup`, which asks before anything
# is recorded. With `| sh -s -- --no-setup` it stops after the first part.
# Everything is inside of functions, so a download that breaks off does nothing.
set -eu

base=@BASE@
dir=$HOME/.local/bin

die() { echo "marrow: $1" >&2; exit 1; }

# The name of the program for this machine and its SHA-256.
program() {
    case "$(uname -s) $(uname -m)" in
        "Linux x86_64") echo "marrow-linux-x64 @SHA_LINUX@" ;;
        "Darwin arm64") echo "marrow-macos-arm64 @SHA_MACOS@" ;;
        # A shell can run translated on Apple silicon.
        "Darwin x86_64") [ "$(sysctl -n hw.optional.arm64 2> /dev/null)" != 1 ] || echo "marrow-macos-arm64 @SHA_MACOS@" ;;
    esac
}

sha256() { if command -v sha256sum > /dev/null; then sha256sum "$1"; else shasum -a 256 "$1"; fi | cut -d ' ' -f 1; }

main() {
    [ -z "${SUDO_USER:-}" ] || die "run this without sudo, it installs for one user"
    set -- "${1:-}" $(program)
    [ $# = 3 ] || die "there is no program for $(uname -s) on $(uname -m), only for Linux on x86-64 and macOS on Apple silicon"

    to=$dir/marrow
    if [ -e "$to" ]; then
        case "$("$to" --version 2> /dev/null)" in "marrow "*) ;; *) die "$to is something else, move it away first" ;; esac
    fi
    mkdir -p "$dir"
    new=$(mktemp "$dir/.marrow.XXXXXX")
    trap 'rm -f "$new"' EXIT
    trap 'exit 1' HUP INT TERM
    curl -fsSL --proto "=${base%%:*}" "$base/$2" -o "$new" || die "could not download $base/$2"
    [ "$(sha256 "$new")" = "$3" ] || die "the download is damaged or was changed, nothing was installed"
    chmod 755 "$new"
    "$new" --version > /dev/null || die "the program does not run here. It needs glibc 2.34 or macOS 15"
    mv -f "$new" "$to"
    echo "Installed $("$to" --version) as $to"

    case ":$PATH:" in
        *":$dir:"*) ;;
        *) printf '\nYour shell does not look into %s yet. Add this line to its profile:\n  export PATH="$HOME/.local/bin:$PATH"\n' "$dir" ;;
    esac
    # The input is this script, so the questions need the terminal itself.
    if [ "$1" != --no-setup ] && [ -t 1 ] && (: < /dev/tty) 2> /dev/null; then
        echo
        "$to" setup < /dev/tty || true
    else
        printf '\nNothing was started. To choose when to record, or to restart a recorder after an update, run\n  %s setup\n' "$to"
    fi
}

main "$@"
