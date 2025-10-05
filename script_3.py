# Create a sample project structure to test the tool
import os

# Create sample project directory
os.makedirs('sample_project', exist_ok=True)
os.makedirs('sample_project/utils', exist_ok=True)
os.makedirs('sample_project/models', exist_ok=True)

# Sample Python files
python_main = '''#!/usr/bin/env python3
"""
Main application entry point
"""

import os
import sys
from utils.helpers import format_data, validate_input
from models.user import User
from models.database import Database

class Application:
    """Main application class"""
    
    def __init__(self):
        self.db = Database()
        self.users = []
    
    def run(self):
        """Run the application"""
        print("Starting application...")
        user = User("John Doe")
        self.users.append(user)
    
    def process_data(self, data):
        """Process incoming data"""
        return format_data(data)

def main():
    """Main function"""
    app = Application()
    app.run()

if __name__ == "__main__":
    main()
'''

python_user = '''"""
User model
"""

class User:
    """User class for managing user data"""
    
    def __init__(self, name):
        self.name = name
        self.id = None
    
    def get_name(self):
        """Get user name"""
        return self.name
    
    def set_name(self, name):
        """Set user name"""
        self.name = name

class AdminUser(User):
    """Admin user with elevated privileges"""
    
    def __init__(self, name):
        super().__init__(name)
        self.is_admin = True
    
    def get_permissions(self):
        """Get admin permissions"""
        return ["read", "write", "admin"]
'''

python_database = '''"""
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
'''

python_helpers = '''"""
Utility helper functions
"""

import re
import json

def format_data(data):
    """Format data for display"""
    if isinstance(data, dict):
        return json.dumps(data, indent=2)
    return str(data)

def validate_input(input_data):
    """Validate user input"""
    if not input_data or len(input_data.strip()) == 0:
        return False
    return True

def sanitize_string(text):
    """Remove special characters from string"""
    return re.sub(r'[^a-zA-Z0-9\\s]', '', text)
'''

# JavaScript file
javascript_app = '''// Main application JavaScript file
import { formatData } from './utils/helpers.js';
import { User } from './models/user.js';

class Application {
    constructor() {
        this.users = [];
        this.initialized = false;
    }
    
    async initialize() {
        console.log('Initializing application...');
        this.initialized = true;
    }
    
    addUser(name) {
        const user = new User(name);
        this.users.push(user);
        return user;
    }
    
    processData(data) {
        return formatData(data);
    }
}

export default Application;
'''

# Write files
with open('sample_project/main.py', 'w') as f:
    f.write(python_main)

with open('sample_project/models/user.py', 'w') as f:
    f.write(python_user)

with open('sample_project/models/database.py', 'w') as f:
    f.write(python_database)

with open('sample_project/utils/helpers.py', 'w') as f:
    f.write(python_helpers)

with open('sample_project/app.js', 'w') as f:
    f.write(javascript_app)

print("✅ Created sample project structure for testing!")
print("\nSample project structure:")
for root, dirs, files in os.walk('sample_project'):
    # Skip hidden and cache directories
    dirs[:] = [d for d in dirs if not d.startswith('.') and d != '__pycache__']
    level = root.replace('sample_project', '').count(os.sep)
    indent = ' ' * 2 * level
    print(f"{indent}{os.path.basename(root)}/")
    subindent = ' ' * 2 * (level + 1)
    for file in files:
        if not file.startswith('.') and not file.endswith('.pyc'):
            print(f"{subindent}{file}")