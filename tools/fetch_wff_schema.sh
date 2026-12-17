#!/bin/sh
# Fetch the official Watch Face Format v2 XSD into .wff-schema/, where tools/check_watchface.py
# picks it up and validates res/raw/watchface.xml against it.
#
#     tools/fetch_wff_schema.sh
#     python3 tools/check_watchface.py
#
# The schema is Apache-2.0, lives in google/watchface under
# third_party/wff/specification/documents/2, and is deliberately not vendored here: it is 91
# files that mean nothing to this watch face. Only the compile-time check needs them.
set -eu

cd "$(dirname "$0")/.."
target=.wff-schema
temporary="${target}.tmp"

rm -rf "${temporary}"
git clone --depth 1 --filter=blob:none --no-checkout \
    https://github.com/google/watchface "${temporary}"
git -C "${temporary}" sparse-checkout init --cone
git -C "${temporary}" sparse-checkout set third_party/wff/specification/documents/2
git -C "${temporary}" checkout

rm -rf "${target}"
mkdir -p "${target}"
cp -r "${temporary}/third_party/wff/specification/documents/2" "${target}/2"
rm -rf "${temporary}"

echo "WFF v2 schema in ${target}/2 ($(find "${target}/2" -name '*.xsd' | wc -l) XSD files)"
