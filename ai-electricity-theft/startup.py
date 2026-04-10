"""
Startup and setup guide for the electricity theft detection system.
"""

import subprocess
import sys
from pathlib import Path


def install_dependencies():
    """Install required Python packages."""
    print("Installing dependencies...")
    subprocess.check_call([
        sys.executable, "-m", "pip", "install", "-q",
        "-r", "backend/requirements.txt"
    ])
    print("✓ Dependencies installed")


def run_pipeline():
    """Run the complete ML pipeline."""
    print("\n" + "="*60)
    print("RUNNING ELECTRICITY THEFT DETECTION PIPELINE")
    print("="*60)
    
    result = subprocess.run([
        sys.executable, "-m", "ml.run_pipeline"
    ], cwd="backend")
    
    return result.returncode == 0


def run_dashboard():
    """Launch Streamlit dashboard."""
    print("\n" + "="*60)
    print("LAUNCHING STREAMLIT DASHBOARD")
    print("="*60)
    print("\nDashboard will open at http://localhost:8501")
    print("Press Ctrl+C to stop\n")
    
    subprocess.run([
        sys.executable, "-m", "streamlit", "run", "streamlit_app.py"
    ])


def run_backend_server():
    """Launch FastAPI backend server."""
    print("\n" + "="*60)
    print("LAUNCHING FASTAPI BACKEND SERVER")
    print("="*60)
    print("\nAPI will be available at http://localhost:8000")
    print("API docs: http://localhost:8000/docs")
    print("Press Ctrl+C to stop\n")
    
    subprocess.run([
        sys.executable, "-m", "uvicorn", "app.main:app", "--reload"
    ], cwd="backend")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Electricity Theft Detection System")
    parser.add_argument(
        "command",
        choices=["setup", "pipeline", "dashboard", "backend", "all"],
        help="Command to run"
    )
    
    args = parser.parse_args()
    
    if args.command == "setup":
        install_dependencies()
    
    elif args.command == "pipeline":
        install_dependencies()
        if run_pipeline():
            print("\n✓ Pipeline completed successfully!")
        else:
            print("\n✗ Pipeline failed!")
            sys.exit(1)
    
    elif args.command == "dashboard":
        run_dashboard()
    
    elif args.command == "backend":
        run_backend_server()
    
    elif args.command == "all":
        install_dependencies()
        if run_pipeline():
            print("\n✓ Pipeline completed successfully!")
            print("\nYou can now run:")
            print("  python startup.py dashboard  (for Streamlit dashboard)")
            print("  python startup.py backend    (for FastAPI backend)")
        else:
            print("\n✗ Pipeline failed!")
            sys.exit(1)
