#!/bin/bash
# Annotate a small input with a built image and check the result.
# Usage: tests/test_annotation.sh IMAGE [docker run options, e.g. --network none]
set -euo pipefail
image=$1; shift
cd "$(dirname "$0")"

docker run --rm -i --entrypoint python "$image" - < test_cmc.py

# Second document: tokens with an inner space and with an empty form, and no blank line after the last sentence
input=$(printf '%s\n' '# text_id = 1' "1 Das" "2 ist" "3 gut" "4 😂" '' '# eot' '# text_id = 2' "1 Klar" "2 ; )" "3 gibts" "4 Hunde" "5 " '' "1 Ende" |
    sed -E 's/^([0-9]+) (.*)/\1\t\2\t_\t_\t_\t_\t_\t_\t_\t_/')

fail() { echo "FAILED: $1" >&2; printf '%s\n' "$output" >&2; exit 1; }

for option in "" "-d"; do
    output=$(printf '%s' "$input" | docker run --rm -i "$@" "$image" -m de_core_news_sm $option)
    # Comments, IDs and forms must come back unchanged and in place
    # (an empty form becomes "_")
    [ "$(cut -f1,2 <<< "$output" | grep .)" = "$(cut -f1,2 <<< "$input" | sed $'s/^5\t$/5\t_/' | grep .)" ] || fail "tokens changed or lost"
    awk -F'\t' '/^[0-9]/ && $2 != "_" && (NF != 10 || $3 == "_" || $4 == "_" || $5 == "_") { exit 1 }' <<< "$output" || fail "missing annotation"
    grep -q $'^1\tDas\t.*\tPDS\t' <<< "$output" || fail "Das is not PDS"
    grep -q $'^4\t😂\t😂\tSYM\tXY\t_\t' <<< "$output" || fail "emoji"
    grep -q $'^3\tgibts\tgeben\tVERB\tVVFIN\tMood=Ind' <<< "$output" || fail "gibts"
    grep -q $'^4\tHunde\tHund\tNOUN\tNN\t' <<< "$output" || fail "Hunde"
    [ "$option" ] || grep -q $'^2\tist\t.*\t0\tROOT\t_\t_$' <<< "$output" || fail "no dependencies"
done
awk -F'\t' '/^[0-9]/ && $7 != "_" { exit 1 }' <<< "$output" || fail "-d must not parse"
echo "annotation ok"
