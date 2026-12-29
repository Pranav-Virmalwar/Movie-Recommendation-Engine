import argparse,json,time
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import parse_qs,urlparse
from recommender import Recommender,load_ratings,split_time

def main():
    p=argparse.ArgumentParser();p.add_argument('--ratings',default='data/ml-100k/u.data');p.add_argument('--weight',type=float,default=.25);p.add_argument('--port',type=int,default=8765);args=p.parse_args()
    train,val,_,_=split_time(load_ratings(args.ratings));model=Recommender(train+val,weight=args.weight)
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            parsed=urlparse(self.path)
            if parsed.path!='/recommend':return self.send_json(404,{'error':'not found'})
            try:
                q=parse_qs(parsed.query);user=int(q['user_id'][0]);k=int(q.get('k',['10'])[0]);assert 1<=k<=50 and user>=0
            except (KeyError,ValueError,AssertionError):return self.send_json(400,{'error':'user_id must be a nonnegative integer; k must be 1..50'})
            start=time.perf_counter();items=model.recommend(user,k)
            self.send_json(200,{'user_id':user,'items':items,'fallback':user not in model.likes,'ranking_ms':round((time.perf_counter()-start)*1000,3)})
        def send_json(self,status,obj):
            data=json.dumps(obj).encode();self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
        def log_message(self,*args):pass
    print(f'Listening on http://127.0.0.1:{args.port}',flush=True);ThreadingHTTPServer(('127.0.0.1',args.port),Handler).serve_forever()
if __name__=='__main__':main()
