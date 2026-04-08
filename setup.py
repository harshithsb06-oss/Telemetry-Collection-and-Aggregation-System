#!/usr/bin/env python3
"""
Simple setup script to verify dependencies and configure environment
"""

import subprocess
import sys
import os

def check_python_version():
    """Check Python version"""
    if sys.version_info < (3, 9):
        print("❌ Python 3.9+ required")
        return False
    print(f"✓ Python {sys.version.split()[0]}")
    return True

def check_dependencies():
    """Check if required packages are installed"""
    required = {
        'psutil': 'psutil',
        'flask': 'flask',
        'flask_cors': 'flask_cors',
    }
    missing = []
    
    for package, import_name in required.items():
        try:
            __import__(import_name)
            print(f"✓ {package}")
        except ImportError:
            print(f"✗ {package} - MISSING")
            missing.append(package)
    
    return missing

def install_dependencies(packages):
    """Install missing dependencies"""
    if not packages:
        return True
    
    print(f"\nInstalling {len(packages)} package(s)...")
    try:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
        print("✓ Dependencies installed")
        return True
    except:
        print("✗ Failed to install dependencies")
        return False

def test_ports():
    """Check if required ports are available"""
    import socket
    
    ports = {
        5000: 'Telemetry Server (UDP)',
        8080: 'Dashboard Server (HTTP)'
    }
    
    available = True
    for port, service in ports.items():
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM if port == 5000 else socket.AF_INET)
            sock.bind(('127.0.0.1', port))
            sock.close()
            print(f"✓ Port {port} available ({service})")
        except OSError:
            print(f"⚠ Port {port} may be in use ({service})")
            available = False
    
    return available

def main():
    print("=" * 60)
    print("Telemetry System Setup Verification")
    print("=" * 60)
    print()
    
    # Check Python
    print("1. Checking Python version...")
    if not check_python_version():
        sys.exit(1)
    
    # Check dependencies
    print("\n2. Checking dependencies...")
    missing = check_dependencies()
    
    if missing:
        print(f"\n3. Installing missing dependencies...")
        if not install_dependencies(missing):
            sys.exit(1)
    
    # Check ports
    print(f"\n4. Checking ports...")
    test_ports()
    
    print()
    print("=" * 60)
    print("Setup Complete! ✓")
    print("=" * 60)
    print()
    print("Quick Start:")
    print("  Terminal 1: python dashboard_server.py")
    print("  Terminal 2: python telemetry_client.py")
    print()
    print("Then open: http://localhost:8080")
    print()

if __name__ == '__main__':
    main()
