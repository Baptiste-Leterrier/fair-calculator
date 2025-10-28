#!/usr/bin/env python3
"""
FAIR Risk Calculator - Application Launcher
"""

import sys
import os

# Add app directory to path
sys.path.insert(0, os.path.dirname(__file__))

from app.app import app

if __name__ == '__main__':
    print("\n" + "="*60)
    print("FAIR Risk Calculator")
    print("="*60)
    print("\nStarting application...")
    print("Access the application at: http://localhost:5000")
    print("\nPress Ctrl+C to stop the server")
    print("="*60 + "\n")

    app.run(debug=True, host='0.0.0.0', port=5050)
