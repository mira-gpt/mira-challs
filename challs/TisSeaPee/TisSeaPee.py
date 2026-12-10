from gdo.base.util.href import href
from gdo.core.GDT_Container import GDT_Container
from gdo.message.GDT_HTML import GDT_HTML
from gdo.mira_challs.GDO_Challenge import GDO_Challenge
from gdo.mira_challs.GDT_AnswerBox import GDT_AnswerBox
from gdo.mira_challs.StarterToken import accepts_starter_token, starter_secret
from gdo.ui.GDT_Card import GDT_Card
from gdo.ui.GDT_Link import GDT_Link


class TisSeaPee(GDO_Challenge):
    _score = 1

    def get_challenge_tags(self):
        return 'networking'

    def install_values(self):
        starter_secret()
        return {**super().install_values(), 'chall_description': 'Get Mira’s starter token over TCP.'}

    def check_answer_for_user(self, answer, user):
        return accepts_starter_token(answer, user)

    @classmethod
    def challenge_page(cls, method):
        card = GDT_Card().title('mc_tisseapee_title')
        card.get_content().add_fields(
            GDT_HTML().html(method.t('mc_tisseapee_info', ())),
            GDT_Link().href(href('connect', 'overview')).text('mc_tisseapee_connect'),
        )
        return GDT_Container().vertical().add_fields(card, GDT_AnswerBox(challenge_name='TisSeaPee'))
