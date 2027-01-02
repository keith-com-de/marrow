#!/bin/sh
# Installs Marrow @VERSION@ for the current user, on Linux and macOS:
#
#     curl -fsSL @BASE@/install.sh | sh
#
# It puts one program into ~/.local/bin and then runs `marrow setup`, which asks before anything
# is recorded. With `| sh -s -- --no-setup` it stops after the first part. Marrow comes in two
# sizes. --full adds the window and the icons in the taskbar, --minimal leaves them out and removes
# them if they are there. Without either an update keeps the size, and a first installation asks.
# Everything is inside of functions, so a download that breaks off does nothing.
set -eu

base=@BASE@
dir=$HOME/.local/bin
data=${XDG_DATA_HOME:-$HOME/.local/share}
app=$HOME/Applications/Marrow.app
plasma=$data/plasma/plasmoids/io.github.keith-com-de.marrow

die() { echo "marrow: $1" >&2; exit 1; }

# The names of the program and of the archive for the desktop for this machine, each with its SHA-256.
program() {
    case "$(uname -s) $(uname -m)" in
        "Linux x86_64") echo "marrow-linux-x64 @SHA_LINUX@ marrow-desktop-linux-x64.tar.gz @SHA_DESKTOP_LINUX@" ;;
        "Darwin arm64") echo "marrow-macos-arm64 @SHA_MACOS@ marrow-desktop-macos-arm64.tar.gz @SHA_DESKTOP_MACOS@" ;;
        # A shell can run translated on Apple silicon.
        "Darwin x86_64") [ "$(sysctl -n hw.optional.arm64 2> /dev/null)" != 1 ] || echo "marrow-macos-arm64 @SHA_MACOS@ marrow-desktop-macos-arm64.tar.gz @SHA_DESKTOP_MACOS@" ;;
    esac
}

sha256() { if command -v sha256sum > /dev/null; then sha256sum "$1"; else shasum -a 256 "$1"; fi | cut -d ' ' -f 1; }

# fetch NAME SHA256 FILE WHAT-HAPPENED
fetch() {
    curl -fsSL --proto "=${base%%:*}" "$base/$1" -o "$3" || die "could not download $base/$1"
    [ "$(sha256 "$3")" = "$2" ] || die "the download is damaged or was changed, $4"
}

# Whether nothing or one of our programs is at $1.
free() {
    [ -e "$1" ] || return 0
    case "$("$1" --version 2> /dev/null)" in "marrow "*) ;; *) return 1 ;; esac
}

ours() { grep -q 'Written by Marrow' "$1" 2> /dev/null; }

# Adds the window and the icons and says so in $added. $1 and $2 are the archive and its SHA-256.
desktop() {
    for name in marrow-tray marrow-window; do free "$dir/$name" || die "$dir/$name is something else, move it away first"; done
    parts=$(mktemp -d "$dir/.marrow-desktop.XXXXXX")
    fetch "$1" "$2" "$parts/archive" "the window and the icons were not installed"
    tar -xzf "$parts/archive" -C "$parts"
    "$parts/marrow-tray" --version > /dev/null || die "the icons for the taskbar do not run here"
    window=$parts/marrow-window
    [ "$(uname -s)" != Darwin ] || window=$parts/Marrow.app/Contents/MacOS/marrow-window
    if ! "$window" --version > /dev/null; then
        echo "The window does not run here, so neither it nor the icons were installed. It needs glibc 2.38 and" >&2
        echo "the libraries of a desktop: Wayland, XCB, xkbcommon, FreeType, HarfBuzz and Fontconfig." >&2
        return 0
    fi
    if [ "$(uname -s)" = Darwin ]; then
        if [ -e "$app" ] && ! grep -q io.github.keith-com-de.marrow "$app/Contents/Info.plist" 2> /dev/null; then
            die "$app is something else, move it away first"
        fi
        mkdir -p "${app%/*}"
        rm -rf "$app"
        mv "$parts/Marrow.app" "$app"
        echo "Installed the window as $app"
    else
        mv -f "$parts/marrow-window" "$dir/marrow-window"
        icon=$data/icons/hicolor/256x256/apps/marrow.png
        entry=$data/applications/marrow.desktop
        mkdir -p "${icon%/*}" "${entry%/*}"
        if [ ! -e "$entry" ] || ours "$entry"; then
            mv -f "$parts/marrow.png" "$icon"
            printf '%s\n' '[Desktop Entry]' '# Written by Marrow' 'Type=Application' 'Name=Marrow' 'Comment=System monitor that remembers' \
                "Exec=\"$dir/marrow-window\"" "Icon=$icon" 'Categories=System;Monitor;' 'StartupWMClass=marrow-window' 'Actions=settings;' \
                '[Desktop Action settings]' 'Name=Settings' 'Name[de]=Einstellungen' "Exec=\"$dir/marrow-window\" --settings" > "$entry"
        fi
        echo "Installed the window as $dir/marrow-window, it is in the menu of your programs"
        # Only KDE can use this, and an update brings it along.
        case "${XDG_CURRENT_DESKTOP:-}" in *KDE*) kde=yes ;; *) kde= ;; esac
        if [ -n "$kde" ] || [ -e "$plasma" ]; then
            mkdir -p "${plasma%/*}"
            rm -rf "$plasma"
            mv "$parts/plasma" "$plasma"
            echo "Installed a wider display for the panel of KDE. Right-click the panel, choose to add widgets and look for Marrow"
        fi
    fi
    mv -f "$parts/marrow-tray" "$dir/marrow-tray"
    added=yes
}

