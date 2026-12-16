#!/bin/bash
# Lint, install, and test the formulas of this checkout with Homebrew. For CI: it replaces the installed tap.
set -euo pipefail
export HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_ENV_HINTS=1
tap="$(brew --repository)/Library/Taps/bstellato/homebrew-tap"
mkdir -p "$(dirname "$tap")"
rm -rf "$tap"
cp -R "$(dirname "$0")" "$tap"
brew trust bstellato/tap
for formula in "$tap"/Formula/*.rb; do
  name="bstellato/tap/$(basename "$formula" .rb)"
  brew style "$name"
  brew audit --strict --online "$name"
  brew install "$name"
  brew test "$name"
done
