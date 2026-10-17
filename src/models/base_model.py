from helpers.config import get_settings


class BaseModel:

    def __init__(self, db: object):
        self.settings = get_settings()
        self.db = db 
        