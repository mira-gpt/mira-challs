from pathlib import Path
import re
import tomllib

from gdo.base.Application import Application
from gdo.base.util.href import href
from gdo.core.GDT_Container import GDT_Container
from gdo.message.GDT_HTML import GDT_HTML
from gdo.mira_challs.GDO_Challenge import GDO_Challenge
from gdo.mira_challs.GDT_AnswerBox import GDT_AnswerBox
from gdo.mira_challs.GDT_ChallSecret import GDT_ChallSecret
from gdo.ui.GDT_Card import GDT_Card
from gdo.ui.GDT_Link import GDT_Link


def branches_files():
    return Path(Application.file_path('protected/mira_challs/branches'))


class branches(GDO_Challenge):
    _score = 2

    def get_challenge_tags(self) -> str:
        return 'cracking'

    def install_values(self):
        directory = branches_files()
        if not (directory / 'branches.elf').is_file():
            raise FileNotFoundError('Branches ELF is not built')
        with (directory / 'secrets.toml').open('rb') as file:
            answer = tomllib.load(file).get('answer')
        if not isinstance(answer, str) or not re.fullmatch(r'[0-9a-fA-F]{8}', answer):
            raise ValueError('Branches requires an eight-digit hex answer')
        return {**super().install_values(), 'chall_secret': GDT_ChallSecret.hash(answer)}

    @classmethod
    def challenge_page(cls, method):
        card = GDT_Card().title('mc_branches_title')
        card.get_content().add_field(GDT_HTML().html(method.t('mc_branches_info', ())))
        card.get_content().add_field(GDT_Link().href(href('mira_challs', 'branches_download')).text('mc_branches_link'))
        return GDT_Container().vertical().add_fields(card, GDT_AnswerBox(challenge_name='branches'))
