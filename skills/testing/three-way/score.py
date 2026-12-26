"""From the trial directory, run python3 score.py. Uses only the standard library."""
from pathlib import Path
from statistics import mean
import csv


def grades(file):
    out={}
    for s in Path(file).read_text().splitlines():
        if not s.strip():
            continue
        idx,bits,note=s.split('\t',2)
        assert idx not in out and len(bits)==8 and set(bits)<={'0','1'},s
        out[idx]=bits,note
    return out


readers=[grades(f'reader{i}.tsv') for i in (1,2)]
rows=list(csv.DictReader(Path('assignment.csv').read_text().splitlines()))
ids={r['id'] for r in rows}
assert len(rows)==len(ids)==60 and all(set(g)==ids for g in readers)
labels=['Formulation','PD','Cohort','Sensitivity','Uncertainty']
arms=['None','Original','Revised']
for r in rows:
    r['skill']=labels[(int(r['case'])-1)%5]
    r['words']=int(r['words'])
    for i,reader in enumerate(readers,1):
        r[f'grade{i}'],r[f'note{i}']=reader[r['id']]
    r['score']=mean(r[f'grade{i}'].count('1') for i in (1,2))
    r['decision']=mean(int(r[f'grade{i}'][0]) for i in (1,2))
rows.sort(key=lambda r:(r['case'],r['order'],arms.index(r['condition'])))
assert len({(r['case'],r['condition'],r['order']) for r in rows})==60
with open('scores.csv','w') as f:
    writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
agree=sum(x==y for r in rows for x,y in zip(r['grade1'],r['grade2']))
print('Agreement',agree,'of 480. Over word limit:',sum(r['words']>165 for r in rows))
print('Score, decision, mean words, reader 1, reader 2. Columns are',arms)
for field,values in [('all',['all']),('skill',labels),('order',['Forward','Reverse']),('case',[f'{i:02}' for i in range(1,11)])]:
    for v in values:
        result=[]
        for arm in arms:
            sub=[r for r in rows if r.get(field,'all')==v and r['condition']==arm]
            result.append([sum(r['score'] for r in sub),sum(r['decision'] for r in sub),round(mean(r['words'] for r in sub),1),
                           sum(r['grade1'].count('1') for r in sub),sum(r['grade2'].count('1') for r in sub)])
        print(v,*result)
for r in rows:
    if r['score']<8:
        print(r['case'],r['condition'],r['id'],r['grade1'],r['grade2'],r['note1'],r['note2'])
