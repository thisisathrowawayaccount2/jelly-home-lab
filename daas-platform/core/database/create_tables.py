#Bootstrap the DB 

from core.database.database import engine
from core.database.models import Base

Base.metadata.create_all(bind=engine)

print("tables created")
