from app.database.database import db

def get_db_session():
    try:
        session = db.Session()
        yield session
    
    finally:
        session.close()