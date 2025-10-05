"""
Database connection and operations
"""

import sqlite3
from utils.helpers import validate_input

class Database:
    """Database connection class"""

    def __init__(self):
        self.connection = None

    def connect(self, db_path):
        """Connect to database"""
        self.connection = sqlite3.connect(db_path)

    def execute_query(self, query):
        """Execute SQL query"""
        if validate_input(query):
            return self.connection.execute(query)
        return None