# Takes the window and the icons away again. Only files of ours, and the history and the settings stay.
minimal() {
    entry=$data/applications/marrow.desktop
    found=
    if [ -e "$dir/marrow-tray" ]; then
        free "$dir/marrow-tray" || die "$dir/marrow-tray is something else and stays, nothing was removed"
        # This also takes them out of the programs that start at login.
        "$dir/marrow-tray" --off || die "the icons in the taskbar could not be switched off, nothing was removed"
        rm -f "$dir/marrow-tray"
        found=yes
    fi
    # A window that misses a library today cannot tell its name, but its entry in the menu can.
    if [ -e "$dir/marrow-window" ] && { ours "$entry" || free "$dir/marrow-window"; }; then rm -f "$dir/marrow-window"; found=yes; fi
    if ours "$entry"; then rm -f "$entry" "$data/icons/hicolor/256x256/apps/marrow.png"; found=yes; fi
    if [ -e "$plasma" ]; then rm -rf "$plasma"; found=yes; fi
    if [ "$(uname -s)" = Darwin ] && grep -q io.github.keith-com-de.marrow "$app/Contents/Info.plist" 2> /dev/null; then rm -rf "$app"; found=yes; fi
    [ -z "$found" ] || echo "Removed the window and the icons. This is Marrow Minimal now, the history and the settings stay"
}

main() {
    [ -z "${SUDO_USER:-}" ] || die "run this without sudo, it installs for one user"
    setup=yes want= on= added=
    for option; do
        case "$option" in
            --no-setup) setup=no ;;
            --full) want=yes ;;
            --minimal) want=no ;;
            *) die "there is no option $option" ;;
        esac
    done
    set -- $(program)
    [ $# = 4 ] || die "there is no program for $(uname -s) on $(uname -m), only for Linux on x86-64 and macOS on Apple silicon"

    to=$dir/marrow
    free "$to" || die "$to is something else, move it away first"
    mkdir -p "$dir"
    new=$(mktemp "$dir/.marrow.XXXXXX")
    parts=
    trap 'rm -f "$new"; [ -z "$parts" ] || rm -rf "$parts"' EXIT
    trap 'exit 1' HUP INT TERM
    fetch "$1" "$2" "$new" "nothing was installed"
    chmod 755 "$new"
    "$new" --version > /dev/null || die "the program does not run here. It needs glibc 2.34 or macOS 15"
    mv -f "$new" "$to"
    echo "Installed $("$to" --version) as $to"

    # The input is this script, so the questions need the terminal itself.
    asks=no
    if [ $setup = yes ] && [ -t 1 ] && (: < /dev/tty) 2> /dev/null; then asks=yes; fi
    # An update brings along what is there. On a computer without a screen nobody is asked.
    [ -n "$want" ] || [ ! -e "$dir/marrow-tray" ] || want=yes
    if [ -z "$want" ] && [ $asks = yes ] && [ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}$([ "$(uname -s)" != Darwin ] || echo screen)" ]; then
        printf '\n%s\n%s\n%s\n%s' 'Marrow comes in two sizes. You can change this later.' \
            '  Minimal  records in the background and shows everything in the terminal' \
            '  Full     also a window with the history, and small icons in the taskbar that show the load' \
            'Minimal or Full? [M/f] '
        read -r answer < /dev/tty || answer=
        case "$answer" in [fF]*) want=yes on=yes ;; esac
    fi
    # Icons that are already there have to start again with the new version.
    [ ! -e "${XDG_CONFIG_HOME:-$HOME/.config}/marrow/taskbar" ] || on=yes
    if [ "$want" = yes ]; then desktop "$3" "$4"; fi
    if [ "$want" = no ]; then minimal; fi
    if [ "$added" = yes ]; then
        if [ "$on" = yes ]; then
            if "$dir/marrow-tray" --on; then echo "The icons are in the taskbar. Their menu leads to the settings"; fi
            case "${XDG_CURRENT_DESKTOP:-}" in GNOME) echo "GNOME shows them only with the extension AppIndicator" ;; esac
        else
            printf 'The icons in the taskbar are off. To switch them on, run\n  %s --on\n' "$dir/marrow-tray"
        fi
    fi

    case ":$PATH:" in
        *":$dir:"*) ;;
        *) printf '\nYour shell does not look into %s yet. Add this line to its profile:\n  export PATH="$HOME/.local/bin:$PATH"\n' "$dir" ;;
    esac
    if [ $asks = yes ]; then
        echo
        "$to" setup < /dev/tty || true
    else
        printf '\nNo recorder was started. To choose when to record, or to restart a recorder after an update, run\n  %s setup\n' "$to"
    fi
}

main "$@"
