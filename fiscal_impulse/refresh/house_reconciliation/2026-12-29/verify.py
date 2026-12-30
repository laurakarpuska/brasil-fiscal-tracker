"""Check the published package, including source files, without rewriting it."""
from pathlib import Path
import sys
import audit,books,publication
from calibrate import js,LEG,check
def verify(folder):
    release=js(folder/'Fiscal_Audit.json')
    check(js(folder/'Source_Manifest.json')==publication.inputs(),'source history or pinned input changed')
    for name,digest in release['sha256'].items():check(audit.sha(folder/name)==digest,'file changed '+name)
    for field,value in {**audit.validation(folder),**books.verify(folder,folder,LEG),'dashboard_points':publication.dashboard(folder)}.items():
        check(release[field]==value,'readback '+field)
    print('PASS',len(release['sha256']),'digests, two workbook audits and HTML readback')
if __name__=='__main__':verify(Path(sys.argv[1]))
