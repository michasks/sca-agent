from sqlalchemy import Engine, create_engine

from .config import db_config

engine: Engine = create_engine(db_config.url)
