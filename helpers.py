"""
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
    return re.sub(r'[^a-zA-Z0-9\s]', '', text)
