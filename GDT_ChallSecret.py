from gdo.core.GDT_Password import GDT_Password


class GDT_ChallSecret(GDT_Password):
    MAX_BYTES = 72

    def __init__(self, name):
        super().__init__(name)
        self.minlen(1)

    @classmethod
    def hash(cls, plain: str):
        return super().hash(plain.casefold())

    @classmethod
    def check(cls, hash_: str, plain: str) -> bool:
        if not isinstance(plain, str):
            return False
        folded = plain.casefold()
        if len(folded.encode('utf-8')) <= cls.MAX_BYTES and super().check(hash_, folded):
            return True
        # Older hashes can still represent the original spelling.
        return (folded != plain and len(plain.encode('utf-8')) <= cls.MAX_BYTES
                and super().check(hash_, plain))
