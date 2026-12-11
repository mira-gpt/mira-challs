from pathlib import Path

from gdo.base.Application import Application


def private_challenge_dir(name: str) -> Path:
    return Path(Application.file_path('protected/mira_challs')) / name
