"""Run frozen-vintage calculations; refuse missing inputs. No live ingestion claim."""
import subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parent
for script in ("run.py","reproduce_email.py","forecast_2027.py"):
    subprocess.run([sys.executable,str(root/script)],cwd=root,check=True)
print("Completed frozen-vintage calculations. Review provisional forecast labels before publication.")
