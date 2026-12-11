# Branches

This challenge builds a standalone Linux x86-64 ELF from one GNU assembly
file. Run `make -C challs/branch/src` from the Mira Challenges module directory.
The build needs GNU binutils and places the ELF in PyGDO's
`protected/mira_challs/branch/secret_build/`.
For an install, stage it as `branches.elf` under PyGDO's
`protected/mira_challs/branch/` directory. Supply the corresponding answer
in the private `secrets.toml` alongside it, using the key `answer`.
The build never creates or overwrites that file.
Give the PyGDO worker read access without exposing the directory on the web.

Install `branch` through Mira Challenges after building. The installer stores
only the answer hash. The challenge download serves the ELF, never the TOML.
Reinstall the challenge after rebuilding with different instruction bytes so
the stored hash matches the delivered artifact.
