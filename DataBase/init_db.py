from .database import db
from .users import User
from .uploads import Upload

# Initialize the database and create all required tables.
if __name__ == "__main__":
    db.create_all_tables()