"""Run with Python 3 in the folder containing assignment.csv and reader1/2.tsv."""
import csv
from statistics import mean
from pathlib import Path

def read(path):
    result = {}
    for line in Path(path).read_text().splitlines():
        if not line.strip(): continue
        idx, bits, note = line.split('\t',2)
        assert idx not in result and set(bits) <= {'0','1'} and len(bits)==10, line
        result[idx]=(bits,note)
    return result

rows=list(csv.DictReader(open('assignment.csv')))
a,b=read('reader1.tsv'),read('reader2.tsv')
assert set(a)==set(b)=={r['id'] for r in rows} and len(rows)==20
labels=['Formulation','PD','Cohort','Sensitivity','Uncertainty']
for r in rows:
    case=int(r['case'])
    src=r['source']
    r['skill']=labels[(case-1)%5]
    r['order']='forward' if src in ('elm','birch') else 'reverse'
    r['condition']='with' if src in ('elm','pine') else 'without'
    r['words']=int(r['words'])
    i=r['id']
    r['grade1'],r['note1']=a[i]
    r['grade2'],r['note2']=b[i]
    r['score']=mean(x.count('1') for x in (a[i][0],b[i][0]))
    r['decision']=mean(int(x[0]) for x in (a[i][0],b[i][0]))
rows.sort(key=lambda r:(r['case'],r['order'],r['condition']=='with'))
with open('scores.csv','w') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
assert all(len(set(r['source'] for r in rows if r['case']==f'{i:02}'))==4 for i in range(1,6))
print('Agreement out of 200',sum(x==y for i in a for x,y in zip(a[i][0],b[i][0])))
print('Longest answer', max(r['words'] for r in rows),'over limit',sum(r['words']>160 for r in rows))
for field,values in [('all',['all']),('skill',labels),('order',['forward','reverse']),('case',sorted(set(r['case'] for r in rows)))]:
    for v in values:
        out=[]
        for arm in ('without','with'):
            sub=[r for r in rows if r.get(field,'all')==v and r['condition']==arm]
            out.append([sum(r['score'] for r in sub),sum(r['decision'] for r in sub),round(mean(r['words'] for r in sub),1),sum(r['grade1'].count('1') for r in sub),sum(r['grade2'].count('1') for r in sub)])
        print(v,*out)
for r in rows:
    if r['score']<10:print(r['case'],r['condition'],r['id'],r['grade1'],r['grade2'],r['note1'],r['note2'])
