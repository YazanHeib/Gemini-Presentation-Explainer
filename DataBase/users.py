from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, ForeignKey
from .database import db


class User(db.Base):
    """
    Represents a user who uploads files to the Explainer.
    """

    # Define the database table name.
    __tablename__ = "users"

    # Define the ID and email columns for each user.
    id: Mapped[int] = mapped_column(
        "User_ID", Integer, primary_key=True, autoincrement=True
    )
    email: Mapped[str] = mapped_column("email", String, unique=True, nullable=False)

    # Define the relationship with uploads and delete them when the user is deleted.
    uploads = relationship(
        "Upload", back_populates="user", cascade="all, delete-orphan"
    )

    def __repr__(self):
        """
        Returns a string representation of the user.
        """

        return f"<User (Id={self.id}, E-mail={self.email})>"