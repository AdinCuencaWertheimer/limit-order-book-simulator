"""Historical L2 event replay. Integer satoshis, USD prices, microsecond receipt times."""
import csv, gzip, json, heapq
from itertools import groupby
from pathlib import Path
from decimal import Decimal
from collections import Counter

START=1704067200000000
MIN=60000000
SIZE=100000
RANKS=(0,25,50,75,100)
RULES=('back_first','proportional','front_first')

def stream(name):
    with gzip.open('work/'+name+'.gz','rt') as f:
        rows=csv.reader(f)
        next(rows)
        last=0
        for r in rows:
            ts=int(r[3])
            assert ts>=last and r[0:2]==['bitstamp','BTCUSD']
            last=ts
            amount=Decimal(r[7])*100000000
            assert amount>=0 and amount==int(amount)
            yield ts,name,r[4],r[5],Decimal(r[6]),int(amount)

def advance(ahead,depth,removed,rule):
    # Residual depth excludes matched prints. A cancellation cannot fill a probe.
    if not depth:return 0
    if rule=='front_first':return max(0,ahead-removed)
    if rule=='back_first':return min(ahead,depth-removed)
    return round(ahead*(depth-removed)/depth)

class Book:
    def __init__(self):
        self.levels={'bid':{},'ask':{}}
    def update(self,side,price,size):
        levels=self.levels[side]
        if size:levels[price]=size
        else:levels.pop(price,None)
    def top(self):
        b,a=self.levels.values()
        return (max(b),min(a)) if b and a else None

class Probe:
    def __init__(self,side,price,depth,start):
        self.side,self.price,self.depth,self.start=side,price,depth,start
        self.states={(r,q):[depth*q//100,0,None] for r in RULES for q in RANKS}
    def trade(self,price,size,ts):
        through=price<self.price if self.side=='bid' else price>self.price
        if price!=self.price and not through:return
        for state in self.states.values():
            if state[2]!=None:continue
            ahead,filled,_=state
            if through:
                ahead,filled=0,SIZE
            else:
                filled+=max(0,size-ahead)
                ahead=max(0,ahead-size)
            state[:]=[ahead,min(filled,SIZE),(ts-self.start)/1e6 if filled>=SIZE else None]
        self.depth=max(0,self.depth-size) if not through else 0
    def resize(self,new):
        if new<self.depth:
            for (r,q),state in self.states.items():
                state[0]=advance(state[0],self.depth,self.depth-new,r)
        self.depth=new

def replay():
    Path('results').mkdir(exist_ok=True)
    book=Book()
    stats=Counter()
    trials=[]
    quotes=[]
    active={}
    boundary=START
    snapshot=False
    seen=set()
    events=heapq.merge(stream('book'),stream('trades'),key=lambda x:x[0])
    for ts,batch in groupby(events,key=lambda x:x[0]):
        while boundary<=ts and boundary<=START+1440*MIN:
            for probe,initial in active.values():
                for (r,q),(_,filled,delay) in probe.states.items():
                    trials.append([(probe.start-START)//MIN,probe.side,str(probe.price),initial,r,q,filled,delay])
            active={}
            top=book.top()
            if boundary<START+1440*MIN and top and top[0]<top[1] and not snapshot:
                row=[(boundary-START)//MIN]
                for side,p in zip(('bid','ask'),top):
                    depth=book.levels[side][p]
                    active[side]=(Probe(side,p,depth,boundary),depth)
                    row.extend([p,depth])
                quotes.append(row)
            boundary+=MIN
        if ts>=START+1440*MIN:break
        rows=list(batch)
        # Resolve receipt-time ties with prints first, then aggregate level replacements.
        for _,name,ident,side,p,n in rows:
            stats[name]+=1
            if name!='trades':continue
            assert ident not in seen and side in ('buy','sell')
            seen.add(ident)
            passive='bid' if side=='sell' else 'ask'
            if passive in active:active[passive][0].trade(p,n,ts)
        for _,name,flag,side,p,n in rows:
            if name!='book':continue
            if flag=='true' and not snapshot:
                stats['snapshots']+=1
                book=Book()
                active={}
            snapshot=flag=='true'
            book.update(side,p,n)
            if side in active and active[side][0].price==p:active[side][0].resize(n)
    # The last minute is right-censored if the file ends before the next boundary.
    stats['complete_minutes']=len(trials)//30
    stats['sampled_minutes']=len(quotes)
    for fn,header,rows in [('quotes','minute,bid,bid_sat,ask,ask_sat',quotes),
                           ('trials','minute,side,price,depth_sat,rule,percent_ahead,filled_sat,full_seconds',trials)]:
        with open('results/'+fn+'.csv','w',newline='') as f:
            w=csv.writer(f);w.writerow(header.split(','));w.writerows(rows)
    Path('results/audit.json').write_text(json.dumps(stats,indent=2))
    print(stats)
if __name__=='__main__':replay()
