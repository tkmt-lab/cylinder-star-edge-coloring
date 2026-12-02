#!/bin/sh
# Usage: sh build.sh /absolute/path/to/new-directory
set -eu
source_dir=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
dest=${1:?provide the absolute path of a new directory}
case "$dest" in /*) ;; *) echo 'An absolute output path is required' >&2; exit 2 ;; esac
[ "$(/usr/bin/pdflatex --version | head -n 1)" = 'pdfTeX 3.141592653-2.6-1.40.26 (TeX Live 2025/dev/Debian)' ] || exit 2
unset TEXINPUTS TEXMFHOME TEXMFCNF TEXFORMATS TEXMFCONFIG TEXMFVAR TEXMFOUTPUT
mkdir -- "$dest"
cd -- "$dest"
cp "$source_dir/paper.tex" .
export LC_ALL=C TZ=UTC SOURCE_DATE_EPOCH=1795840164 FORCE_SOURCE_DATE=1
/usr/bin/pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error -file-line-error paper.tex > pass-1.txt
/usr/bin/pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error -file-line-error paper.tex > pass-2.txt
if grep -Ei 'undefined|Rerun to get|Label\(s\) may have changed|multiply defined|Overfull|LaTeX Warning|Package .* Warning' paper.log; then
    echo 'Check the final-pass diagnostics above' >&2
    exit 1
fi
/usr/bin/python3 "$source_dir/tools/font_streams.py" paper.pdf
/usr/bin/pdftotext -layout -enc UTF-8 paper.pdf paper.txt
/usr/bin/pdfinfo paper.pdf
sha256sum paper.tex paper.pdf paper.txt
