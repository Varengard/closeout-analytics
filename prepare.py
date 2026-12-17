from pathlib import Path
import sys, shutil
from wytnij_tracking import extract
root=Path(__file__).resolve().parent
src=Path(sys.argv[1])
files=list((src/'data/matches').glob('*/*_dynamic_events.json'))
assert len(files)==10, 'Check source path and commit'
for f in files:
    d=root/'dane'/f.parent.name
    d.mkdir(exist_ok=True,parents=True)
    shutil.copyfile(f,d/f.name)
    meta=f.with_name(f.name.replace('_dynamic_events','_game_data'))
    shutil.copyfile(meta,d/meta.name)
extract(src,root)
