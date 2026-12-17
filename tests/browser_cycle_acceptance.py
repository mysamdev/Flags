import subprocess,sys
from pathlib import Path
for name in ['browser_home.py','browser_offline_entry.py']:
 subprocess.run([sys.executable,str(Path(__file__).parent/name)],check=True)
