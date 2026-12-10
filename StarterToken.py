"""Account-bound proof for the TisSeaPee challenge."""
import hmac
import os
from pathlib import Path
import re

from gdo.base.Application import Application
from gdo.core.ChallengeToken import issue, read_secret


def starter_secret():
    path = os.environ.get('PYGDO_TISSEAPEE_SECRET_PATH') or Application.file_path(
        'protected/mira_challs/TisSeaPee.key')
    return read_secret(Path(path))


def starter_token(user):
    user_id = str(user.get_effective_user().get_id())
    if not re.fullmatch(r'[1-9][0-9]*', user_id):
        raise ValueError('TisSeaPee requires an account')
    return issue(starter_secret(), 'tisseapee1', user_id)


def accepts_starter_token(answer, user):
    if not isinstance(answer, str) or len(answer) > 512:
        return False
    answer = answer.strip()
    if not re.fullmatch(r'tisseapee1\.[A-Za-z0-9_-]+\.[0-9a-f]{64}', answer):
        return False
    return hmac.compare_digest(starter_token(user), answer)
