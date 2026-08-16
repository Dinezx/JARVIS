from __future__ import annotations

import sys
import os

# Add src/ to Python import path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from jarvis.main import main

if __name__ == "__main__":
    main()
