#!/usr/bin/env python3
"""
Project setup script for Dialpad migration project.

This script sets up the initial project environment, creates necessary directories,
and validates the configuration.
"""

import os
import sys
from pathlib import Path

def create_directories():
    """Create necessary project directories."""
    directories = [
        "data/raw",
        "data/processed", 
        "data/logs",
        "data/exports",
        "src/api",
        "src/utils",
        "src/migration",
        "tests",
        "scripts"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✓ Created directory: {directory}")

def create_env_file():
    """Create .env file from template if it doesn't exist."""
    env_path = Path("config/.env")
    env_example_path = Path("config/.env.example")
    
    if not env_path.exists() and env_example_path.exists():
        # Copy .env.example to .env
        with open(env_example_path, 'r') as src:
            content = src.read()
            
        with open(env_path, 'w') as dst:
            dst.write(content)
            
        print("✓ Created .env file from template")
        print("⚠  Please update config/.env with your actual API credentials")
    elif env_path.exists():
        print("✓ .env file already exists")
    else:
        print("⚠  No .env.example found - please create config/.env manually")

def validate_config():
    """Validate project configuration."""
    config_path = Path("config/config.yaml")
    
    if config_path.exists():
        print("✓ Configuration file found")
    else:
        print("✗ Configuration file missing: config/config.yaml")
        return False
        
    # Check for required environment variables
    required_vars = [
        "DIALPAD_API_KEY",
        "DIALPAD_API_SECRET", 
        "DIALPAD_ACCOUNT_ID"
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
            
    if missing_vars:
        print(f"⚠  Missing environment variables: {', '.join(missing_vars)}")
        print("   Please set these in config/.env")
    else:
        print("✓ All required environment variables are set")
        
    return True

def main():
    """Main setup function."""
    print("Setting up Dialpad Migration Project...")
    print("=" * 50)
    
    # Create directories
    create_directories()
    print()
    
    # Create environment file
    create_env_file()
    print()
    
    # Validate configuration
    if validate_config():
        print()
        print("✓ Project setup completed successfully!")
        print()
        print("Next steps:")
        print("1. Update config/.env with your Dialpad API credentials")
        print("2. Install dependencies: pip install -r requirements.txt")
        print("3. Test API connection: python scripts/test_api.py")
    else:
        print()
        print("✗ Project setup failed. Please fix the issues above.")
        return False
        
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
