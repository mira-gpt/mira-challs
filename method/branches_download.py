from gdo.mira_challs.challs.branches.branches import branches_files
from gdo.mira_challs.method.branch_download import branch_download


class branches_download(branch_download):
    challenge_name = 'branches'
    download_name = 'branches.elf'

    def files(self):
        return branches_files()
