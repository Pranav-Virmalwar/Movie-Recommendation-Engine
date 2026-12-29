"""Measure loopback HTTP request latency against a running local server."""
import argparse,json,math,platform,sys,time,urllib.request
from datetime import datetime,timezone
from pathlib import Path
from recommender import load_ratings,split_time

def main():
    p=argparse.ArgumentParser();p.add_argument('--url',default='http://127.0.0.1:8765');p.add_argument('--ratings',default='data/ml-100k/u.data');p.add_argument('--requests',type=int,default=500);p.add_argument('--output',default='results/latency.json');a=p.parse_args()
    if a.requests<1:raise ValueError('requests must be positive')
    train,val,test,_=split_time(load_ratings(a.ratings));users=sorted({u for u,_,_,_ in test});known={u for u,_,_,_ in train+val}
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    def request(u):
        start=time.perf_counter()
        with opener.open(f'{a.url}/recommend?user_id={u}&k=10',timeout=10) as r:
            if r.status!=200:raise RuntimeError(f'HTTP {r.status}')
            data=json.load(r)
        return (time.perf_counter()-start)*1000,data
    for u in users[:20]:request(u)
    times=[];cold=0
    for i in range(a.requests):
        u=users[i%len(users)];elapsed,result=request(u);times.append(elapsed);cold+=u not in known
    ordered=sorted(times);pct=lambda p:ordered[math.ceil(p*len(ordered))-1]
    result={'requests':len(times),'warmup_requests':min(20,len(users)),'concurrency':1,'endpoint':a.url+'/recommend','k':10,
            'user_sampling':'round-robin distinct test-period users sorted by ID','cold_user_requests':cold,
            'p50_ms':pct(.5),'p95_ms':pct(.95),'p99_ms':pct(.99),'max_ms':max(times),
            'timing':'client-side HTTP on loopback, includes request, ranking, serialization and response',
            'environment':{'python':sys.version.split()[0],'platform':platform.platform()},'run_at':datetime.now(timezone.utc).isoformat()}
    Path(a.output).parent.mkdir(parents=True,exist_ok=True);Path(a.output).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
