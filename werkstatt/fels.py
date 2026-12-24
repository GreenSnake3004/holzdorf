# Verkleinert fotografierte Steine auf wenige Dreiecke, Foto und Relief bleiben: fels.py
import json,sys
sys.argv=['x','-']; exec(open('baum.py').read().rsplit('backe(',1)[0])
def stein(ziel,quellen,farbe,relief,gross=512,q=78):
    teile=[]
    for t,dreh in quellen:
        p,n,u,i=kurz(t,None,ziel); 
        if dreh=='z': p=p[:,[0,2,1]]*[1,1,-1]; n=n[:,[0,2,1]]*[1,1,-1]
        lo,hi=p.min(0),p.max(0); p=(p-[(lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2])/(hi-lo).max(); u=u-np.floor(u.min(0)); print(t['knoten'],len(i),len(p),(hi-lo).round(2),u.max(0))
        teile.append(dict(p=b64((p*8192).round().astype('<i2')),n=b64((n*127).round().astype('i1')),u=b64((u*8192).round().astype('<i2')),i=b64(i.astype('<u2').ravel()),g=[round(float(x),3) for x in (hi-lo)/(hi-lo).max()]))
    k=lambda f:Image.open(f).convert('RGB').resize((gross,gross),Image.LANCZOS)
    return dict(teile=teile,rinde=webp(k(farbe),q),relief=webp(k(relief),82))
T=lade('rock_moss_set_01'); d=stein(700,[(t,0) for t in T],T[0]['farbe'],T[0]['relief'],1024); d['teile']+=stein(90,[(T[k],0) for k in(0,3,5)],T[0]['farbe'],T[0]['relief'],8)['teile']; json.dump(d,open('fels1.json','w'))
T=lade('tree_stump_01'); d=stein(500,[(T[0],0)],T[0]['farbe'],T[0]['relief']); json.dump(d,open('stumpf.json','w'))
T=lade('dead_tree_trunk'); d=stein(400,[(T[0],0)],T[0]['farbe'],T[0]['relief']); json.dump(d,open('stammholz.json','w'))
T=lade('fern_02'); A=[f for f in __import__('os').listdir(M+'fern_02')]; print(A,[len(t['I']) for t in T])
for f in('fels1','stumpf','stammholz'): print(f,len(open(f+'.json').read())//1024,'KB')
