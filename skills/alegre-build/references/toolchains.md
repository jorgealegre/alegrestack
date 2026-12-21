# Maintain toolchains and dependencies

Use the package manifests, lockfiles, supported compilers and check commands named in the project settings. For an upgrade, identify the owning manifest and downstream apps, read the upstream release and migration guidance, change one independently reversible dependency or compatible family, resolve it in the normal toolchain and inspect the lockfile diff. Build real consumers and exercise the feature that depends on the package. For multiple apps sharing a wire schema, verify their contract fixtures before advancing their pins.

For unexpectedly long Swift type checking, isolate the slow file or expression using the project's toolchain diagnostics and a repeatable build. Time a build with the same configuration before and after splitting or explicitly typing the expression. Configure a deadline on the specific build command or CI job. Cancel only that invocation; a machine-wide compiler killer can terminate another stream's work.

For fast feedback during edits, keep a single project build or lint command callable from the terminal and CI. A host-specific post-edit hook can invoke that command for relevant files; it should resolve paths within the checkout and report failures. The project owns its language options and any format-on-write choice.

When a POSIX build lacks a deadline, invoke the [timed build runner](../scripts/timed-build.py) with seconds followed by the configured build command and its arguments. It returns the command's status or 124 after terminating the process group it created. This is an elapsed-time limit on the owned build; choose a limit from the project's observed timings. A runner that launches independent daemons needs its own teardown.
