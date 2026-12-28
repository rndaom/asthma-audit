"""Build a local comparison against the frozen PMC metadata inventory."""
from pathlib import Path
import subprocess
import sys

for script in ('inventory.py', 'filters.py', 'counts.py', 'current.py'):
    subprocess.run([sys.executable, '-B', str(Path(__file__).with_name(script)), *sys.argv[1:]], check=True)
