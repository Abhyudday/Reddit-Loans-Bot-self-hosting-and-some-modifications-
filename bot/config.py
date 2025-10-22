"""
Configuration management for Reddit Loans Bot
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Bot configuration from environment variables"""
    
    # Reddit API Credentials (from your screenshot)
    REDDIT_CLIENT_ID = os.getenv('REDDIT_CLIENT_ID', 'P91x6-zOW7WmKnK4-NwUBA')
    REDDIT_CLIENT_SECRET = os.getenv('REDDIT_CLIENT_SECRET', 'V4fbIV4TzlqZIr8kn9y8HFqbPiCC1A')
    REDDIT_USERNAME = os.getenv('REDDIT_USERNAME', 'After_Editor7034')  # Your Reddit username
    REDDIT_PASSWORD = os.getenv('REDDIT_PASSWORD', '')  # Set this in .env file
    
    # Bot Configuration
    SUBREDDIT = os.getenv('SUBREDDIT', 'test')  # Change to your subreddit name
    USER_AGENT = f"SecuredLoans:v1.0.0 (by /u/{REDDIT_USERNAME})"
    
    # Database Configuration
    DATABASE_PATH = os.getenv('DATABASE_PATH', 'loans.db')
    
    # Bot Behavior
    CHECK_INTERVAL = int(os.getenv('CHECK_INTERVAL', '10'))  # seconds between checks
    MAX_RETRIES = int(os.getenv('MAX_RETRIES', '3'))
    
    @classmethod
    def validate(cls):
        """Validate that all required configuration is present"""
        required = [
            ('REDDIT_CLIENT_ID', cls.REDDIT_CLIENT_ID),
            ('REDDIT_CLIENT_SECRET', cls.REDDIT_CLIENT_SECRET),
            ('REDDIT_USERNAME', cls.REDDIT_USERNAME),
            ('REDDIT_PASSWORD', cls.REDDIT_PASSWORD),
        ]
        
        missing = []
        for name, value in required:
            if not value:
                missing.append(name)
        
        if missing:
            raise ValueError(f"Missing required configuration: {', '.join(missing)}")
        
        return True
