from backend.database.connection import engine, Base

from backend.database.models import (
    User,
    OAuthAccount,
    AuthToken,
    UserSession
)


def initialize_auth_database():

    auth_tables = [
        User.__table__,
        OAuthAccount.__table__,
        AuthToken.__table__,
        UserSession.__table__
    ]

    Base.metadata.create_all(
        bind=engine,
        tables=auth_tables,
        checkfirst=True
    )

    print("Authentication database initialized successfully.")

    for table in auth_tables:
        print(f"Table ready: {table.name}")


if __name__ == "__main__":
    initialize_auth_database()