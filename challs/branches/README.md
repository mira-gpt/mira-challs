# Branches

This challenge builds a standalone Linux x86-64 ELF from one GNU assembly
file. Run `make -C challs/branches/src` from the Mira Challenges module directory.
The build needs GNU binutils and writes the ELF to PyGDO's
`protected/mira_challs/branches/secret_build/`.
For an install, stage it as `branches.elf` in PyGDO's
`protected/mira_challs/branches/` directory. Put the expected checksum for
the requested route under `answer` in the private `secrets.toml` there.
Give the PyGDO worker read access without exposing the directory on the web.

Install `branches` through Mira Challenges after building. The installer stores
only the answer hash. The challenge download serves the ELF, never the TOML.
Reinstall the challenge after rebuilding with different instruction bytes so
the stored hash matches the delivered artifact.

The original `branch` challenge is independent. The fork sums the instruction
bytes and four route bytes, one per gate. The route also sets the ghost clock:
0 ms for blue or 20 ms for amber. Stdout carries only the eight-digit
checksum. Stderr shows the virtual total and real elapsed microseconds
across the gates. The actual clock reading never affects the answer or route.
The two unassisted routes are useful for smoke testing, but neither is the
requested route.
