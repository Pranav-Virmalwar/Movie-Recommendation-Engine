import argparse,json,platform,sys,time
from pathlib import Path
from recommender import load_ratings,split_time,Recommender,evaluate

def main():
    p=argparse.ArgumentParser();p.add_argument('--ratings',default='data/ml-100k/u.data');p.add_argument('--output',default='results/offline.json');args=p.parse_args()
    rows=load_ratings(args.ratings);train,val,test,cuts=split_time(rows)
    print('Fitting validation model...',flush=True);model=Recommender(train)
    trials=[]
    for weight in (0,.1,.25,.5,1):
        model.weight=weight;score=evaluate(model,val);trials.append({'weight':weight,**score})
    chosen=max(trials,key=lambda x:x['ndcg_at_k'])['weight']
    print('Refitting for test...',flush=True);model=Recommender(train+val,weight=chosen)
    result={'dataset':'MovieLens 100K','split':'global chronological 70/15/15, timestamp ties assigned to later partition',
            'counts':{'train':len(train),'validation':len(val),'test':len(test)},'cutoffs_unix':cuts,
            'positive_rating_threshold':4,'k':10,'validation_selection_metric':'NDCG@10','validation_trials':trials,
            'chosen_weight':chosen,'baseline_test':evaluate(model,test,baseline=True),'two_stage_test':evaluate(model,test),
            'environment':{'python':sys.version.split()[0],'platform':platform.platform()},'generated_at_unix':int(time.time())}
    Path(args.output).parent.mkdir(parents=True,exist_ok=True);Path(args.output).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
