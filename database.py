from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker, DeclarativeBase


# SQL Server connection string
connection_string = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    r"SERVER=localhost\SQLEXPRESS;"
    "DATABASE=AIKnowledgeAssistant;"
    "Trusted_Connection=yes;"
    "Encrypt=yes;"
    "TrustServerCertificate=yes;"
)


# Create SQLAlchemy database URL
DATABASE_URL = URL.create(
    "mssql+pyodbc",
    query={"odbc_connect": connection_string}
)


# Create database engine
engine = create_engine(
    DATABASE_URL,
    echo=False,
    pool_pre_ping=True
)


# Create session factory
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False
)


# Base class for ORM models
class Base(DeclarativeBase):
    pass


# Test database connection
if __name__ == "__main__":
    with SessionLocal() as session:
        result = session.execute(
            text("SELECT DB_NAME()")
        )

        print("Database connection successful!")
        print("Connected database:", result.scalar())