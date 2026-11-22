#!/usr/bin/env python3
"""Build manual and fix assets paths in one command."""

import subprocess
import sys
from pathlib import Path

def main():
    """Build with zensical and fix assets paths and search config."""
    
    scripts_dir = Path(__file__).parent
    
    # Step 1: Run zensical build
    print("📦 Building manual with zensical...")
    result = subprocess.run(
        ["zensical", "build"],
        capture_output=False
    )
    
    if result.returncode != 0:
        print("❌ Build failed")
        return 1
    
    print("✓ Build completed")
    
    # Step 2: Fix assets paths
    print("\n🔧 Fixing assets paths...")
    result = subprocess.run(
        [sys.executable, scripts_dir / "fix_assets_path.py"],
        capture_output=False
    )
    
    if result.returncode != 0:
        print("❌ Asset path fixing failed")
        return 1
    
    # Step 3: Fix search.json paths
    print("\n🔍 Fixing search configuration...")
    result = subprocess.run(
        [sys.executable, scripts_dir / "add_search_fix.py"],
        capture_output=False
    )
    
    if result.returncode != 0:
        print("❌ Search fix failed")
        return 1
    
    print("\n✅ All done! Manual is ready at ./manual/")
    print("   - Assets: /static/manual/assets/")
    print("   - Search: /static/manual/search.json")
    return 0


if __name__ == '__main__':
    sys.exit(main())

