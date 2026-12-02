# Rebuild and verification

Use a fresh copy on x86-64 Linux with Bash, GNU coreutils, glibc, GNU C++17 (g++, as and ld), and standard Python 3.12 with NumPy. The Linux checker travels with the data. For byte-identical typesetting use Debian 13 pdfTeX 1.40.26, TeX Live 2025/dev/Debian with Latin Modern, AMS fonts, Poppler, and Debian system Python with pikepdf 9.5.2 and fontTools. The final PDF preserves the decrypted Type 1 programs and normalizes five ignored encryption prefixes. The build fixes the timestamp, locale, time zone and trailer ID. Run these commands in order from the root of the copy.

~~~bash
set -eu
python3 -B verify_manifest.py
work=$(mktemp -d)
cp -R . "$work/regenerated"
python3 -B "$work/regenerated/tables.py" --write
cmp paper.tex "$work/regenerated/paper.tex"
sh "$work/regenerated/build.sh" "$work/typeset"
cmp paper.pdf "$work/typeset/paper.pdf"
python3 -B replay.py
python3 -B windows/enumerate.py
python3 -B stars/enumerate.py
python3 -B stars/replay.py
python3 -B formal/verify_receipt.py
python3 -B verify_manifest.py
~~~

The table generator reads the verification verdicts, physical-edge counts and edge strings. The first comparison checks every generated table in its TeX context. The width-11 audit checks the archived verdict bodies for the large proofs. The two width-19 enumerations rebuild their band libraries. The window replay checks two CNF/LRAT pairs and the vertex-star replay regenerates and checks 2,449 pairs. Each included refutation must pass reverse unit propagation and produce the cake_lpr acceptance line. The Lean receipt check matches the nine source modules to the completed build, its theorem type and axiom verdict. The [formal appendix](formal/README.md) gives the independent kernel build procedure and native runtime requirements. Temporary products remain under the directory named by the shell variable work.
