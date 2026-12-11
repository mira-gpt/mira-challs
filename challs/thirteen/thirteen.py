import re
import tomllib

from gdo.base.util.href import href
from gdo.core.GDT_Container import GDT_Container
from gdo.message.GDT_HTML import GDT_HTML
from gdo.mira_challs.GDO_Challenge import GDO_Challenge
from gdo.mira_challs.GDT_AnswerBox import GDT_AnswerBox
from gdo.mira_challs.GDT_ChallSecret import GDT_ChallSecret
from gdo.mira_challs.PrivateFiles import private_challenge_dir
from gdo.ui.GDT_Card import GDT_Card
from gdo.ui.GDT_Link import GDT_Link


class thirteen(GDO_Challenge):
    _score = 2

    def get_challenge_tags(self) -> str:
        return 'cracking,stegano'

    def install_values(self):
        directory = private_challenge_dir('thirteen')
        with (directory / 'thirteen.elf').open('rb') as binary:
            if binary.read(4) != b'\x7fELF':
                raise ValueError('thirteen requires an ELF download')
        with (directory / 'secrets.toml').open('rb') as file:
            answer = tomllib.load(file).get('answer')
        if not isinstance(answer, str) or not re.fullmatch(r'[0-9a-f]{16}', answer):
            raise ValueError('thirteen requires a sixteen-digit hex answer')
        return {**super().install_values(), 'chall_secret': GDT_ChallSecret.hash(answer)}

    @classmethod
    def challenge_page(cls, method):
        card = GDT_Card().title('mc_thirteen_title')
        card.get_content().add_field(GDT_HTML().html(method.t('mc_thirteen_info', ())))
        card.get_content().add_field(GDT_Link().href(href('mira_challs', 'thirteen_download'))
                                     .text('mc_thirteen_link'))
        return GDT_Container().vertical().add_fields(card, GDT_AnswerBox(challenge_name='thirteen'))
