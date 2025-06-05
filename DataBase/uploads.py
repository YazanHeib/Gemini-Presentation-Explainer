from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, DateTime, ForeignKey
from .database import db
import os
import datetime

UPLOADS_DIR = "uploads"
OUTPUTS_DIR = "outputs"


class Upload(db.Base):
    """
    This Class Performance Uploaded File With Metadata With Processing  To The Explainer. 
    """

    __tablename__ = "uploads"

    # Create An (id, uid, file_name, upload_time, finish_time, status, user_id, error_message) Column's For Each Upload.
    id: Mapped[int] = mapped_column("File_ID", Integer, primary_key=True, autoincrement=True)
    uid: Mapped[str] = mapped_column("File_UID", String, unique=True, nullable=False)
    file_name: Mapped[str] = mapped_column("File_Name", String, nullable=False)
    upload_time: Mapped[datetime.datetime] = mapped_column("Uploaded_File_Time", DateTime,
                                                           default=datetime.datetime.utcnow, nullable=False)
    finish_time: Mapped[datetime.datetime] = mapped_column("Finsh_Proccing_Time", DateTime, nullable=True)
    status: Mapped[str] = mapped_column("File_Status", String, nullable=False)
    user_id: Mapped[int] = mapped_column("User_ID", Integer, ForeignKey("users.User_ID"), nullable=True)
    error_message: Mapped[str] = mapped_column("Error_Message", String, nullable=True)

    # Create A Relationship To The User Table.
    user = relationship("User", back_populates="uploads")

    
    def __repr__(self):
        """
        This Method Will Return String Represents Upload By His Id, UID, File Name And Status.
        """
        return f'<Upload (Id={self.id}, UID={self.uid}, File_Name={self.file_name}, Status={self.status})>'

    
    @property
    def upload_file_path(self):
        """
        Get The Full Path Of The Uploaded File.
        """
        return os.path.join(UPLOADS_DIR, f'{self.uid}.pptx')

    
    @property
    def output_file_path(self):
        """
        Get The Path Of The Output File.
        """
        return os.path.join(OUTPUTS_DIR, f'{self.uid}.json')
