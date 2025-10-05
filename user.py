"""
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
