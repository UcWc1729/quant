import sys,subprocess,os
from pathlib import Path
os.chdir(Path(__file__).parent)
steps='run build_panel additions cash index universe exits shares analysis prices daily unit bias execution inference factors'.split()
if '--offline' in sys.argv:steps='analysis bias execution inference factors'.split()
for name in steps:
    print(name,flush=True)
    subprocess.run([sys.executable,name+'.py'],check=True)
subprocess.run([sys.executable,'factors.py','--wide'],check=True)
