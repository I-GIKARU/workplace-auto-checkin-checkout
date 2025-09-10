#!/usr/bin/env python3
"""Run the AWMP backend server"""

import uvicorn
import sys
import os

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import init_db

if __name__ == "__main__":
    print("Starting AWMP Backend...")
    init_db()
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
