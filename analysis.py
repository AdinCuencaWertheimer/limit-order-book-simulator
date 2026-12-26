import csv,random,json,statistics
from collections import defaultdict
from pathlib import Path
from simulator import RULES,RANKS
samples=defaultdict(list)
for x in csv.DictReader(open('results/trials.csv')):
    for side in ('both',x['side']):
        samples[side,x['rule'],int(x['percent_ahead'])].append((int(x['minute']),float(x['full_seconds'] or 'inf'),int(x['filled_sat'])))
summary=[]
for (side,r,q),a in samples.items():
    delays=[t for _,t,_ in a if t<=60]
    summary.append([side,r,q,len(a),*[round(100*sum(t<=h for _,t,_ in a)/len(a),3) for h in (5,15,30,60)],
                    round(100*sum(n>0 for _,_,n in a)/len(a),3),statistics.median(delays) if delays else ''])
with open('results/summary.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow('side,rule,percent_ahead,n,full_5s_pct,full_15s_pct,full_30s_pct,full_60s_pct,any_60s_pct,median_full_seconds'.split(','))
    w.writerows(summary)
rng=random.Random(31)
lines=[]
for rule in RULES:
    rows=[x for x in summary if x[:2]==['both',rule]]
    hours=defaultdict(list)
    for front,back in zip(samples['both',rule,0],samples['both',rule,100],strict=True):
        assert front[0]==back[0] and front[1]<=back[1]
        hours[front[0]//60].append(100*((front[1]<=60)-(back[1]<=60)))
    blocks=[(sum(h),len(h)) for h in hours.values()]
    draws=[]
    for _ in range(3000):
        draw=rng.choices(blocks,k=len(blocks))
        draws.append(sum(x for x,y in draw)/sum(y for x,y in draw))
    draws.sort()
    gap=rows[0][7]-rows[-1][7]
    print(rule,[x[7] for x in rows],gap,draws[75],draws[2924])
    lines.append('| '+rule+' | '+' | '.join(f'{x[7]:.2f}%' for x in rows)+f' | {gap:.2f} ({draws[75]:.2f}–{draws[2924]:.2f}) |')
Path('results/effects.md').write_text('# Full fills within 60 seconds\n\n|Cancellation allocation|Front|25% ahead|50%|75%|Back|Front minus back, pp (95% hour bootstrap)|\n|---|---:|---:|---:|---:|---:|---:|\n'+'\n'.join(lines),encoding='utf8')
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="860" height="440" viewBox="0 0 860 440"><rect width="860" height="440" rx="16" fill="#0c2330"/><g font-family="Arial,sans-serif" fill="#edf7fa"><text x="40" y="46" font-size="26" font-weight="bold">Full fills within 60 seconds</text><text x="40" y="74" font-size="15">Bitstamp BTC/USD   ·   1 Jan 2024   ·   2,872 paired side observations</text>']
for n in range(36,46,2):
    y=350-(n-36)*26
    svg.append(f'<path d="M92 {y}H684" stroke="#335260"/><text x="43" y="{y+5}">{n}%</text>')
for rule,color in zip(RULES,['#ffa578','#64ebd0','#adacff']):
    ys=[x[7] for x in summary if x[:2]==['both',rule]]
    pts=[(100+i*145,350-(n-36)*26) for i,n in enumerate(ys)]
    coords=' '.join(f'{x},{y}' for x,y in pts)
    svg.append(f'<polyline points="{coords}" stroke="{color}" stroke-width="3" fill="none"/>')
    for x,y in pts:svg.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{color}"/>')
    svg.append(f'<text x="699" y="{pts[-1][1]+5}" fill="{color}">{rule.replace("_"," ").title()}</text>')
for i,q in enumerate(RANKS):svg.append(f'<text text-anchor="middle" x="{100+145*i}" y="379">{q}%</text>')
svg.append('<text x="390" text-anchor="middle" y="414">Displayed quantity ahead at entry</text></g></svg>')
Path('results/queue.svg').write_text(''.join(svg),encoding='utf8')
