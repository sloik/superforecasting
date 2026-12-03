#!/bin/sh
# Install this repository's commit guard.
#
# Git never clones `.git/hooks`, so a fresh checkout has no protection until
# this runs. Run it once after cloning, before your first commit.
#
# Usage: tools/install-hooks.sh [--force]
#   --force   replace an existing installed file that differs from its source
#
# Idempotent: a second run with the guard already in place writes nothing.

set -u

USAGE="usage: tools/install-hooks.sh [--force]"

FORCE=0
while [ "$#" -gt 0 ]; do
	case "$1" in
	--force) FORCE=1 ;;
	-h | --help)
		echo "$USAGE"
		exit 0
		;;
	*)
		echo "unknown argument: $1" >&2
		echo "$USAGE" >&2
		exit 2
		;;
	esac
	shift
done

ROOT=$(git rev-parse --show-toplevel) || exit 1
cd "$ROOT" || exit 1

# Relative to the repo root, and correct inside linked worktrees.
HOOKDIR=$(git rev-parse --git-path hooks) || exit 1
SOURCE="tools/hooks/pre-commit"
CHECKER="tools/check_tracked_paths.py"

for source in "$SOURCE" "$CHECKER"; do
	if [ ! -f "$source" ]; then
		echo "missing hook source: $ROOT/$source" >&2
		exit 1
	fi
done

mkdir -p "$HOOKDIR" || exit 1

CHANGED=0

install_file() {
	source="$1"
	name="$2"
	executable="$3"
	target="$HOOKDIR/$name"

	if [ -e "$target" ] && ! cmp -s "$source" "$target" && [ "$FORCE" -eq 0 ]; then
		echo "REFUSED: $name exists and differs from the tracked source." >&2
		echo "  tracked:   $ROOT/$source" >&2
		echo "  installed: $ROOT/$target" >&2
		echo "  diff them, then re-run with --force to replace it." >&2
		return 1
	fi

	if ! cmp -s "$source" "$target"; then
		cp "$source" "$target" || return 1
		echo "installed $name"
		CHANGED=1
	fi
	if [ "$executable" -eq 1 ] && [ ! -x "$target" ]; then
		chmod +x "$target" || return 1
		echo "enabled $name"
		CHANGED=1
	fi
}

# Keep the checker with the shared hooks so older worktrees can use the guard.
install_file "$CHECKER" superforecasting-check-tracked-paths.py 0 || exit 1
# One script under two names: git passes the message file to commit-msg only.
install_file "$SOURCE" pre-commit 1 || exit 1
install_file "$SOURCE" commit-msg 1 || exit 1

if [ "$CHANGED" -eq 0 ]; then
	echo "nothing to do — the commit guard is already installed."
fi

exit 0
