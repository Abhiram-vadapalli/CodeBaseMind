from sqlalchemy import inspect

from backend.database.connection import (
    Base,
    engine
)

# Import all models to register their metadata
from backend.database import models


def initialize_database() -> dict:
    """
    Create all registered database tables
    and verify their existence.
    """

    Base.metadata.create_all(bind=engine)

    inspector = inspect(engine)

    existing_tables = inspector.get_table_names(
        schema="public"
    )

    expected_tables = sorted(
        Base.metadata.tables.keys()
    )

    missing_tables = [
        table
        for table in expected_tables
        if table not in existing_tables
    ]

    return {
        "status": (
            "success"
            if not missing_tables
            else "incomplete"
        ),
        "expected_tables": expected_tables,
        "total_expected_tables": len(expected_tables),
        "existing_tables": sorted(existing_tables),
        "missing_tables": missing_tables
    }