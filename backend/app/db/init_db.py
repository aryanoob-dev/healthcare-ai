from app.db.base import Base
from app.db.session import engine
from app.models import * # Import all models to ensure they are registered

def init_db():
    Base.metadata.create_all(bind=engine)

if __name__ == "__main__":
    print("Creating database tables...")
    init_db()
    print("Tables created.")
