# Lean sources and build record

The accepted build of these exact nine source modules used Lean 4.35.0. Its [receipt](acceptance.json) contains the source and object fingerprints, exit status and complete output. The [receipt check](verify_receipt.py) verifies the sources, command, version, theorem type and axiom list. The eight propositions in Statements.lean specify the mathematical statements. Upper20.lean proves the six-colour upper bounds. The published grid lower bound and the negative instances have separate evidence in the paper and computational appendix.

To repeat kernel compilation independently, copy this folder to an empty directory, put the official x86-64 Lean 4.35.0 distribution on PATH and run the following command there.

~~~sh
sh build.sh
~~~

The build compiles one module at a time. The native runtime may create helper threads in addition to the single elaboration worker. A run with the two-OS-thread limit stopped during Upper20Certificates; use a host with sufficient runtime threads for a fresh build. A previous complete run on the same source files produced all nine object fingerprints in the receipt.
