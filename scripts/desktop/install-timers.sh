#!/usr/bin/env bash
# Install the GrimsTrade desktop jobs as systemd user timers (data-exit-2;
# docs/data-sources.md, "The runner's data path"). No sudo: user units only.
#
#   scripts/desktop/install-timers.sh [CHECKOUT]
#
# CHECKOUT: the GrimsTrade checkout the jobs run from (default: this script's own); it needs a
# `local.toml` with `[cache] root`, `[marketdata] env_file` and `[marketdata] config_file` (see
# local.toml.example and docs/data-sources.md, "Installing the desktop jobs"). Keep it on `main`
# and up to date (`git pull`); the jobs never pull code themselves.
#
#   grimstrade-intraday.timer  hourly: crypto hours, funding, open interest -> <cache root>/intraday-desktop/
#   grimstrade-ledger.timer    daily 07:15 UTC and at boot if missed: the private ledger ->
#                              <cache root>/private-ledger/ (never committed or pushed anywhere;
#                              reads the record read-only over anonymous https, no SSH)
#
# Persistent=true runs a missed job once the desktop is back on; the collector logs the gap.
# Enabled by this script; stop with `systemctl --user disable --now grimstrade-intraday.timer`.
set -euo pipefail
checkout=$(cd "${1:-$(dirname "$0")/../..}" && pwd)
[ -f "$checkout/local.toml" ] || { echo "no local.toml in $checkout" >&2; exit 1; }
uv=$(command -v uv) || { echo "uv not found" >&2; exit 1; }
units="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"
mkdir -p "$units"

service() { # name, job args
  cat > "$units/grimstrade-$1.service" <<UNIT
[Unit]
Description=GrimsTrade desktop job: $1 (docs/data-sources.md)

[Service]
Type=oneshot
WorkingDirectory=$checkout
ExecStart=$uv run --no-dev python -m grimstrade.desktop $2
Nice=10
UNIT
}

service intraday "intraday"
service ledger "ledger"
cat > "$units/grimstrade-intraday.timer" <<UNIT
[Unit]
Description=GrimsTrade hourly collector

[Timer]
OnCalendar=*-*-* *:07:00
Persistent=true
RandomizedDelaySec=120

[Install]
WantedBy=timers.target
UNIT
cat > "$units/grimstrade-ledger.timer" <<UNIT
[Unit]
Description=GrimsTrade private ledger rebuild

[Timer]
OnCalendar=*-*-* 07:15:00 UTC
Persistent=true

[Install]
WantedBy=timers.target
UNIT
systemctl --user daemon-reload
systemctl --user enable --now grimstrade-intraday.timer grimstrade-ledger.timer
systemctl --user list-timers 'grimstrade-*' --no-pager
