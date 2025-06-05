from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, ForeignKey
from .database import db


class User(db.Base):
    """
    This Class Performance User That Upload Files To The Explainer. 
    """

    # Set The Data Base Table Name.
    __tablename__ = "users"

    # Create A Id And Email Column's For Each User.
    id: Mapped[int] = mapped_column("User_ID", Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column("email", String, unique=True, nullable=False)

    # Create A Relationship Between Uploads And Users Tables, That If User Deleted His Uploads Will Be Deleted.
    uploads = relationship("Upload", back_populates="user", cascade="all, delete-orphan")

    
    def __repr__(self):
        """
        This Method Will Return String Represents User By His E-mail And Id.
        """

        return f'<User (Id={self.id}, E-mail={self.email})>'
