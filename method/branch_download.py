from gdo.base.Application import Application
from gdo.base.GDT_RawResponse import GDT_RawResponse
from gdo.base.Method import Method
from gdo.mira_challs.GDO_Challenge import GDO_Challenge
from gdo.mira_challs.challs.branch.branch import branch_files


class branch_download(Method):
    def gdo_connectors(self):
        return 'web'

    def gdo_execute(self):
        if not GDO_Challenge.table().get_by_vals({'chall_name': 'branch'}):
            return self.err('err_mira_challs_edit_missing')
        try:
            body = (branch_files() / 'branches.elf').read_bytes()
        except OSError:
            return self.err('err_mira_challs_edit_missing')
        Application.header('Content-Disposition', 'attachment; filename="branches.elf"')
        return GDT_RawResponse(body, 'application/octet-stream')
