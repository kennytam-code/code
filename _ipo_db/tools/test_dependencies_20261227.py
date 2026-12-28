"""Audit static A1 formula dependencies in the generated desk workbook. No terminal required."""
import collections,zipfile,re,sys,xml.etree.ElementTree as E
from pathlib import Path
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'ipo_lib'))
from patch_peer_workbook import maps,q
p=Path(sys.argv[1] if len(sys.argv)>1 else 'out/HK_IPO_Database_v1.xlsx')
audit=tempfile.TemporaryDirectory()
w=Path(audit.name)
with zipfile.ZipFile(p)as z:
 wb,_,sm=maps({k:z.read(k)for k in ['xl/workbook.xml','xl/_rels/workbook.xml.rels']})
 print('calc',wb.find(q('calcPr')).attrib);print('names',[(n.get('name'),n.text[:98])for n in wb.iter(q('definedName'))][:18])
 with (w/'f27.tsv').open('w')as out:
  for n,path in sm.items():
   co=collections.Counter();tot=0;nf=0;arrays=0
   for e,c in E.iterparse(z.open(path)):
    if c.tag==q('c'):
     f=c.find(q('f'))
     if f is not None:
      assert f.text and f.get('t','normal') not in ['shared','dataTable'], (n,c.get('r'))
      t=f.text or '';nf+=1;tot+=len(t);arrays+=int(f.get('t')=='array')
      if n=='BBG Verify' and any(token in t for token in ('BDP(','BDH(','BDS(')):
       assert '$B$2="On"' in t,(n,c.get('r'))
      if n=='AH Delta': assert f.get('t')!='array'
      print(n,c.get('r'),t.replace('\n',' '),sep='\t',file=out)
      co.update(re.findall(r'\b(OFFSET|INDIRECT|TODAY|NOW|BDP|BQL|BDH|SUMPRODUCT|INDEX|MATCH|IFERROR|COUNTIF|AVERAGEIF|VLOOKUP|AGGREGATE|SUMIF|ROW|ROWS|FILTER|RANK)\(',t))
     c.clear()
    elif c.tag==q('row'):c.clear()
   if nf:print(n,nf,tot//1000,'k',arrays,dict(co))
from collections import Counter,defaultdict
from bisect import bisect_left,bisect_right
from pathlib import Path
from zipfile import ZipFile
import re,sys,resource
from patch_peer_workbook import maps,q
from openpyxl.utils import column_index_from_string as col,get_column_letter as letter
from functools import lru_cache

file=w/'f27.tsv'
sheets={};cols=defaultdict(list);coords={};loc=[]
def rows():
 for line in file.open():
  n,a,t=line.rstrip('\n').split('\t',2);yield n,a,t
for n,a,t in rows():
 k=sheets.setdefault(n.upper(),len(sheets));c=int(col(a.rstrip('0123456789')));r=int(a[len(letter(c)):])
 cid=(k*20000+c)*1100000+r
 coords[cid]=len(loc);loc.append((n,a));cols[k,c].append(r)
# Model references to Bloomberg's otherwise-empty result cells as dependencies
# of the anchor. These are reserved output blocks, not forecasts of actual replies.
anchors=Counter()
for idx,(n,a,t) in enumerate(rows()):
 k=sheets[n.upper()];c=col(a.rstrip('0123456789'));r=int(a[len(letter(c)):])
 if 'BQL(' in t and n=='Valuation Data': width,height=8,8
 elif 'BDH(' in t and n!='BBG Verify':
  width=2; height={'AH Recent':65,'Peer Live':3000,'Live History':2200,'AH Reference':2300,'AH Compare Live':2200}[n]
 else:continue
 anchors[n]+=1
 for ac in range(c,c+width):
  base=(k*20000+ac)*1100000
  for ar in range(r,r+height):
   if ar==r and ac==c:continue
   assert base+ar not in coords,(n,a,letter(ac),ar,'overlapping response cells')
   coords[base+ar]=idx;cols[k,ac].append(ar)
print('Reserved response blocks',anchors)
for xs in cols.values():xs.sort()
book=p
with ZipFile(book)as z:
 wb,_,sm=maps({n:z.read(n) for n in ('xl/workbook.xml','xl/_rels/workbook.xml.rels')})
names={x.get('name').upper():x.text for x in wb.iter(q('definedName')) if not x.get('name').startswith('_xlnm')}
aname=re.compile(r'(?<![A-Z0-9_.])(?:'+'|'.join(map(re.escape,names))+r')(?![A-Z0-9_.])')
# Only references where Excel reads the value. ROW and COLUMN use coordinates.
refs=re.compile(r"(?<![A-Z0-9_.])(?:(?:'((?:[^']|'')+)'|([A-Z0-9_.]+))!)?([A-Z]{1,3})([1-9]\d{0,6})(?::([A-Z]{1,3})([1-9]\d{0,6}))?(?![A-Z0-9_.(])")
clean=re.compile(r'"(?:[^"]|"")*"|\b(?:ROW|COLUMN|ROWS|COLUMNS)\([^()]*\)')
N=len(loc);edges=[None]*N;wide={};bad=Counter();direct=Counter()
@lru_cache(None)
def cc(word):return col(word)
@lru_cache(12000)
def block(k,c,lo,hi):
 base=(k*20000+c)*1100000
 x=cols.get((k,c))
 if not x:return ()
 i=bisect_left(x,lo);j=bisect_right(x,hi)
 if i>=j:return ()
 if j-i<=12:return tuple({coords[base+r]for r in x[i:j]})
 key=k,c,i,j
 if key in wide:return (wide[key],)
 return (pack(k,c,i,j),)
def pack(k,c,i,j):
 key=k,c,i,j
 if key in wide:return wide[key]
 if j-i>128:
  m=(i+j)//2;children=(pack(k,c,i,m),pack(k,c,m,j))
 else:
  base=(k*20000+c)*1100000
  children=tuple({coords[base+r] for r in cols[k,c][i:j]})
 wide[key]=len(edges);edges.append(children);return wide[key]
for i,(n,a,t) in enumerate(rows()):
 k=sheets[n.upper()];t=clean.sub('',t.upper().replace('$',''))
 t=aname.sub(lambda m:names[m[0]].upper().replace('$',''),t)
 deps=set()
 for m in refs.finditer(t):
  s=m[1] or m[2];sk=sheets.get(s,-1) if s else k
  if sk<0:continue
  c=cc(m[3]);r=int(m[4])
  if m[5]:
   d=cc(m[5]);h=int(m[6])
   for a1 in range(min(c,d),max(c,d)+1):deps.update(block(sk,a1,min(r,h),max(r,h)))
   if sk==k and c<=cc(a.rstrip('0123456789'))<=d and r<=int(a.lstrip('ABCDEFGHIJKLMNOPQRSTUVWXYZ'))<=h:direct[n]+=1
  else:
   j=coords.get((sk*20000+c)*1100000+r)
   if j!=None:deps.add(j)
   if j==i:direct[n]+=1
 edges[i]=tuple(deps)
 if re.search(r'\b[A-Z]{1,3}:[A-Z]{1,3}\b|INDIRECT\(|OFFSET\(|\[[^]]+\]',t):bad[n]+=1
print('graph',N,len(edges),sum(map(len,edges)),'direct',direct,'other',bad,'rss(MiB)',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024**2)
# iterative DFS with back edges
state=bytearray(len(edges));back=Counter();examples={};selection=set()
for start in range(N):
 if state[start]:continue
 stack=[(start,iter(edges[start]))];state[start]=1
 while stack:
  i,it=stack[-1];j=next(it,None)
  if j==None:state[i]=2;stack.pop();continue
  if state[j]==2:continue
  if not state[j]:stack.append((j,iter(edges[j])));state[j]=1;continue
  path=[]
  for z,_ in reversed(stack):
   if z<N:path.append(loc[z])
   if z==j:break
  path=path[::-1];key=tuple((x,a.rstrip('0123456789')) for x,a in path[:10]);back[key]+=1
  if key not in examples:examples[key]=path[:15];selection.update(path[:15])
print('back edges',sum(back.values()),'groups',len(back));print([(v,examples[k])for k,v in back.most_common(16)])
for n,a,t in rows():
 if (n,a) in selection:print(n,a,t[:410])

assert N and not bad and not back and not direct
print('PASS saved formula dependency scan including reserved history and valuation outputs')
audit.cleanup()
