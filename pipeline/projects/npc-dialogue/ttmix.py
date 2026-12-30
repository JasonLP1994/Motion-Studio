import sys;K=[int(x) for x in sys.argv[1:]];sys.argv=['x','n'];sys.path.insert(0,'.')
exec(open('tt.py').read().split('if __name__')[0])
import mix
from mix import bed,save,VO
vs=np.load('a/vs.npy');S_={'main':vs,'hook':VO['hook']}
def cut(x,a,b):
    y=x[a*1600:b*1600].copy();k=240;y[:k]*=np.linspace(0,1,k);y[-k:]*=np.linspace(1,0,k);return y
for k in K:
    x=np.concatenate([cut(S_[p],a,b) for p,a,b in rng(k)]+[np.zeros(TAIL*1600,np.float32)]);y=np.concatenate([cut(VO[p],a,b) for p,a,b in rng(k)]+[np.zeros(TAIL*1600,np.float32)]);h=[]
    if k==12:a0=rng(k)[0][1]/30;h=[(q-a0,w-a0) for q,w,_,_ in TQ]
    b=bed(y,(4+k*7)*48000,h);b[:14400]*=np.linspace(0,1,14400);b[-67200:]*=np.linspace(1,0,67200);print(k,round(save(x+b,f'a/t{k}.wav'),1),round(len(x)/48000,2))
