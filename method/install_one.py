from gdo.base.util.href import href
from gdo.core.GDT_String import GDT_String
from gdo.form.MethodForm import MethodForm
from gdo.mira_challs.GDO_Challenge import GDO_Challenge
from gdo.mira_challs.ChallengeBoards import ChallengeBoards
from gdo.tags.GDT_Tags import GDT_Tags


class install_one(MethodForm):
    def gdo_connectors(self):
        return 'web'

    def gdo_user_permission(self):
        return 'owner'

    def gdo_parameters(self):
        return [GDT_String('named').not_null().positional()]

    def gdo_create_form(self, form):
        form.text('md_mira_challs_install_one', (self.param_val('named'),))
        super().gdo_create_form(form)

    def form_submitted(self):
        name = self.param_val('named')
        destination = href('mira_challs', 'install')
        if GDO_Challenge.table().get_by_vals({'chall_name': name}):
            return self.redirect_err(destination, 'err_mira_challs_install_already', (name,))
        # Discovery can mark a broken challenge as incomplete, but a direct
        # install must surface its real load or setup error to WebError.
        challenge = GDO_Challenge.load_challenge(name)
        values = challenge.install_values()
        tags = GDT_Tags.parse_names(challenge.get_challenge_tags())
        record = GDO_Challenge.blank(values).insert()
        for tag in tags:
            record.add_tag(tag, allow_creation=True)
        ChallengeBoards.ensure([record])
        return self.redirect_msg(destination, 'msg_mira_challs_installed', (name,))
