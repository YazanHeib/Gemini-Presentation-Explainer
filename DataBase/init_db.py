from .database import db
from .users import User
from .uploads import Upload


# Here Will Reboot The Data Base, And Create All The Required Tabels.

if __name__ == "__main__":
    db.create_all_tables()
