# Verschönert das Pferd (Quaternius, CC0): glattere Form, Fellfarben, Satteldecke, Sattel, Zaumzeug. Schreibt pferd.pkl und Probehaltungen.
import sys;sys.path.insert(0,'/tmp/claude-0/s/583443291793/scratchpad/umbau')
from koerper0 import Glb;import numpy as np,trimesh,json,pickle
from scipy.spatial import cKDTree
g=Glb('/tmp/claude-0/s/583443291793/scratchpad/modelle/quaternius-showcase/public/glb/animals_pack/Horse.glb');j=g.j;sk=j['skins'][0];ST=.46*100
ibm=g.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
def rot(q):
    x,y,z,w=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def welt(an=None,t=0):
    st=[dict(translation=n.get('translation',[0,0,0]),rotation=n.get('rotation',[0,0,0,1]),scale=n.get('scale',[1,1,1])) for n in j['nodes']]
    if an:
        a=[x for x in j['animations'] if x['name'].endswith('|'+an)][0];d=max(g.acc(s['input']).max() for s in a['samplers'])
        for c in a['channels']:
            s=a['samplers'][c['sampler']];T=g.acc(s['input'])[:,0];V=g.acc(s['output']);u=t*d;i=int(np.clip(np.searchsorted(T,u)-1,0,max(0,len(T)-2)));k=min(i+1,len(T)-1);f=0 if T[k]==T[i] else np.clip((u-T[i])/(T[k]-T[i]),0,1);p=V[i];q=V[k]
            if c['target']['path']=='rotation' and p@q<0:q=-q
            v=p*(1-f)+q*f;st[c['target']['node']][c['target']['path']]=v/np.linalg.norm(v) if c['target']['path']=='rotation' else v
    W={}
    def geh(i,P):
        s=st[i];m=np.eye(4);m[:3,:3]=rot(s['rotation'])*np.array(s['scale']);m[:3,3]=s['translation'];W[i]=P@m
        for c in j['nodes'][i].get('children',[]): geh(c,W[i])
    for r in j['scenes'][0]['nodes']: geh(r,np.eye(4))
    return np.stack([W[b]@m for b,m in zip(sk['joints'],ibm)])
P=[];J=[];W=[];F=[];M=[];o=0
for m in j['meshes']:
    for p in m['primitives']:
        a=p['attributes'];v=g.acc(a['POSITION']);n=len(v);P.append(v);J.append(g.acc(a['JOINTS_0']));w=g.acc(a['WEIGHTS_0']).astype(float);W.append(w/w.sum(1,keepdims=True));f=g.acc(p['indices']).reshape(-1,3).astype(int)+o;F.append(f);M.append(np.full(len(f),p['material']));o+=n
P=np.concatenate(P);J=np.concatenate(J).astype(int);W=np.concatenate(W);F=np.concatenate(F);M=np.concatenate(M);nb=len(ibm)
D=np.zeros((len(P),nb));[np.add.at(D,(np.arange(len(P)),J[:,k]),W[:,k]) for k in range(4)]
B=welt();v4=np.c_[P,np.ones(len(P))];X=np.einsum('vb,bij,vj->vi',D,B,v4)[:,:3]*.46    # Meter, y oben
key=np.round(X*4000).astype(int);_,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();X=X[ix];D=D[ix];F=inv[F];gut=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]);F=F[gut];M=M[gut]
print('Maße',X.min(0).round(2),X.max(0).round(2))
lin=np.array([m['pbrMetallicRoughness']['baseColorFactor'][:3] for m in j['materials']]);HAAR,HUF,AU,AW=1,4,6,7
def hexf(h): return np.array([int(h[i:i+2],16)/255 for i in(1,3,5)])
# Mischfarbe je Ecke: Hell/Dunkel gehen weich ineinander über
basis={0:'#6b4530',2:'#4e3224',3:'#32271f',5:'#80583c'}
def glatt(X,F,M,D,mal=1):
    for _ in range(mal):
        n=len(X);E=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1);U,iv,c=np.unique(E,axis=0,return_inverse=True,return_counts=True);iv=iv.ravel()
        opp=np.concatenate([F[:,2],F[:,0],F[:,1]]);S=np.zeros((len(U),3));np.add.at(S,iv,X[opp]);inn=c==2
        EP=(X[U[:,0]]+X[U[:,1]])/2;EP[inn]=.375*(X[U[inn,0]]+X[U[inn,1]])+.125*S[inn]
        nb_=np.zeros((n,3));val=np.zeros(n);np.add.at(nb_,U[:,0],X[U[:,1]]);np.add.at(nb_,U[:,1],X[U[:,0]]);np.add.at(val,U.ravel(),1)
        be=.625-(.375+.25*np.cos(2*np.pi/np.maximum(val,3)))**2;rand=np.zeros(n,bool);rand[U[~inn].ravel()]=True
        be=be*.75;V=X*(1-be)[:,None]+nb_*(be/np.maximum(val,1))[:,None];V[rand]=X[rand]
        m=n+iv.reshape(3,-1).T;D=np.concatenate([D,(D[U[:,0]]+D[U[:,1]])/2]);X=np.concatenate([V,EP])
        F=np.concatenate([np.c_[F[:,0],m[:,0],m[:,2]],np.c_[F[:,1],m[:,1],m[:,0]],np.c_[F[:,2],m[:,2],m[:,1]],m]);M=np.tile(M,4)
    return X,F,M,D
X,F,M,D=glatt(X,F,M,D,1)
netz=trimesh.Trimesh(X,F,process=False);N=netz.vertex_normals.copy()
VC=np.zeros((len(X),3));n_=np.zeros(len(X))
for m,h in basis.items():
    q=F[M==m].ravel();np.add.at(VC,q,hexf(h));np.add.at(n_,q,1)
