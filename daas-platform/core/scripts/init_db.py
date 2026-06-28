from core.database.database import engine
from core.database.models import Base

print("Creating database tables...")

Base.metadata.create_all(bind=engine)

print("Database initialization complete.")
