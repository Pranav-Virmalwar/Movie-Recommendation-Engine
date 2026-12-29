# Movie recommendations: retrieval, ranking and evaluation

An independent movie recommendation prototype using the MovieLens 100K research dataset. It compares a two-stage item-based collaborative recommender with a most-popular baseline using a global chronological split. The API runs locally with Python's standard library; no Microsoft Recommenders code is copied. [Microsoft Recommenders](https://github.com/microsoft/recommenders) is a useful reference for recommendation workflows.

## Results

On a single held-out time split, the two-stage model achieves recall@10 **0.0716**, NDCG@10 **0.2676**, and catalog coverage **7.86%**. The popularity baseline achieves **0.0850**, **0.2667**, and **4.67%**, respectively. The model narrowly exceeds the baseline on NDCG and coverage but **does not beat it on recall**; the NDCG difference is small and no significance claim is made. See [the experiment report](reports/experiment.md) and the machine-readable [offline results](results/offline.json).

## Reproduce

Requires Python 3.10+; no third-party packages. Download MovieLens 100K directly from GroupLens. The dataset is **not included**: its license prohibits redistribution and requires permission for commercial use. Consult the dataset README before use.

```sh
mkdir -p data
curl -fsSL https://files.grouplens.org/datasets/movielens/ml-100k.zip -o data/ml-100k.zip
unzip -n data/ml-100k.zip -d data
python3 -m unittest discover -s tests -v
python3 evaluate.py
python3 api.py --weight 0.25
```

In another terminal, run `curl 'http://127.0.0.1:8765/recommend?user_id=42&k=10'`, or `python3 benchmark.py --requests 500` for the local latency benchmark. The API returns movie IDs, not titles, and binds to localhost. It retrains on the train+validation portion at startup to keep the test period held out. For deployment, package the model artifact and dataset ingestion separately; this standard-library development server is not production-hardened.

## Design and cold starts

The system retrieves up to 40 co-liked neighbors per positive user interaction, plus a popular-item candidate pool. It ranks candidates by normalized collaborative similarity with a popularity feature, selecting the popularity weight on validation NDCG. Items already rated by the user are filtered out. The baseline ranks unseen items by the count of training ratings of 4 or 5.

New users and users with no positive history receive popular unseen items. New items without training interactions cannot be retrieved: their test positives remain in the evaluation denominator. A production system would require a catalog-onboarding path, content features, exploration and an explicit eligibility timestamp before new items could be recommended. This prototype does not implement that onboarding path.

## Data attribution

F. Maxwell Harper and Joseph A. Konstan, “The MovieLens Datasets: History and Context,” ACM Transactions on Interactive Intelligent Systems 5(4), 2015, [doi:10.1145/2827872](https://doi.org/10.1145/2827872). Data from [GroupLens](https://grouplens.org/datasets/movielens/100k/); no endorsement is implied.
