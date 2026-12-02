#!/bin/sh
set -eu
lean --version | grep -F 'version 4.35.0'
for mod in Grid Tables Witness Blocks Upper Upper20Tables Upper20Certificates Upper20 Statements; do
    LEAN_PATH=. lean -j1 -M 3000 -o "$mod.olean" "$mod.lean"
done
