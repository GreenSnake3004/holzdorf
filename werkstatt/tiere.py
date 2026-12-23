# Baut tiere.js: Pferd (mit Sattel), Hirsch, Reh und Wolf mit ihren Bewegungen. Ausgangsmodelle: Quaternius (CC0).
import numpy as np,trimesh,json,pickle,base64,sys
from koerper0 import Glb
from scipy.spatial import cKDTree
import fast_simplification as fs
PFAD='/tmp/claude-0/s/583443291793/scratchpad/modelle/quaternius-showcase/public/glb/animals_pack/'
import contextlib,io
with contextlib.redirect_stdout(io.StringIO()): import pferd as P0
rot,glatt,hexf=P0.rot,P0.glatt,P0.hexf
class Tier:
    def __init__(s,f):
        s.g=Glb(PFAD+f);s.j=s.g.j;s.sk=s.j['skins'][0];s.ibm=s.g.acc(s.sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1);s.fuss=0
    def dauer(s,an):
        a=[x for x in s.j['animations'] if x['name'].endswith('|'+an)][0];return max(s.g.acc(q['input']).max() for q in a['samplers'])
    def welt(s,an=None,t=0):
        P0.g,P0.j,P0.sk,P0.ibm=s.g,s.j,s.sk,s.ibm;return P0.welt(an,t)
    def roh(s):
        j,g=s.j,s.g;P=[];J=[];W=[];F=[];M=[];o=0
        for mi,m in enumerate(j['meshes']):
            for p in m['primitives']:
                a=p['attributes'];v=g.acc(a['POSITION']);n=len(v)
                if 'JOINTS_0' in a: P.append(v);J.append(g.acc(a['JOINTS_0']));w=g.acc(a['WEIGHTS_0']).astype(float)
                else:   # Geweih: hängt fest an einem Knochen
                    kn=[i for i,x in enumerate(j['nodes']) if x.get('mesh')==mi][0];L=np.eye(4);c=kn
                    while c not in s.sk['joints']:
                        x=j['nodes'][c];q=np.eye(4);q[:3,:3]=rot(x.get('rotation',[0,0,0,1]))*np.array(x.get('scale',[1,1,1]));q[:3,3]=x.get('translation',[0,0,0]);L=q@L;c=[i for i,y in enumerate(j['nodes']) if c in y.get('children',[])][0]
                    b=s.sk['joints'].index(c);L=np.linalg.inv(s.ibm[b])@L;P.append((np.c_[v,np.ones(n)]@L.T)[:,:3]);J.append(np.tile([b,0,0,0],(n,1)));w=np.tile([1.,0,0,0],(n,1))
                W.append(w/w.sum(1,keepdims=True));F.append(g.acc(p['indices']).reshape(-1,3).astype(int)+o);M.append(np.full(len(F[-1]),p['material']));o+=n
        P,J,W,F,M=map(np.concatenate,(P,J,W,F,M));D=np.zeros((len(P),len(s.ibm)));[np.add.at(D,(np.arange(len(P)),J[:,k].astype(int)),W[:,k]) for k in range(4)]
        X=np.einsum('vb,bij,vj->vi',D,s.welt(),np.c_[P,np.ones(len(P))])[:,:3]
        gr=np.ptp(X,0).max();_,ix,inv=np.unique(np.round(X/gr*9000).astype(int),axis=0,return_index=True,return_inverse=True);inv=inv.ravel();X=X[ix];D=D[ix];F=inv[F];gut=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]);return X,F[gut],M[gut],D
def packe(X,N,C,D,F,ziel):   # vereinfachen, je Ecke die drei stärksten Knochen
    if ziel and len(F)>ziel:
        v,f=fs.simplify(X.astype('f4'),F.astype('i4'),target_count=ziel,agg=5);m=trimesh.Trimesh(v,f,process=False)
        d,i=cKDTree(X).query(v,k=2);n=m.vertex_normals.copy();nn=N[i[:,0]];X,F,C,D=v,f,C[i[:,0]],D[i[:,0]];n[(n*nn).sum(1)<0]*=-1;N=n
    J=np.argsort(-D,1)[:,:3];W=np.take_along_axis(D,J,1);W/=W.sum(1,keepdims=True);return X,N,C,J,W,F
