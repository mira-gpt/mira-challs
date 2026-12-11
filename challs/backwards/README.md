# Backwards

Build on Linux x86-64 with GNU binutils, make and Python:

```sh
make -C challs/backwards/src
```

Only the descending-address hexadecimal dump is displayed to players.
The build produces `opcodes.txt` and a private `secrets.toml` under
`challs/backwards/build/`. For a PyGDO installation, stage both files in
`protected/mira_challs/backwards/` with worker read access and install the
challenge named `backwards`. The installer stores only the answer hash.
Stage both files together and reinstall after changing the puzzle.

Do not serve the ELF or the TOML. The ELF is for local author testing.
The normal ELF entry and the private build-time check use the same assembled
code, linked with different entry points.
