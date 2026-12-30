import argparse,json
from pathlib import Path
from env import rollout
from search_v2 import *
def main():
    p=argparse.ArgumentParser();p.add_argument('--seed',type=int,default=93001);p.add_argument('--count',type=int,default=1);p.add_argument('--parity',action='store_true');p.add_argument('--checkpoint',choices=['91','92'],default='91');a=p.parse_args()
    rows=[];checks=0
    for s in ['91','92'] if a.parity else [a.checkpoint]:
        w=np.load(Path(__file__).resolve().parent/f'frozen-{s}.npy')
        for i,start in enumerate(generate(a.seed,a.count)):
            width=8 if i%2==0 else 16
            result=rollout(start,width,w)
            if a.parity:
                expected=search(start,w,'policy')
                assert (result['cost'],result['trace'],result['expanded'],result['edges'])==(expected[0],expected[1],expected[2],expected[3]);checks+=1
            else:rows.append({'checkpoint':s,'input':start,'width':width,**result})
    print(json.dumps({'parity_cases':checks,'runs':rows},indent=2))
if __name__=='__main__':main()
