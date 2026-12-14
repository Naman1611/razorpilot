from sqlalchemy import text
from app.db.session import engine

try:
    with engine.connect() as connection:
        result = connection.execute(text("SELECT version()"))
        print("Connected to PostgreSQL successfully!")
        print(result.scalar())

except Exception as error:
    print("Database connection failed:")
    print(error)
