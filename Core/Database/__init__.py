"""
COREENGINE DATABASE PACKAGE

Provides the database foundation for:

- Multi-company business data
- User accounts and authentication
- Customers and employees
- Suppliers and inventory
- Orders and invoices
- Financial records
- COREGUARD security events
- Audit history
- Automation records
"""

from database.connection import (
    initialize_database,
    get_database_session,
    get_database_engine,
)

__all__ = [
    "initialize_database",
    "get_database_session",
    "get_database_engine",
]
