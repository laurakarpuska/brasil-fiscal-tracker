"""Offline release from immutable input extracts. All work takes place in fresh directories."""
from pathlib import Path
import sys, argparse, tempfile, shutil
import calibrate, changes, note, books, audit
def run(folder):
    if folder.exists():raise FileExistsError('Choose a new destination to preserve previous vintages')
    calibrate.build(folder)
    changes.make(folder)
    note.build(folder,folder)
    audit.validation(folder)
    books.build(folder,folder,calibrate.LEG)
if __name__=='__main__':
    import publication
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    args.out.parent.mkdir(exist_ok=True,parents=True)
    if args.out.exists():raise FileExistsError(args.out)
    with tempfile.TemporaryDirectory(dir=args.out.parent) as d:
        first=Path(d)/'first';repeat=Path(d)/'repeat'
        run(first);run(repeat)
        publication.certify(first,repeat)
        first.rename(args.out)
