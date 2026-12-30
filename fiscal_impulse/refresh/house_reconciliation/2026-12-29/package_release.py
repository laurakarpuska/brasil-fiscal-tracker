from pathlib import Path
import zipfile, json, subprocess, sys, shutil,tempfile
from audit import sha
root=Path.cwd()
files=sorted([*root.glob('*.py'),*root.glob('*.mjs'),*root.glob('*.md'),root/'debt.json',root/'policy.json',root/'reader_template.html']+[p for n in ['publish','inputs','legacy','evidence'] for p in (root/n).iterdir() if p.is_file()])
deliver=root/'delivery';deliver.mkdir(exist_ok=True)
file=deliver/'Brazil_Fiscal_Outlook_2026-12-29.zip'
with zipfile.ZipFile(file,'w',compression=zipfile.ZIP_DEFLATED) as z:
    for item in files:z.write(item,item.relative_to(root))
with tempfile.TemporaryDirectory() as tmp:
    with zipfile.ZipFile(file) as z:
        assert z.testzip() is None
        z.extractall(tmp)
    subprocess.run([sys.executable,'verify.py','publish'],cwd=tmp,check=True)
    for item in files:
        assert sha(Path(tmp)/item.relative_to(root))==sha(item)
for name in ['Brazil_Fiscal_Outlook.html','Brasil_Impulso_Fiscal_12m.xlsx','Brazil_Fiscal_Outlook_Charts.xlsx','Fiscal_Audit.md','Source_Manifest.json']:
    shutil.copyfile(root/'publish'/name,deliver/name)
(root/'release_paths.txt').write_text('\n'.join(str(p.relative_to(root)) for p in files)+'\n')
print(len(files),'verified files in',file,sha(file))