VC/=np.maximum(n_,1)[:,None]
for _ in range(3):   # Farben verwischen
    s=VC.copy()*2;c=np.full(len(X),2.);E=netz.edges_unique
    ok=(n_[E[:,0]]>0)&(n_[E[:,1]]>0);E=E[ok];np.add.at(s,E[:,0],VC[E[:,1]]);np.add.at(s,E[:,1],VC[E[:,0]]);np.add.at(c,E.ravel(),1);VC=s/c[:,None]
H=X[:,1].max();y=X[:,1]
bein=np.clip((.62-y)/.42,0,1)[:,None]**.8;VC=VC*(1-.78*bein)+hexf('#1d1512')*.78*bein     # schwarze Beine
VC*=(1+.14*np.clip(-N[:,1],0,1)*(y>.6))[:,None];VC*=(1+.05*np.sin(X[:,0]*31+np.sin(X[:,2]*23)*2)*np.sin(X[:,2]*27+y*19))[:,None]
teile=[]
def dazu(X,N,F,C,D): teile.append((np.asarray(X),np.asarray(N),np.asarray(F),np.broadcast_to(C,(len(X),3)).copy(),np.asarray(D)))
def aus(maske,farbe):
    f=F[maske];u,iv=np.unique(f,return_inverse=True);dazu(X[u],N[u],iv.reshape(-1,3),farbe(u),D[u])
aus(np.isin(M,list(basis)),lambda u:VC[u])
def mae(u): s=np.sin(X[u,1]*95+X[u,2]*70+np.sin(X[u,0]*60)*1.5);return hexf('#1c1614')*(1+.5*s)[:,None]
aus(M==HAAR,mae);aus(M==HUF,lambda u:hexf('#39322c'));aus(M==AU,lambda u:hexf('#0a0807'));aus(M==AW,lambda u:hexf('#d8d2c8'))
koerper=trimesh.Trimesh(X,F[np.isin(M,list(basis))],process=False);baum=cKDTree(X)
def schale(ebenen,dick,farbe,saum=None,nur=None):   # schneidet ein Stück Oberfläche aus und hebt es an
    m=trimesh.Trimesh(X,koerper.faces,process=False)
    if nur is not None: m=trimesh.Trimesh(X,koerper.faces[nur(X[koerper.faces].mean(1))],process=False)
    for p,n in ebenen: m=m.slice_plane(p,n,cap=False)
    if not len(m.faces): print('leer');return
    d,i=baum.query(m.vertices,k=4);w=1/(d+1e-5);w/=w.sum(1,keepdims=True);nn=(N[i]*w[...,None]).sum(1);nn/=np.linalg.norm(nn,axis=1,keepdims=True);dd=(D[i]*w[...,None]).sum(1);v=m.vertices;auss=v+nn*dick
    n=len(v);E=np.sort(m.edges,1);u,c=np.unique(E,axis=0,return_counts=True);r=set(map(tuple,u[c==1]));kn=np.array([e for e in m.edges if tuple(sorted(e)) in r])
    f=np.concatenate([m.faces,np.c_[kn[:,1],kn[:,0],kn[:,0]+n],np.c_[kn[:,1],kn[:,0]+n,kn[:,1]+n]]) if len(kn) else m.faces
    C=farbe(v) if callable(farbe) else np.broadcast_to(farbe,(n,3));dazu(np.r_[auss,v],np.r_[nn,nn],f,np.r_[C,C*.6],np.r_[dd,dd])
TEAM=hexf('#2f6fd0')
yy=lambda h,u=0:((0,h,0),(0,1,0))
schwer=X[:,2].mean();vorn=1 if X[X[:,1]>H*.9][:,2].mean()>schwer else -1;print('vorn',vorn,'H',H)
Z=lambda z,r:((0,0,z*vorn),(0,0,r*vorn))
json.dump(1,open('/dev/null','w'))
ru=X[(abs(X[:,0])<.04)&(y>.9)&(np.abs(X[:,2])<1)];print('Ruecken',[(round(z,1),round(float(ru[abs(ru[:,2]-z)<.08][:,1].max()),2)) for z in np.arange(-.9,1,.2) if (abs(ru[:,2]-z)<.08).any()])
exec(open('pferd_zeug.py').read())
V=[];q=0
A=[np.concatenate([t[k] for t in teile]) for k in(0,1,3,4)];Fa=[];
for t in teile: Fa.append(t[2]+q);q+=len(t[0])
Fa=np.concatenate(Fa);X_,N_,C_,D_=A
pickle.dump(dict(X=X_,N=N_,C=C_,D=D_,F=Fa),open('pferd.pkl','wb'));print('Dreiecke',len(Fa))
if __name__=='__main__':
    S=np.diag([.46,.46,.46,1.]);IB=np.linalg.inv(np.einsum('vb,bij->vij',D_,B));raw=np.einsum('vij,vj->vi',IB,np.c_[X_/.46,np.ones(len(X_))])
    out=[]
    for an,t in [('Idle',0),('Idle_2',.5),('Walk',.2),('Gallop',.1),('Gallop',.55),('Eating',.5)]:
        R=np.einsum('vb,bij->vij',D_,welt(an,t));p=np.einsum('vij,vj->vi',R,raw)[:,:3]*.46;NI=np.einsum('vij,vjk->vik',R[:,:3,:3],IB[:,:3,:3]);n=np.einsum('vij,vj->vi',NI,N_);n/=np.linalg.norm(n,axis=1,keepdims=True)
        out.append([p.round(4).ravel().tolist(),n.round(2).ravel().tolist()])
    json.dump(dict(p=out,c=(C_**2.2).round(3).ravel().tolist(),f=Fa.ravel().tolist(),vorn=vorn),open('pferd_probe.json','w'))
