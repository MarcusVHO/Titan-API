from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.config.config import DB_HOST, DB_PASSWORD, DB_PORT, DB_SCHEMA, DB_USER


class Database():
    def __init__(self)  -> None:
        self.engine = create_engine(
            f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_SCHEMA}"
        )
        self.Session = sessionmaker(bind=self.engine)
        self.Base = declarative_base()
        
db = Database()