#!/bin/sh
# Original TOS wrapper, MIT. Never echo or enable tracing of the pepper.
set -eu
umask 077
data_dir=/data
pepper_file="$data_dir/.tos-api-key-pepper"

fail() {
    printf '%s\n' "Homebox TOS initialization failed: $1" >&2
    exit 1
}

if [ -n "${HBOX_AUTH_API_KEY_PEPPER:-}" ]; then
    [ "${#HBOX_AUTH_API_KEY_PEPPER}" -ge 32 ] || fail 'externally supplied pepper is shorter than 32 bytes'
else
    [ ! -L "$pepper_file" ] || fail 'pepper file must not be a symbolic link'
    if [ -e "$pepper_file" ] && [ ! -f "$pepper_file" ]; then
        fail 'pepper path is not a regular file'
    fi
    if [ ! -e "$pepper_file" ]; then
        tmp="$(mktemp "$data_dir/.tos-pepper.XXXXXX")" || fail "data directory must be writable by the container user (uid $(id -u))"
        trap 'rm -f "$tmp"' 0
        trap 'exit 1' 1 2 15
        dd if=/dev/urandom bs=48 count=1 2>/dev/null | base64 | tr -d '\r\n' > "$tmp"
        [ "$(wc -c < "$tmp")" -eq 64 ] || fail 'random pepper generation failed'
        chmod 600 "$tmp"
        # Hard-link creation is atomic and cannot overwrite an existing file.
        if ln "$tmp" "$pepper_file" 2>/dev/null; then
            :
        elif [ ! -f "$pepper_file" ] || [ -L "$pepper_file" ]; then
            fail 'atomic pepper initialization failed; check data filesystem permissions'
        fi
        rm -f "$tmp"
        trap - 0 1 2 15
    fi
    [ ! -L "$pepper_file" ] && [ -f "$pepper_file" ] || fail 'pepper file is not a regular file'
    HBOX_AUTH_API_KEY_PEPPER="$(cat "$pepper_file")" || fail 'pepper file is not readable'
    [ "${#HBOX_AUTH_API_KEY_PEPPER}" -eq 64 ] || fail 'persisted pepper has an invalid length; restore its backup instead of deleting it'
    case "$HBOX_AUTH_API_KEY_PEPPER" in
        *[!A-Za-z0-9+/=]*) fail 'persisted pepper has invalid characters' ;;
    esac
    export HBOX_AUTH_API_KEY_PEPPER
fi

exec /app/api "$@"
