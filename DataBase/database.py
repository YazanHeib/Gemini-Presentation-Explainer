from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy import create_engine
import os


class DataBase:
    """
    Manages the database connection and SQLAlchemy session creation.
    """

    def __init__(self, db_name="Explainer.db"):
        """
        Initializes the database path, SQLAlchemy engine,
        declarative base, and session factory.
        """
        self.__database_name = db_name
        self.__database_path = self.generate_db_path()

        # Set up the SQLAlchemy engine, base class, and session factory to work with the data base.
        self.engine = create_engine(
            f"sqlite:///{self.__database_path}", echo=False, future=True
        )
        self.Base = declarative_base()
        self.SessionLocal = sessionmaker(
            bind=self.engine, autoflush=False, autocommit=False, future=True
        )

    def generate_db_path(self):
        """
        Generates and returns the absolute path to the database file.
        """

        dir_path = os.path.dirname(os.path.abspath(__file__))
        database_path = os.path.join(dir_path, self.__database_name)

        return database_path

    def create_all_tables(self):
        """
        Creates all database tables defined by the ORM models.
        """

        self.Base.metadata.create_all(bind=self.engine)


db = DataBase()