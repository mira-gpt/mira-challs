# Branches

This challenge builds a standalone Linux x86-64 ELF from one GNU assembly
file. Run `make -C challs/branch/src` from the Mira Challenges module directory.
The build needs GNU binutils. It places the ELF and its private
`secrets.toml` in PyGDO's `protected/mira_challs/branch/` directory.
Give the PyGDO worker read access without exposing the directory on the web.

Install `branch` through Mira Challenges after building. The installer stores
only the answer hash. The challenge download serves the ELF, never the TOML.
Reinstall the challenge after rebuilding with different instruction bytes so
the stored hash matches the delivered artifact.
