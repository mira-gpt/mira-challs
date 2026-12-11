# Section31

A tiny Linux x86-64 ELF prints a password. Can you find the right one?

Maintainers: keep the private `src/` and `secrets.toml` under PyGDO's
`protected/mira_challs/Section31/`, not inside the published module tree.
From the PyGDO root, build with
`make -C protected/mira_challs/Section31/src OUT=..`. The build needs GNU
binutils and Python 3.11+. Give the worker read access to `section31.elf`
and its matching `secrets.toml`, then install `Section31` through Mira
Challenges. The download serves only the ELF.
