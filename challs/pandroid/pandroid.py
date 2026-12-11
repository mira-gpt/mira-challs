from gdo.base.util.href import href
from gdo.core.GDT_Container import GDT_Container
from gdo.message.GDT_HTML import GDT_HTML
from gdo.mira_challs.GDO_Challenge import GDO_Challenge
from gdo.mira_challs.GDT_AnswerBox import GDT_AnswerBox
from gdo.mira_challs.PandroidToken import accepts_pandroid_token, pandroid_secret
from gdo.ui.GDT_Card import GDT_Card
from gdo.ui.GDT_Link import GDT_Link


class pandroid(GDO_Challenge):
    _score = 1

    def get_challenge_tags(self):
        return 'networking'

    def install_values(self):
        pandroid_secret()
        return {**super().install_values(), 'chall_description': 'Talk to the Android connector without the app.'}

    def check_answer_for_user(self, answer, user):
        return accepts_pandroid_token(answer, user)

    @classmethod
    def challenge_page(cls, method):
        card = GDT_Card().title('mc_pandroid_title')
        card.get_content().add_fields(
            GDT_HTML().html(method.t('mc_pandroid_info', ())),
            GDT_Link().href(href('connect', 'overview')).text('mc_pandroid_connect'),
        )
        return GDT_Container().vertical().add_fields(card, GDT_AnswerBox(challenge_name='pandroid'))
