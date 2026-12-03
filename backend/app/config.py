"""Load local optional .env safely. Production uses secrets injected by platform."""
from pathlib import Path
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parents[1] / '.env', override=False)
except ImportError:
    pass
