from gdo.base.Application import Application
from gdo.base.GDT_RawResponse import GDT_RawResponse
from gdo.base.Method import Method
from gdo.mira_challs.GDO_Challenge import GDO_Challenge
from gdo.mira_challs.challs.Section31.Section31 import section31_files


class section31_download(Method):
    def gdo_connectors(self):
        return 'web'

    def gdo_execute(self):
        if not GDO_Challenge.table().get_by_vals({'chall_name': 'Section31'}):
            return self.err('err_mira_challs_edit_missing')
        try:
            body = (section31_files() / 'section31.elf').read_bytes()
        except OSError:
            return self.err('err_mira_challs_edit_missing')
        Application.header('Content-Disposition', 'attachment; filename="section31.elf"')
        return GDT_RawResponse(body, 'application/octet-stream')
