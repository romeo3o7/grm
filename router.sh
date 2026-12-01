#!/usr/bin/env bash
usage() {
	cat <<'EOF'
usage: grm <command> [args]
	list                 List maintained packages

	in|install           Install the latest release of owner/repo

	up|update            Check for packages latest versions then update interactively
	                     you could specify one Package to update instead. "up owner/repo"

	rm                   Remove a package. "rm owner/repo"

environment(optional):
	GRM_PROGRAMS_DIR     where packages live
	GRM_BIN_DIR          where symlinks are made
	GITHUB_TOKEN         lifts the 60 requests/hour API limit
EOF
}
formatChecker() {
	if [[ "$1" =~ ^[^/]+/[^/]+$ ]]; then return 0
	else
		echo "Make Sure it Matche the owner/package_name format!"
		return 1
	fi
}
script_path=$(readlink -f "${BASH_SOURCE[0]}")
script_dir=$(dirname "$script_path")

case "${1:-}" in
	in|install)
		if [[ -z "${2:-}" ]]; then
			printf "specify a url\n" >&2
			exit 1
		fi
		if ! formatChecker $2; then
			exit 1
		fi
		owner="${2%/*}"
		pkg="${2#*/}"
		exec python3 "$script_dir/controller.py" install "$owner" "$pkg"
	;;
	up|update)
		if [[ -z ${2:-} ]]; then
			exec python3 "$script_dir/controller.py" up_all
		fi
		if ! formatChecker $2; then
			exit 1
		fi

		owner="${2%/*}"
		pkg="${2#*/}"
		exec python3 "$script_dir/controller.py" up_one "$owner" "$pkg"
	;;
	rm)
		if [[ -z ${2:-} ]]; then
			printf "Specify a package\n" >&2
			exit 1
		fi
		if ! formatChecker $2; then
			exit 1
		fi
		owner="${2%/*}"
		pkg="${2#*/}"
		exec python3 "$script_dir/controller.py" remove "$owner" "$pkg"
	;;
	list)
		exec python3 "$script_dir/controller.py" list
	;;
	""|help|-h|--help)
		usage
	;;
	*)
		usage
		exit 1
	;;
esac
