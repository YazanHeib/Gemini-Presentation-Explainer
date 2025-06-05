from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy import create_engine
import os


class DataBase:
    """
    At This Class Will Manage The Connect To The Data Base, And Session Create To Work With The Data Base.
    """

    def __init__(self, db_name="Explainer.db"):
        """
        Constructor That Initialize The Data Base Name, And Crete SQLAlchemy Engine, Base Class, And Session Factory To Git Access To The Data Base.
        """
        self.__database_name = db_name
        self.__database_path = self.generate_db_path()

        # Set Up The SQLAlchemy Engine, Base Class, And Session Factory To Work With The Data Base.
        self.engine = create_engine(f'sqlite:///{self.__database_path}', echo=False, future=True)
        self.Base = declarative_base()
        self.SessionLocal = sessionmaker(bind=self.engine, autoflush=False, autocommit=False, future=True)

    
    def generate_db_path(self):
        """
        At This Method Will Extract The Current File Directory And Will Create Data Base Full Path And Return It.
        """

        dir_path = os.path.dirname(os.path.abspath(__file__))
        database_path = os.path.join(dir_path, self.__database_name)

        return database_path

    
    def create_all_tables(self):
        """
        Create All The Tables At The Data Base With ORM Models.
        """

        self.Base.metadata.create_all(bind=self.engine)
        
        
db = DataBase()
