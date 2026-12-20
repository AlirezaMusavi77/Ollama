"""Run in WebUI Python with src/memory on PYTHONPATH. All data are synthetic."""
import csv
import json
import os
import sqlite3
import statistics
import tempfile
import time
from pathlib import Path

import phase4_memory as m

ROWS = {
    'company':['ExampleCo'], 'occupation':['full-stack developer'],
    'skills':['Laravel, Vue and Docker'], 'os':['Ubuntu'], 'name':['Sam'],
    'city':['Lisbon'], 'fact:favorite music':['jazz'],
    'project:pine':['Pine','Laravel','Vue'], 'project:birch':['Birch','Django','React'],
    'fact:کار':['من روی توسعه فروشگاه اینترنتی کار می‌کنم.'],
    'fact:ورزش':['ورزش محبوب من شنا است.'],
    'fact:نوشیدنی':['هر صبح چای سبز می نوشم.'],
    'fact:سفر':['تعطیلات بعدی به شیراز سفر می کنم.'],
    'fact:حیوان':['یک گربه خانگی دارم.'],
}
K = 3


def fixture(path, rows):
    db = sqlite3.connect(path)
    db.execute('CREATE TABLE facts(owner TEXT NOT NULL,kind TEXT NOT NULL,value TEXT NOT NULL,PRIMARY KEY(owner,kind))')
    db.executemany('INSERT INTO facts VALUES(?,?,?)',
                   [('owner',k,json.dumps(v)) for k,v in rows.items()])
    db.commit()
    m.migrate(db)
    return db


def metrics(samples, threshold):
    hits, rr, negative, cross = [], [], [], []
    for q,scores in samples:
        s = m.norm(q['query'])
        keys = (list(m.relevant(s,ROWS)) if threshold is None else
                list(m.pack(m.rank(s,ROWS,scores,threshold),ROWS)))[:K]
        gold = q['expected']
        if gold == '-':
            negative.append(bool(keys))
        else:
            hits.append(gold in keys)
            rr.append(1/(keys.index(gold)+1) if gold in keys else 0)
            if q['direction'] in ('fa-en','en-fa'):
                cross.append(gold in keys)
    return [round(statistics.mean(x),4) for x in
            (hits,[h/K for h in hits],rr,negative,cross)]


def quality(path, split):
    db = fixture(path,ROWS)
    with Path(__file__).with_name('queries.tsv').open() as f:
        cases = [q for q in csv.DictReader(f,delimiter='\t') if q['split']==split]
    samples = [(q,m.cosines(db,'owner',m.norm(q['query']),ROWS)) for q in cases]
    print(split,len(samples),'keyword',metrics(samples,None))
    for threshold in ([x/100 for x in range(74,91)] if split=='cal' else [m.MIN_SCORE]):
        print(threshold,metrics(samples,threshold))
    for direction in ('en-en','fa-fa','en-fa','fa-en'):
        subset = [(q,sc) for q,sc in samples if q['direction']==direction]
        hits = [0,0]
        for q,sc in subset:
            s = m.norm(q['query'])
            hits[0] += q['expected'] in list(m.relevant(s,ROWS))[:K]
            hits[1] += q['expected'] in list(m.pack(m.rank(s,ROWS,sc),ROWS))[:K]
        print(direction,len(subset),'keyword/hybrid hits',hits)
    for q,scores in samples:
        s = m.norm(q['query'])
        keys = list(m.pack(m.rank(s,ROWS,scores),ROWS))[:K]
        if (q['expected']=='-' and keys) or (q['expected']!='-' and q['expected'] not in keys):
            print('miss',q['query'],keys,round(max(scores.values()),3),
                  round(scores.get(q['expected'],0),3))
    db.close()


def elapsed(fn):
    t = time.perf_counter()
    fn()
    return round(1000*(time.perf_counter()-t),3)


def rss():
    return int(Path('/proc/self/status').read_text().split('VmRSS:')[1].split()[0])


def scale(path,n):
    rows = dict(list(ROWS.items())[:n])
    for i in range(n-len(rows)):
        rows['fact:reading '+str(i)] = ['Synthetic travel diary entry number '+str(i)]
    db = fixture(path,rows)
    question = 'Write a short bio about my career and tech stack'
    def query():
        assert m.manage('owner',question,path)[1]
    print('records',n,'rss before KiB',rss())
    print('first encoding ms',elapsed(lambda:m.encode(question,'query: ')),'rss after KiB',rss())
    print('index ms',elapsed(lambda:m.index_owner(db,'owner')))
    assert db.execute('SELECT count(*) FROM memory_vectors').fetchone()[0]==n
    print('bytes db/vectors',os.stat(path).st_size,
          db.execute('SELECT sum(length(vector)) FROM memory_vectors').fetchone()[0])
    print('first lookup ms',elapsed(query))
    for enabled in (False,True):
        m.SEMANTIC = enabled
        print('lookup median ms',enabled,statistics.median(elapsed(query) for _ in range(21)))
    print('warm encode median ms',statistics.median(elapsed(
        lambda:m.encode(question,'query: ')) for _ in range(21)))
    db.close()


if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        path = tmp+'/fixture.sqlite'
        mode = os.getenv('MODE','eval')
        if mode.isdigit():
            scale(path,int(mode))
        else:
            quality(path,mode)
