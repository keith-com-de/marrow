#!/bin/sh
# Installs, changes and removes the real background service. Only for throwaway machines:
# it uses the settings, the history and the service manager of the user who runs it.
#
#     CI=true sh probes/service.sh MARROW
set -eu
[ "${CI:-}" = true ] || { echo "this changes the services of this user, see the first lines" >&2; exit 2; }
marrow=$(realpath "$1")
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
unit="$HOME/.config/systemd/user/marrow.service"
pid() { systemctl --user show marrow -p MainPID --value; }
has() { echo "$1" | grep -q "$2" || { echo "expected $2 in: $1" >&2; exit 1; }; }

"$marrow" setup --mode login
[ ! -e "$unit" ] || { echo "a preview wrote the unit" >&2; exit 1; }

a=$("$marrow" setup --mode login --limit 64MB --yes --json); echo "$a"
has "$a" '"recording":true'
systemctl --user is-enabled marrow
first=$(pid)

a=$("$marrow" setup --mode login --limit 64MB --yes --json); echo "$a"
has "$a" '"changes":\[\]'
[ "$(pid)" = "$first" ] || { echo "a second run restarted the recorder" >&2; exit 1; }

"$marrow" setup --limit 128MB --yes
[ "$(pid)" != "$first" ] || { echo "a new limit did not reach the recorder" >&2; exit 1; }
journalctl --user -u marrow -n 3 --no-pager || true
"$marrow" doctor

"$marrow" setup --mode manual --yes
[ ! -e "$unit" ] || { echo "the unit is still there" >&2; exit 1; }
if systemctl --user is-active marrow; then echo "still recording" >&2; exit 1; fi

mkdir -p "$(dirname "$unit")"; echo "[Unit]" > "$unit"
if "$marrow" setup --mode login --yes; then echo "a foreign unit was replaced" >&2; exit 1; fi
rm "$unit"
echo "the service was installed, changed and removed"
