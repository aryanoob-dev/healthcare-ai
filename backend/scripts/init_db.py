from app.db.base import Base
from app.db.session import engine
from app.models.user import User
from app.models.consultation import Consultation

def init_db():
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Tables created!")

if __name__ == "__main__":
    init_db()
