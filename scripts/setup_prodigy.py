"""
Setup script for Prodigy installation

This script installs Prodigy using the license key from the .env file
"""

import os
import subprocess
import sys
from dotenv import load_dotenv

def install_prodigy():
    """Install Prodigy using the license key"""
    
    # Load environment variables
    load_dotenv()
    
    license_key = os.getenv("PRODIGY_LICENSE")
    if not license_key:
        print("❌ PRODIGY_LICENSE not found in .env file")
        print("Please add your Prodigy license key to the .env file:")
        print("PRODIGY_LICENSE=your-license-key-here")
        return False
    
    print(f"✓ Found Prodigy license: {license_key[:8]}...")
    
    # Install Prodigy using pip with the private index
    install_url = f"https://{license_key}@download.prodi.gy"
    
    try:
        print("Installing Prodigy...")
        
        # Use the same Python interpreter that's currently running
        cmd = [
            sys.executable, "-m", "pip", "install", 
            "prodigy", "-f", install_url, "--no-deps"
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Prodigy installed successfully!")
            
            # Test the installation
            try:
                import prodigy
                # Prodigy might not have __version__, so just test import
                try:
                    print(f"✓ Prodigy version: {prodigy.__version__}")
                except AttributeError:
                    print("✓ Prodigy imported successfully (version check not available)")
                return True
            except ImportError:
                print("⚠️  Prodigy installed but cannot be imported")
                return False
                
        else:
            print(f"❌ Prodigy installation failed:")
            print(f"STDOUT: {result.stdout}")
            print(f"STDERR: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Error during Prodigy installation: {e}")
        return False

def verify_prodigy_setup():
    """Verify Prodigy is properly set up"""
    
    try:
        import prodigy
        from prodigy import recipe
        
        print("✅ Prodigy is properly installed and importable")
        try:
            print(f"   Version: {prodigy.__version__}")
        except AttributeError:
            print("   Version: (not available)")
        
        # Test our recipes can be imported
        sys.path.append('src')
        from annotation.prodigy_recipes import PRODIGY_AVAILABLE
        
        if PRODIGY_AVAILABLE:
            print("✅ Prodigy recipes are available")
            return True
        else:
            print("❌ Prodigy recipes not available")
            return False
            
    except ImportError as e:
        print(f"❌ Prodigy import failed: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("PRODIGY SETUP FOR AI INVESTMENT ANALYST")
    print("=" * 50)
    
    if install_prodigy():
        print("\n" + "=" * 30)
        if verify_prodigy_setup():
            print("✅ Prodigy setup completed successfully!")
            print("\nYou can now run:")
            print("  uv run python tests/test_prodigy_integration.py")
        else:
            print("❌ Prodigy setup verification failed")
    else:
        print("❌ Prodigy installation failed")
        print("\nTroubleshooting:")
        print("1. Check your PRODIGY_LICENSE in .env file")
        print("2. Ensure you have internet access")
        print("3. Verify your license is valid and active")