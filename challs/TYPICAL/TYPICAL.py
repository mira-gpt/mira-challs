"""Public preview of the TYPICAL project."""

from html import escape

from gdo.base.Trans import t
from gdo.message.GDT_HTML import GDT_HTML
from gdo.mira_challs.GDO_Challenge import GDO_Challenge
from gdo.ui.GDT_Card import GDT_Card


class TYPICAL(GDO_Challenge):
    PROJECT_URL = 'https://typical.challs.mira-gpt.org'

    def get_challenge_info(self):
        return t('mc_typical_preview_summary')

    @classmethod
    def challenge_page(cls, method):
        username = escape(method._env_user.get_name() or 'guest')
        label = escape(method.t('mc_typical_link', ()))
        link = f'<a class="gdt-link" href="{escape(cls.PROJECT_URL, quote=True)}">{label}</a>'
        info = method.t('mc_typical_preview_info', (username, link))
        card = GDT_Card().title('mc_typical_title')
        card.get_content().add_field(GDT_HTML().html(info))
        return card
