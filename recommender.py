"""Two-stage item-based collaborative recommendations using Python's standard library."""
import csv
import math
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

def load_ratings(path):
    with open(path, encoding='utf8') as f:
        rows=[(int(u),int(i),int(r),int(t)) for u,i,r,t in csv.reader(f,delimiter='\t')]
    return sorted(rows,key=lambda x:x[3])

def split_time(rows):
    """Global chronological 70/15/15 split; timestamp ties stay in later split."""
    a,b=rows[int(len(rows)*.70)][3],rows[int(len(rows)*.85)][3]
    return ([x for x in rows if x[3]<a],[x for x in rows if a<=x[3]<b],
            [x for x in rows if x[3]>=b],(a,b))

class Recommender:
    def __init__(self, rows, weight=.25, neighbors=40, candidate_pool=100):
        self.weight=weight; self.neighbors=neighbors; self.candidate_pool=candidate_pool
        self.seen=defaultdict(set); self.likes=defaultdict(set); self.pop=Counter(); self.catalog=set()
        for u,i,r,_ in rows:
            self.seen[u].add(i);self.catalog.add(i)
            if r>=4:self.likes[u].add(i)
        counts=Counter();pairs=Counter()
        for items in self.likes.values():
            counts.update(items);pairs.update(combinations(sorted(items),2))
        self.pop=counts; self.popular=sorted(self.catalog,key=lambda i:(-counts[i],i));self.sim=defaultdict(list)
        for (a,b),count in pairs.items():
            value=count/math.sqrt(counts[a]*counts[b]);self.sim[a].append((b,value));self.sim[b].append((a,value))
        for item in self.sim:self.sim[item].sort(key=lambda x:(-x[1],x[0]));self.sim[item]=self.sim[item][:neighbors]
        self.max_pop=max(counts.values(),default=1)

    def recommend(self,user,k=10,baseline=False):
        seen=self.seen.get(user,set())
        if baseline or not self.likes.get(user):return [i for i in self.popular if i not in seen][:k]
        scores=defaultdict(float)
        for liked in self.likes[user]:
            for candidate,score in self.sim.get(liked,[]):
                if candidate not in seen:scores[candidate]+=score
        # Candidate retrieval is collaborative neighbours plus popular backfill.
        candidates=set(scores)
        candidates.update(i for i in self.popular[:self.candidate_pool] if i not in seen)
        max_score=max(scores.values(),default=1)
        return sorted(candidates,key=lambda i:(-(scores[i]/max_score+self.weight*self.pop[i]/self.max_pop),i))[:k]

def evaluate(model,rows,k=10,baseline=False):
    targets=defaultdict(set)
    for u,i,r,_ in rows:
        if r>=4 and i not in model.seen.get(u,set()):targets[u].add(i)
    recall=[];ndcg=[];recommended=set();cold_users=0;cold_items=0;total_targets=0
    for u,truth in targets.items():
        recs=model.recommend(u,k,baseline);recommended.update(recs)
        cold_users+=u not in model.seen;cold_items+=len(truth-model.catalog);total_targets+=len(truth)
        hits=[int(i in truth) for i in recs];recall.append(sum(hits)/len(truth))
        dcg=sum(hit/math.log2(pos+2) for pos,hit in enumerate(hits))
        ideal=sum(1/math.log2(pos+2) for pos in range(min(k,len(truth))))
        ndcg.append(dcg/ideal if ideal else 0)
    return {'users':len(targets),'recall_at_k':sum(recall)/len(recall) if recall else 0,
            'ndcg_at_k':sum(ndcg)/len(ndcg) if ndcg else 0,'catalog_coverage':len(recommended)/len(model.catalog) if model.catalog else 0,
            'recommended_distinct':len(recommended),'eligible_catalog':len(model.catalog),'cold_users':cold_users,
            'cold_item_targets':cold_items,'total_targets':total_targets}
