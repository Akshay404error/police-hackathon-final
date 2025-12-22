#!/usr/bin/env python3
"""
Direct Netlify Deployment Script for KANDARI
"""

import os
import json
import subprocess
import webbrowser
from pathlib import Path

def main():
    print("=" * 80)
    print("KANDARI - DIRECT NETLIFY DEPLOYMENT")
    print("=" * 80)
    
    project_dir = Path.cwd()
    public_dir = project_dir / "public"
    netlify_config = project_dir / "netlify.toml"
    
    # Check prerequisites
    print("\n✓ Checking prerequisites...")
    
    if not public_dir.exists():
        print("  ❌ public/ directory not found!")
        return False
    
    print(f"  ✅ public/ directory found ({len(list(public_dir.glob('*')))} files)")
    
    if netlify_config.exists():
        print(f"  ✅ netlify.toml found")
    else:
        print(f"  ⚠️  netlify.toml not found (will use defaults)")
    
    # Try netlify-cli
    print("\n✓ Checking for netlify-cli...")
    try:
        result = subprocess.run(['netlify', '--version'], capture_output=True, text=True)
        print(f"  ✅ netlify-cli installed: {result.stdout.strip()}")
        
        print("\n" + "=" * 80)
        print("DEPLOYMENT METHODS AVAILABLE")
        print("=" * 80)
        print("\n1. VIA NETLIFY CLI (Recommended)")
        print("   Commands:")
        print("   $ netlify login")
        print("   $ netlify deploy --prod")
        print("\n2. VIA WEB INTERFACE")
        print("   - Go to https://netlify.com")
        print("   - Click 'Add new site'")
        print("   - Select 'Deploy manually'")
        print("   - Drag & drop 'public' folder")
        print("\n3. VIA PYTHON HTTP SERVER (for testing)")
        print("   - Test locally before deploying")
        
    except FileNotFoundError:
        print("  ⚠️  netlify-cli not found")
        print("     Install: npm install -g netlify-cli")
    
    print("\n" + "=" * 80)
    print("DEPLOYMENT READY")
    print("=" * 80)
    print(f"\nPublish directory: {public_dir}")
    print(f"Files to deploy: {len(list(public_dir.glob('*')))}")
    print(f"\nMain file: {public_dir / 'index.html'}")
    print(f"Reports: forensic_report.html")
    print(f"Data: *.json, *.csv")
    
    print("\n" + "=" * 80)
    print("NEXT STEPS")
    print("=" * 80)
    print("\n1. Deploy with netlify-cli:")
    print("   $ netlify login")
    print("   $ netlify deploy --prod")
    print("\n2. OR deploy via web:")
    print("   - Go to https://netlify.com/drop")
    print("   - Drag & drop 'public' folder")
    print("\n3. Share your live site URL!")
    
    print("\n" + "=" * 80)
    
    return True

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
