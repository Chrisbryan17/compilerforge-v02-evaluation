"""Fixed-shape masked frontier environment; compact policy evaluation reproduces search_v2.
Optional Gymnasium/PufferLib emulation path; neither package is installed here."""
from search_v2 import *
from verify import run as vm_run, cost as vm_cost
class Env:
    MAX_ACTIONS=EDGES+1
    def reset(self,*,seed=0,options=None):
        options=options or {};self.start=options.get('program',generate(seed,1)[0]);self.width=options.get('width',8)
        self.initial=cost(self.start);self.best=self.start;self.trace=[];self.seen=set();self.edges=0;self.cap=progsz(self.start)+8
        self.done=False;self.frontier={self.start:([],None,0,features(self.start,0,None,self.initial,self.initial,0))}
        return self.observe(),self.info()
    def observe(self):
        f=np.zeros((self.MAX_ACTIONS,D),np.float64);m=np.zeros(self.MAX_ACTIONS,np.int8)
        if not self.done:
            for i,(_,_,_,v) in enumerate(self.frontier.values()):f[i]=v;m[i]=1
        return {'features':f,'action_mask':m}
    def info(self):return {'initial':self.initial,'cost':cost(self.best),'trace':self.trace,'expanded':len(self.seen),'edges':self.edges}
    def step(self,a):
        if self.done or not isinstance(a,(int,np.integer)) or not 0<=a<len(self.frontier):raise ValueError('invalid mask')
        before=cost(self.best);p=list(self.frontier)[a];tr,_,_,_=self.frontier.pop(p);self.seen.add(p)
        for act in iter_actions(p):
            if self.edges>=EDGES:break
            self.edges+=1;i,path,r,n=act
            if n in self.seen or n in self.frontier or progsz(n)>self.cap:continue
            nt=tr+[act]
            if cost(n)<cost(self.best):self.best=n;self.trace=nt
            self.frontier[n]=(nt,r,cost(p)-cost(n),features(n,len(nt),r,self.initial,self.initial,cost(p)-cost(n)))
        self.done=not self.frontier or len(self.seen)>=EXPANSIONS or self.edges>=EDGES
        if self.done:
            x=np.random.default_rng(12345).integers(0,2**self.width,(32,4),dtype=np.uint32)
            assert vm_cost(self.best,self.width)==cost(self.best) and np.array_equal(vm_run(self.start,self.width,x),vm_run(self.best,self.width,x))
        return self.observe(),float(before-cost(self.best)),self.done,False,self.info()
    def close(self):pass
def rollout(program,width,w):
    e=Env();obs,_=e.reset(options={'program':program,'width':width});reward=0
    while not e.done:
        ids=np.flatnonzero(obs['action_mask']);a=int(ids[(obs['features'][ids]@w).argmax()])
        obs,r,_,_,info=e.step(a);reward+=r
    return {**info,'reward':reward}
def gym_adapter():
    import gymnasium as gym
    from gymnasium import spaces
    class Adapter(gym.Env):
        observation_space=spaces.Dict({'features':spaces.Box(-np.inf,np.inf,(EDGES+1,D),np.float64),'action_mask':spaces.MultiBinary(EDGES+1)})
        action_space=spaces.Discrete(EDGES+1)
        def __init__(self):self.e=Env()
        def reset(self,*,seed=None,options=None):
            super().reset(seed=seed);return self.e.reset(seed=0 if seed is None else seed,options=options)
        def step(self,a):return self.e.step(a)
        def close(self):self.e.close()
    return Adapter()
