"""Update only BCB cells in the current structural workbook independently of RTN."""
import argparse,json,math,shutil,sys,tempfile
from datetime import datetime
from pathlib import Path
from openpyxl import load_workbook
from refresh import HERE,ROOT,convert,validate,digest,v
sys.path[:0]=[str(ROOT/'fiscal_refresh'),str(ROOT/'fiscal_impulse/monthly')]
from validate_release import validate_structural,structural_manual_snapshot
from recalculate import recalculate
from rtn_source import MAP
FILE=ROOT/'fiscal_impulse/monthly/Brasil_Impulso_Fiscal_12m.xlsx'
def plan(path,d):
 w=load_workbook(path);s=w['Monthly'];out=[];official={}
 for row in range(9,s.max_row+1):
  t=s.cell(row,2).value
  if not isinstance(t,datetime):continue
  m=t.strftime('%Y-%m')
  if isinstance(s[f'E{row}'].value,(int,float)):
   official[m]={c:s[f'{c}{row}'].value for c in MAP if isinstance(s[f'{c}{row}'].value,(int,float))}
  for col,code in [('C',4639),('D',4382)]:
   val=v(d,code,m)
   if val is None:continue
   old=s[f'{col}{row}'].value
   if not isinstance(old,(int,float)) or not math.isclose(old,val,rel_tol=1e-12,abs_tol=1e-7):out.append((f'{col}{row}',val))
 w.close()
 return out,official
def sync(path,check=False):
 state=json.loads((HERE/'state.json').read_text());source=HERE/'releases'/f"{state['month']}_{state['sha256'][:12]}"/'raw_sgs.json'
 d=convert(json.loads(source.read_text()),state['asof']);end,_=validate(d)
 if digest(d)!=state['sha256']:raise ValueError('BCB archive hash mismatch')
 changes,official=plan(path,d)
 print(f'BCB structural source cells changed: {len(changes)}')
 if check:return bool(changes)
 if not changes:return False
 before=structural_manual_snapshot(path)
 with tempfile.TemporaryDirectory() as t:
  staged=Path(t)/path.name;shutil.copy2(path,staged);w=load_workbook(staged)
  for addr,val in changes:w['Monthly'][addr]=val
  w.save(staged);w.close()
  recalculate(staged)
  result=validate_structural(staged,official,before)
  w=load_workbook(staged,data_only=True)
  for addr,val in changes:
   if not math.isclose(w['Monthly'][addr].value,val,rel_tol=1e-12,abs_tol=1e-7):raise ValueError(addr)
  w.close();print(json.dumps(result,indent=2));shutil.copy2(staged,path)
 return True
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--file',type=Path,default=FILE);p.add_argument('--check',action='store_true');a=p.parse_args()
 changed=sync(a.file,a.check)
 if a.check:print('STRUCTURAL_CHANGED='+str(changed).lower())
