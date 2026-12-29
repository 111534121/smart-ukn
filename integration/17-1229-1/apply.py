"""Run from the complete Smart UKN project: python PATH/TO/apply.py"""
from pathlib import Path
import shutil
import subprocess

package = Path(__file__).resolve().parent
target = Path.cwd()
if not (target / 'app.py').is_file():
    raise SystemExit('Run from the complete Smart UKN project root.')
files = ['static/js/director-steps.js', 'static/css/director-steps.css',
         'secure_docs/pdf_worker.py', 'tests/test_pdf_worker_isolation.py']
for name in files:
    dest = target / name
    if dest.exists() and dest.read_bytes() != (package / name).read_bytes():
        raise SystemExit('Existing file differs; review before overwriting: ' + name)
patch = str(package / 'changes.patch')
subprocess.run(['git', 'apply', '--check', patch], check=True)
subprocess.run(['git', 'apply', patch], check=True)
for name in files:
    dest = target / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(package / name, dest)
print('Applied. Review git diff and run the tests before committing.')