def exportiere(name,t,stufen,clips,mass):
    B=t.welt();roh=[];off=0
    def leg(a):
        nonlocal off;b=a.tobytes();b+=b'\0'*(-len(b)%4);o=off;roh.append(b);off+=len(b);return o
    S=np.eye(4)*mass;S[3,3]=1;rows=[];cl={}
    # Zurück in die Bindehaltung des Modells, dann auf handliche Zahlen verkleinert
    neu=[]
    for X,N,C,Ar,J,W,F in stufen:
        L=np.einsum('vk,vkij->vij',W,np.einsum('ij,bjk->bik',S,B)[J]);I=np.linalg.inv(L);X=np.einsum('vij,vj->vi',I,np.c_[X,np.ones(len(X))])[:,:3];N=np.einsum('vij,vi->vj',L[:,:3,:3],N);N=np.nan_to_num(N/np.maximum(1e-9,np.linalg.norm(N,axis=1,keepdims=True)));neu.append((X,N,C,Ar,J,W,F))
    lo=np.min([x[0].min(0) for x in neu],0);hi=np.max([x[0].max(0) for x in neu],0);mi=(lo+hi)/2;k=(hi-lo).max()/2/2;K=np.eye(4)*k;K[3,3]=1;K[:3,3]=mi;stufen=[((x[0]-mi)/k,)+x[1:] for x in neu]
    for n,(an,fps) in clips.items():
        d=t.dauer(an);z=max(2,int(round(d*fps)));cl[n]=[len(rows),z,round(float(d),3)]
        for i in range(z+1): rows.append(np.einsum('ij,bjk,kl->bil',S,t.welt(an,i/z),K)[:,:3,:])
    A=np.stack(rows).astype('f2');meta={'knochen':len(B),'bilder':len(rows),'posen':leg(A),'clips':cl,'netze':{name:[]}}
    for X,N,C,Ar,J,W,F in stufen:
        assert abs(X).max()<2.18,(name,abs(X).max());w8=np.round(W*255);w8[:,0]=255-w8[:,1]-w8[:,2];q=np.zeros(len(X))
        meta['netze'][name].append([len(X),len(F)*3,leg(np.round(np.c_[X,q]*15000).astype('i2')),leg(np.c_[np.round(np.clip(N,-1,1)*127),Ar].astype('i1')),leg(np.round(np.clip(np.c_[C,q],0,1)*255).astype('u1')),leg(np.c_[J,q].astype('u1')),leg(np.c_[w8,q].astype('u1')),leg(F.astype('u2'))])
    b=b''.join(roh);meta['daten']=base64.b64encode(b).decode();print(name,len(b)//1024,'KB',[len(s[6]) for s in stufen],len(rows),'Bilder');return meta
BASIS={'ruhe':('Idle',8),'friss':('Eating',9),'geh':('Walk',16),'lauf':('Gallop',22),'tod':('Death',14)}
aus={}
# Pferd: fertig verschönert aus pferd.py
z=pickle.load(open('pferd.pkl','rb'));t=Tier('Horse.glb');team=np.abs(z['C']-hexf('#2f6fd0')).max(1)<.02;teamd=np.abs(z['C']-hexf('#2f6fd0')*.6).max(1)<.02
C=z['C'].copy();C[team]=1;C[teamd]=.6
st=[]
for ziel in(9000,2000):
    X,N,c,J,W,F=packe(z['X'],z['N'],np.c_[C,team|teamd],z['D'],z['F'],ziel);st.append((X,N,c[:,:3],np.where(c[:,3]>.5,1,6),J,W,F))
aus['pferd']=exportiere('pferd',t,st,{**BASIS,'tritt':('Attack_Kick',18)},.46)
def wild(name,datei,hoehe,farbe,extra):
    t=Tier(datei);X,F,M,D=t.roh();mass=hoehe/np.ptp(X[:,1]);X=X*mass
    mats=[m['name'] for m in t.j['materials']];lin=np.array([m['pbrMetallicRoughness']['baseColorFactor'][:3] for m in t.j['materials']]);srgb=lin**(1/2.2);print(name,X.min(0).round(2),X.max(0).round(2),[(i,m,(M==i).sum(),srgb[i].round(2).tolist()) for i,m in enumerate(mats)])
    st=[]
    for ziel in(6500,1500):
        X2,F2,M2,D2=glatt(X,F,M,D,1);N=trimesh.Trimesh(X2,F2,process=False).vertex_normals.copy();VC=np.zeros((len(X2),3));n=np.zeros(len(X2))
        for m in range(len(mats)): q=F2[M2==m].ravel();np.add.at(VC,q,np.array(farbe.get(mats[m],srgb[m])));np.add.at(n,q,1)
        VC/=np.maximum(n,1)[:,None];VC*=(1+.07*np.sin(X2[:,0]*37+np.sin(X2[:,2]*29)*2)*np.sin(X2[:,2]*33+X2[:,1]*21))[:,None]
        X3,N3,C3,J3,W3,F3=packe(X2,N,VC,D2,F2,ziel);st.append((X3,N3,C3,np.full(len(X3),5),J3,W3,F3))
    aus[name]=exportiere(name,t,st,{**BASIS,**extra},mass)
wild('hirsch','Stag.glb',1.75,{},{})
wild('reh','Deer.glb',1.25,{},{})
wild('wolf','Wolf.glb',.95,{},{'biss':('Attack',18)})
s='// Tiere für Holzdorf: Formen und Bewegungen von Quaternius (CC0, frei nutzbar), überarbeitet.\nwindow.TIERE = '+json.dumps(aus,separators=(',',':'))+';\n'
open('../umbau2/tiere.js','w').write(s);print(len(s)//1024,'KB')
