"""Report actual interpreter and direct package versions, never claim native Gemini verified.
Run: python scripts/verify_environment.py [--offline]
"""
import argparse
import importlib.metadata as metadata
import os
import platform
import sys
from pathlib import Path

DIRECT={
  'fastapi':'0.128.2','starlette':'0.50.0','httpx':'0.28.1',
  'uvicorn':'0.48.0','python-dotenv':'1.2.2','pydantic':'2.13.5',
  'google-genai':'3.6.1','pytest':'9.0.2','hypothesis':'6.170.17'
}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--offline',action='store_true',help='Skip SDK and Hypothesis checks if testing only core offline behavior')
    args=parser.parse_args()
    print('JALRAKSHAK RESOLVE — PACKAGE PREFLIGHT (NOT A LIVE GEMINI TEST)')
    print('Python:',platform.python_version(),'|',sys.executable)
    ok=(sys.version_info[:2] in ((3,12),(3,13)))
    if not ok:print('WARNING: Python 3.12 or 3.13 recommended; this interpreter is not the release target.')
    for package,expected in DIRECT.items():
        if args.offline and package in ('google-genai','hypothesis'):continue
        try:found=metadata.version(package)
        except metadata.PackageNotFoundError:found='NOT INSTALLED'
        passed=(found==expected)
        print(('PASS' if passed else 'FAIL')+f'  {package}: installed {found}, expected {expected}')
        ok=ok and passed
    print('Gemini configured:',bool(os.getenv('GEMINI_API_KEY') or os.getenv('GOOGLE_GENAI_USE_VERTEXAI','').lower()=='true'))
    print('This script does NOT verify a live model connection, audio or real-world accuracy.')
    print('FINAL:', 'LOCAL DEPENDENCY PREFLIGHT PASS' if ok else 'DEPENDENCY PREFLIGHT FAILED')
    return 0 if ok else 1

if __name__=='__main__':sys.exit(main())
