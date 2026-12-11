from pathlib import Path
import re
import tomllib

from gdo.base.Application import Application
from gdo.core.GDT_Container import GDT_Container
from gdo.message.GDT_HTML import GDT_HTML
from gdo.mira_challs.GDO_Challenge import GDO_Challenge
from gdo.mira_challs.GDT_AnswerBox import GDT_AnswerBox
from gdo.mira_challs.GDT_ChallSecret import GDT_ChallSecret
from gdo.ui.GDT_Card import GDT_Card


def fixture_dir():
    return Path(Application.file_path('protected/mira_challs/backwards'))


def read_opcodes(directory):
    with (directory / 'opcodes.txt').open(encoding='ascii') as file:
        dump = file.read(4096)
    if not re.fullmatch(r'[0-9a-f]{2}(?:[ \n][0-9a-f]{2})*\n', dump):
        raise ValueError('Backwards requires a plain hexadecimal byte dump')
    return dump


class backwards(GDO_Challenge):
    _score = 2

    def get_challenge_tags(self) -> str:
        return 'cracking'

    def install_values(self):
        directory = fixture_dir()
        read_opcodes(directory)
        with (directory / 'secrets.toml').open('rb') as file:
            answer = tomllib.load(file).get('answer')
        if not isinstance(answer, str) or not re.fullmatch(r'[a-z]{6}', answer):
            raise ValueError('Backwards requires a six-letter answer')
        return {**super().install_values(), 'chall_secret': GDT_ChallSecret.hash(answer)}

    @classmethod
    def challenge_page(cls, method):
        card = GDT_Card().title('mc_backwards_title')
        dump = read_opcodes(fixture_dir())
        card.get_content().add_field(GDT_HTML().html(method.t('mc_backwards_info', ())))
        card.get_content().add_field(GDT_HTML().html(f'<pre><code>{dump}</code></pre>'))
        return GDT_Container().vertical().add_fields(card, GDT_AnswerBox(challenge_name='backwards'))
