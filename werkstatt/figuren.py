# Baut aus Körper + Bewegungen die Spielfiguren: glatte Haut, Kleidung in Schichten, zwei Feinheiten
import sys,json,base64,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/583443291793/scratchpad/umbau')
from koerper0 import Glb,M
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
import fast_simplification as fs, trimesh
from multiprocessing import Pool
U=Glb(M+'universal-animation-library/Unreal-Godot/UAL1.glb');V=Glb(M+'universal-animation-library-2/Unreal-Godot/UAL2.glb');F=Glb(M+'universal-animation-library-2/Female Mannequin/Unreal-Godot/Mannequin_F.glb')
KN='pelvis spine_01 spine_02 spine_03 neck_01 Head clavicle_l upperarm_l lowerarm_l hand_l clavicle_r upperarm_r lowerarm_r hand_r thigh_l calf_l foot_l ball_l thigh_r calf_r foot_r ball_r'.split()
KI={k:i for i,k in enumerate(KN)}
def rot(q):
    x,y,z,w=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def lokal(g):
    return {n['name']:[np.array(n.get('translation',[0,0,0]),float),np.array(n.get('rotation',[0,0,0,1]),float),np.array(n.get('scale',[1,1,1]),float)] for n in g.j['nodes'] if 'name' in n}
def eltern(g):
    e={}
    for n in g.j['nodes']:
        for c in n.get('children',[]): e[g.j['nodes'][c].get('name')]=n.get('name')
    return e
def welt(L,E):
    W={}
    def w(n):
        if n is None: return np.eye(4)
        if n not in W:
            t,q,s=L[n];m=np.eye(4);m[:3,:3]=rot(q/np.linalg.norm(q))*s;m[:3,3]=t;W[n]=w(E.get(n))@m
        return W[n]
    for n in L: w(n)
    return W
CL={a['name']:(g,a) for g in(V,U) for a in g.j['animations']}
def stand(name,t,weiblich=False):   # Lage aller Knochen zur Zeit t
    g,a=CL[name];L=lokal(F if weiblich else U)
    for c in a['channels']:
        s=a['samplers'][c['sampler']];n=g.names[c['target']['node']];p=c['target']['path']
        if n not in L or p=='scale' or (weiblich and p=='translation' and n not in('root','pelvis')): continue
        ti=g.acc(s['input'])[:,0];v=g.acc(s['output']);i=min(max(np.searchsorted(ti,t)-1,0),len(ti)-1);j=min(i+1,len(ti)-1);f=0 if i==j else np.clip((t-ti[i])/(ti[j]-ti[i]),0,1)
        x,y=v[i].astype(float),v[j].astype(float)
        if p=='rotation' and x@y<0: y=-y
        L[n][0 if p=='translation' else 1]=x*(1-f)+y*f
    return L
class Koerper:
    def __init__(s,w):
        g=F if w else U;s.w=w;s.g=g;sk=g.j['skins'][0];s.jn=[g.names[i] for i in sk['joints']];s.ibm={n:m.reshape(4,4).T.astype(float) for n,m in zip(s.jn,g.acc(sk['inverseBindMatrices']))};s.E=eltern(g)
        P,J,W,T=[],[],[],[];o=0
        for p in g.j['meshes'][0]['primitives']:
            a=p['attributes'];P.append(g.acc(a['POSITION']));J.append(g.acc(a['JOINTS_0']));w0=g.acc(a['WEIGHTS_0']).astype(float);W.append(w0/w0.sum(1,keepdims=True));T.append(g.acc(p['indices']).reshape(-1,3).astype(int)+o);o+=len(P[-1])
        s.p=np.concatenate(P).astype(float);s.j=np.concatenate(J).astype(int);s.gw=np.concatenate(W);s.t=np.concatenate(T)
        # Fäuste: Finger einrollen, dann alle Finger zur Hand zählen
        L=lokal(g);bind={n:np.linalg.inv(m) for n,m in s.ibm.items()};A=stand('Sword_Idle',0,w);fin=[n for n in s.jn if any(k in n for k in('index','middle','ring','pinky','thumb'))]
        W2=dict(bind)
        for n in fin:
            q=A[n][1]
            if n.endswith('_l'): q=stand('Punch_Jab',0,w)[n][1] if False else A[n[:-1]+'r'][1]
            m=np.eye(4);m[:3,:3]=rot(q/np.linalg.norm(q));m[:3,3]=L[n][0];W2[n]=W2[s.E[n]]@m
        S=np.stack([W2[n]@s.ibm[n] for n in s.jn]);h=np.c_[s.p,np.ones(len(s.p))]
        s.p=np.einsum('vk,vkab,vb->va',s.gw,S[s.j],h)[:,:3]
        m=[KI['hand_'+n[-1]] if n in fin else KI.get(n, KI['ball_'+n[-1]] if 'ball' in n else KI['pelvis']) for n in s.jn]
        G=np.zeros((len(s.p),len(KN)));
        for k in range(4): np.add.at(G,(np.arange(len(s.p)),np.array(m)[s.j[:,k]]),s.gw[:,k])
        s.G=G;s.baum=cKDTree(s.p);s.gitter()
    def gitter(s):
        s.h=h=.0075;s.o=np.array([-.93,-.03,-.27]);s.n=np.array([249,268,84])
        a,b,c=(s.p[s.t[:,i]] for i in range(3));pts=[]
        k=14
        for i in range(k+1):
            for j in range(k+1-i): pts.append(a*(i/k)+b*(j/k)+c*(1-i/k-j/k))
        q=np.round((np.concatenate(pts)-s.o)/h).astype(int);v=np.zeros(s.n,bool);q=q[((q>=0)&(q<s.n)).all(1)];v[tuple(q.T)]=1
        v=np.pad(v,6);v=nd.binary_closing(v,iterations=4);v=nd.binary_fill_holes(v)
        for ax in range(3):
            for i in range(v.shape[ax]):
                sl=[slice(None)]*3;sl[ax]=i;v[tuple(sl)]=nd.binary_fill_holes(v[tuple(sl)])
        v=nd.binary_erosion(v,iterations=1);v=v[6:-6,6:-6,6:-6]
        s.sdf=((nd.distance_transform_edt(~v)-nd.distance_transform_edt(v))*h).astype('f4')
        g=[(np.arange(s.n[i])*h+s.o[i]).astype('f4') for i in range(3)];s.X,s.Y,s.Z=np.meshgrid(*g,indexing='ij')
KOE={}
def koe(w):
    if w not in KOE: KOE[w]=Koerper(w)
    return KOE[w]
gl=lambda a,s:nd.gaussian_filter(a,s)
def glattmax(a,b,k=.012): h=np.clip(.5-.5*(b-a)/k,0,1);return b*(1-h)+a*h+k*h*(1-h)
def glattmin(a,b,k=.02): return -glattmax(-a,-b,k)
MATT,TEAM,HAAR,HAUT,KETTE,FELL,LEDER,METALL,STOFF,HOSE=range(10)
def vorne(k,f,x,y):   # vorderste Stelle der Oberfläche an diesem Punkt
    i=int(round((x-k.o[0])/k.h));j=int(round((y-k.o[1])/k.h));l=f[i,j];q=np.where(l<0)[0].max();return k.o[2]+k.h*(q+l[q]/(l[q]-l[q+1]))
def schichten(k,o):   # Liste (Name, Feld, Farbe, Art, Anteil Dreiecke)
    X,Y,Z,S=k.X,k.Y,k.Z,k.sdf;ax=np.abs(X);L=[];w=k.w
    s1=gl(S,1.1);s3=gl(S,3.5);an=np.arctan2(Z,X)
    # Gesicht: Nase, Ohren, Brauenwulst, Kinn
    def ei(x,y,z,a,b,c): return (np.sqrt(((X-x)/a)**2+((Y-y)/b)**2+((Z-z)/c)**2)-1)*min(a,b,c)
    haut=s1.copy();gz=o['gz']=vorne(k,s1,0,1.665)+.004
    haut=glattmin(haut,ei(0,1.648,gz+.004,.0125,.02,.019),.012);haut=glattmin(haut,ei(0,1.663,gz-.004,.009,.03,.012),.01);haut=glattmin(haut,ei(0,1.607,gz-.012,.026,.008,.013),.01);haut=glattmin(haut,ei(0,1.69,gz-.014,.05,.009,.013),.012)
    for q in(-1,1): haut=glattmin(haut,ei(q*.079,1.655,.0,.012,.029,.018),.008);haut=glattmax(haut,-ei(q*.031,1.667,gz+.012,.017,.010,.016),.008)
    o['_z']={p:vorne(k,haut,p[0],p[1]) for p in((.031,1.666),(.032,1.69),(0,1.607))}
    L.append(('kopf',np.maximum(haut,1.545-Y),o['haut'],HAUT,14));L.append(('haut',np.maximum(haut,Y-1.552),o['haut'],HAUT,1.2))
    nk=1.505-(0 if not w else .01)
    st=o.get('stiefel');sh=o.get('schaft',.36)
    if st: L.append(('stiefel',np.maximum(gl(S,2)-.012-.006*(Y>sh-.03),Y-sh),st,LEDER,.8))
    if o.get('hose'): L.append(('hose',np.maximum.reduce([gl(S,2.2)-.014-.004*np.sin(Y*60+X*30),Y-1.0,(sh-.06)-Y]),o['hose'],HOSE,.7))
    # Obergewand mit Rock
    lang=o['saum'];ae=o['aermel'];dick=o.get('dick',.017);arm=np.maximum(gl(S,2.4)-dick-.012*np.clip((ax-.2)/(ae-.2+1e-6),0,1.2)-.004*np.sin(ax*110+Y*30),.14-ax)
    rumpf=np.maximum(s3-dick,ax-.24)
    v=np.clip((1.06-Y)/(1.06-lang),0,1.2);fal=1+.075*v*np.sin(an*o.get('falten',7)+.6)+.03*v*np.sin(an*13+2);rx=(.150 if w else .162)+o.get('weit',.08)*v;rz=(.118 if w else .130)+(o.get('weit',.08)+.008)*v
    rock=(np.sqrt((X/(rx*fal))**2+((Z-.004)/(rz*fal))**2)-1)*.17;saum=lang+(o.get('zotte',0)*(np.abs(np.modf(an*2.2+9)[0])*1-.5)+.006*np.sin(an*7))
    rock=np.maximum.reduce([rock,Y-1.09,saum-Y])
    aermelende=np.maximum(arm,ax-ae) if ae>.2 else np.full_like(S,1)
    oben=glattmin(np.maximum(rumpf,.95-Y),aermelende,.02);aus=nk+.02*np.clip(ax/.1,0,1)+3*np.clip(ax-.088,0,1)-.10*np.clip(Z/.12,0,1)*(1-np.clip(ax/.07,0,1))
    if o.get('traeger'): aus=np.where(X<.0,1.62-.0*X,1.33-.9*X);oben=np.maximum(oben,Y-(1.47+X*-1.0+.02*np.sin(X*70)))
    kleid=np.maximum(glattmin(oben,rock,.03),Y-aus) if not o.get('traeger') else glattmin(oben,rock,.03)
    kleid=gl(kleid,.8);L.append(('kleid',kleid,o['kleid'],o.get('kleidart',TEAM),2.0))
    if o.get('borte'): L.append(('borte',np.maximum.reduce([kleid-.005,np.minimum(np.abs(Y-saum-.022)-.016,np.abs(ax-ae+.022)-.014 if ae>.2 else 9)]),o['borte'][0],o['borte'][1],.5))
    if o.get('unter'): L.append(('unter',np.maximum.reduce([gl(S,2)-.012,.24-ax,ax-.70]),o['unter'],STOFF,.5))
    if o.get('guertel',1): L.append(('guertel',np.maximum(kleid-.009,np.abs(Y-1.045-.012*np.sin(an))-.021),o.get('guertelf','#3a2718'),LEDER,.35))
    if o.get('schiene'): L.append(('schiene',np.maximum.reduce([gl(S,1.5)-.017,.50-ax,ax-.675]),o['schiene'][0],o['schiene'][1],.35))
    if o.get('armband'): L.append(('armband',np.maximum(gl(S,1.5)-.012,np.abs(ax-.36)-.016),'#ffffff',TEAM,.2))
    if o.get('panzer'): L.append(('panzer',np.maximum.reduce([s3-dick-.017,ax-.205,Y-(1.475+.03*np.clip(ax/.1,0,1)-.09*np.clip(Z/.12,0,1)*(1-np.clip(ax/.08,0,1))),.985+.015*np.sin(an*9)-Y]),o['panzer'][0],o['panzer'][1],1.0));kl2=L[-1][1]
    if o.get('schulter'): L.append(('schulter',np.maximum.reduce([gl(S,2)-dick-.026,.165-ax,ax-.30,1.40-Y]),o['schulter'][0],o['schulter'][1],.5))
    if o.get('latz'):
        b=np.minimum(kleid,L[-1][1] if o.get('panzer') else 9);L.append(('latz',gl(np.maximum.reduce([b-.012,ax-.105,Y-1.40,o['latz'][2]-Y,-(np.abs(Z)-.06)]),.6),o['latz'][0],o['latz'][1],.6))
    if o.get('schuerze'): L.append(('schuerze',np.maximum.reduce([kleid-.011,np.abs(an-1.5708)-.62,Y-1.06,saum+.13-Y]),o['schuerze'],STOFF,.6))
    if o.get('schaerpe'): L.append(('schaerpe',np.maximum(np.minimum(kleid,rumpf+.004)-.011,np.abs((Y-1.24)*.82-X*.75*-1)-.026)*1.0,'#ffffff',TEAM,.5));L[-1]=(L[-1][0],np.maximum.reduce([L[-1][1],Y-1.47,1.05-Y]),*L[-1][2:])
    # Kopf: Haar, Bart, Tuch
    no=.006*np.sin(X*95+Y*40)*np.sin(Z*80+Y*30)
    if o.get('haar'):
        vorn=np.maximum(Z-(gz-.052)+0*Y,1.727-Y);h=np.maximum(gl(S,1.6)-.017-no,np.minimum(Z-(gz-.055)-np.clip(Y-1.70,0,.1)*1.2*2,9));h=np.maximum(h,(1.555 if o['haar']=='kurz' else 1.40)-Y);h=np.maximum(h,-ei(.082,1.65,.005,.022,.035,.022)*1);h=np.maximum(h,-ei(-.082,1.65,.005,.022,.035,.022))
        if o['haar']=='kurz': h=np.maximum(h,(1.70-Y)*.8+(Z+.035)*1.0*0-0*X-(.09)*np.clip((.03-Z)/.08,0,1.6))
        if o['haar']!='kurz':
            z=ei(0,1.52,-.075,.085,.17,.045)-no;h=glattmin(h,z,.03)
        if o['haar']=='wild': h=np.minimum(h,ei(0,1.71,-.02,.108,.115,.115)-no*1.6+np.maximum(0,(Z-.03))*1.2+np.maximum(0,1.62-Y)*.5)
        h=np.maximum(h,ax-.135);h=np.maximum(h,np.where(Y<1.6,Z-.02,-9));h=np.maximum(h,(1.712-Y)-np.clip(gz-.03-Z,0,1)*2.2)
        if o.get('kappe') or o.get('strohhut'): h=np.maximum(h,Y-1.722)
        L.append(('haar',gl(h,.7),'#ffffff',HAAR,.9))
    if o.get('bart'):
        l=o['bart'];b=np.minimum(gl(S,1.2)-.012,ei(0,1.575-l*.4,gz-.035,.05,.03+l,.035))-no;b=np.maximum.reduce([b,Y-1.632+0*X-np.clip(ax-.035,0,.04)*1.0,.0-Z+.012,ax-.082,1.515-l-Y]);b=np.maximum(b,-ei(0,1.609,gz-.0,.022,.007,.02));L.append(('bart',gl(b,.6),'#ffffff',HAAR,.5))
    if o.get('band'): L.append(('band',np.maximum(np.minimum(gl(S,1.4),h if o.get('haar') else 9)-.006,np.abs(Y-1.725+.12*(Z-0)*0)-.013),'#ffffff',TEAM,.3))
    if o.get('tuch'):
        b=np.maximum(gl(S,2.4)-.027,-ei(0,1.645,gz+.02,.068,.088,.095));b=np.maximum(b,1.47-Y);kr=np.maximum.reduce([s3-dick-.022-.02*np.clip((1.5-Y)/.12,0,1),1.375+.018*np.sin(an*5)-Y,ax-.255,Y-1.56]);L.append(('tuch',gl(glattmin(b,kr,.03),.8),*o['tuch'],1.0))
    if o.get('kopftuch'):
        b=np.maximum(np.minimum(gl(S,2)-.026,ei(0,1.52,-.08,.10,.17,.045)),np.maximum(Z-(gz-.045)-np.clip(Y-1.70,0,.1)*1.4,1.38-Y));b=np.maximum(b,ax-.125);L.append(('kopftuch',gl(b,.8),*o['kopftuch'],.8))
    if o.get('haube'):   # Kettenhaube
        b=np.maximum(gl(S,2.2)-.02,-ei(0,1.655,gz+.02,.058,.072,.09));kr=np.maximum.reduce([s3-dick-.02,1.40-Y,ax-.21,Y-1.56]);L.append(('haube',gl(np.maximum(glattmin(b,kr,.03),1.39-Y),.7),*o['haube'],.8))
    return L
def starr(k,o):   # feste Teile: (Netz, Farbe, Art, Knochen)
    T=[];gz=o['gz']
    def add(m,f,a,kn,pos=(0,0,0),r=(0,0,0),s=(1,1,1)):
        m=m.copy();m.apply_scale(s);m.apply_transform(trimesh.transformations.euler_matrix(*r,'sxyz'));m.apply_translation(pos);T.append((m,f,a,kn))
    kug=lambda r,n=1:trimesh.creation.icosphere(n,r);rohr=lambda r,h,n=10:trimesh.creation.cylinder(r,h,sections=n);kiste=lambda *g:trimesh.creation.box(g)
    ze,zb,zm=o['_z'].values()
    for q in(-1,1):
        add(kug(.0118,1),'#f1ebe0',MATT,'Head',(q*.031,1.666,ze-.0045),s=(1.25,.78,.7));add(kug(.0062,0),'#33251b',MATT,'Head',(q*.031,1.666,ze+.0032),s=(1.05,1.05,.5));add(kiste(.036,.0075,.012),'#ffffff',HAAR,'Head',(q*.032,1.688,zb+.002),(0,0,q*.05))
    add(kiste(.036,.0045,.007),'#8f4f40',MATT,'Head',(0,1.607,zm+.0005))
    if o.get('strohhut'):
        pr=np.array([[0,.115],[.05,.112],[.078,.09],[.09,.02],[.10,.008],[.2,-.012],[.2,-.018],[.09,0],[0,0]]);m=trimesh.creation.revolve(pr,sections=20);add(m,'#c9a556',MATT,'Head',(0,1.738,-.008),(-1.5708-.08,0,0),(1,1.08,1));add(trimesh.creation.revolve(np.array([[.0905,.012],[.0935,.012],[.0905,.034],[.088,.034],[.0905,.012]]),sections=20),'#ffffff',TEAM,'Head',(0,1.738,-.008),(-1.5708-.08,0,0),(1.02,1.1,1))
    if o.get('kappe'):
        f,a=o['kappe'];m=trimesh.creation.revolve(np.array([[0,.125],[.05,.116],[.09,.078],[.104,.03],[.106,0],[.098,0],[.09,.03],[0,.1]]),sections=20);add(m,f,a,'Head',(0,1.708,-.004),(-1.5708,0,0),(.95,1.17,1.03));r2='#4a2f1a' if a==LEDER else '#666e76';add(trimesh.creation.revolve(np.array([[.104,-.004],[.112,-.004],[.112,.02],[.104,.02],[.104,-.004]]),sections=20),r2,a,'Head',(0,1.708,-.004),(-1.5708,0,0),(.95,1.17,1.03));add(kiste(.014,.012,.20),r2,a,'Head',(0,1.832,-.004),s=(1,1,.6))
        if a==METALL: add(kiste(.016,.075,.01),r2,a,'Head',(0,1.672,gz+.016),(.1,0,0))
        else:
            for q in(-1,1): add(kiste(.01,.075,.05),f,a,'Head',(q*.088,1.665,.0),(0,0,q*-.12))
    if o.get('topfhelm'):
        add(trimesh.creation.revolve(np.array([[0,.16],[.07,.15],[.105,.10],[.112,-.11],[.103,-.12],[.09,-.1],[.09,.1],[0,.14]]),sections=18),'#8b939a',METALL,'Head',(0,1.69,.0),(-1.5708,0,0),(.92,1.1,1));add(kiste(.15,.012,.02),'#1c1a18',MATT,'Head',(0,1.672,gz+.013));add(kiste(.016,.2,.02),'#c9a24a',METALL,'Head',(0,1.68,gz+.015));add(kiste(.17,.014,.02),'#c9a24a',METALL,'Head',(0,1.692,gz+.013));
        for i in range(5): add(kug(.03,1),'#ffffff',TEAM,'Head',(0,1.86+.012*np.sin(i),-.02-i*.034),s=(.6,1.3,1.1))
    if o.get('kette'):
        for i in range(7): x=(i-3)*.027;add(trimesh.creation.cone(.007,.032,sections=5),'#f0e8d2',MATT,'spine_03',(x,1.415+abs(i-3)*.012,gz+.004-abs(i-3)*.007),(1.5708+.2,0,0))
    if o.get('schnalle',1): add(kiste(.034,.034,.012),'#c9a24a',METALL,'pelvis',(0,1.048,o.get('bauch',.158)))
    if o.get('beutel'): add(kug(.045,1),'#6b4a2c',LEDER,'pelvis',(.15,.985,.06),s=(.7,1.1,.9))
    if o.get('koecher'): 
        add(rohr(.042,.42),'#5b3d24',LEDER,'spine_03',(-.04,1.29,-.185),(1.5708,0,0),(1,1,1));T[-1][0].apply_transform(trimesh.transformations.rotation_matrix(.42,[0,0,1],[-.04,1.29,-.185]))
        for i in range(5): add(kiste(.006,.12,.03),'#efe9da',MATT,'spine_03',(-.155+i*.017,1.54+i*.006,-.185+(i%2)*.02),(0,0,.42))
    return T
H1,H2='#d8a27c','#cc9670'
OUT={
 'mann_ur':dict(w=0,gz=.108,haut=H2,kleid='#b98c63',kleidart=FELL,saum=.66,zotte=.07,aermel=0,traeger=1,weit=.06,stiefel='#7d5a3a',schaft=.24,armband=1,schaerpe=1,haar='wild',bart=.04,schiene=('#a67a52',FELL),kette=1,schnalle=0),
 'frau_ur':dict(w=1,gz=.105,haut=H1,kleid='#c49a70',kleidart=FELL,saum=.52,zotte=.06,aermel=0,traeger=1,weit=.07,stiefel='#7d5a3a',schaft=.22,armband=1,band=1,schaerpe=1,haar='lang',schnalle=0,kette=1),
 'keule':dict(w=0,gz=.108,haut=H2,kleid='#8f6a48',kleidart=FELL,saum=.64,zotte=.08,aermel=0,traeger=1,dick=.026,weit=.07,stiefel='#5f452e',schaft=.32,armband=1,schaerpe=1,band=1,haar='wild',bart=.05,schiene=('#7a5a3c',FELL),kette=1,schulter=('#6f5238',FELL),schnalle=0),
 'speer':dict(w=0,gz=.108,haut=H1,kleid='#c7a071',kleidart=FELL,saum=.70,zotte=.05,aermel=0,traeger=1,weit=.05,stiefel='#7d5a3a',schaft=.2,armband=1,schaerpe=1,band=1,haar='lang',schiene=('#a67a52',LEDER),kette=1,schnalle=0),
 'mann':dict(w=0,gz=.108,haut=H1,kleid='#ffffff',saum=.70,aermel=.36,unter='#d9c9a6',stiefel='#4a3222',hose='#ffffff',haar='kurz',bart=0,weit=.07,borte=('#e2d3ab',STOFF),beutel=1),
 'mann_bart':dict(w=0,gz=.108,haut=H2,kleid='#ffffff',saum=.70,aermel=.36,unter='#d9c9a6',stiefel='#4a3222',hose='#ffffff',haar='kurz',bart=.03,weit=.07,borte=('#e2d3ab',STOFF),beutel=1),
 'mann_hut':dict(w=0,gz=.108,haut=H1,kleid='#ffffff',saum=.72,aermel=.42,unter='#cbb78f',stiefel='#4a3222',hose='#ffffff',haar='kurz',strohhut=1,weit=.07,borte=('#e2d3ab',STOFF),beutel=1),
 'frau':dict(w=1,gz=.105,haut=H1,kleid='#ffffff',saum=.24,aermel=.40,unter='#e6dabd',stiefel='#4a3222',schaft=.2,weit=.13,falten=9,schuerze='#e6dcc3',haar='lang',borte=('#e2d3ab',STOFF),schnalle=0),
 'frau_tuch':dict(w=1,gz=.105,haut=H1,kleid='#ffffff',saum=.24,aermel=.34,unter='#e6dabd',stiefel='#4a3222',schaft=.2,weit=.13,falten=9,schuerze='#d9c9a6',haar='',kopftuch=('#e9e0cc',STOFF),schnalle=0),
 'krieger':dict(w=0,gz=.108,haut=H1,kleid='#ffffff',saum=.68,aermel=.38,unter='#b7a585',stiefel='#3f2c1e',hose='#ffffff',haar='kurz',bart=.03,weit=.07,panzer=('#7a5232',LEDER),schulter=('#6b4427',LEDER),schiene=('#5b3d24',LEDER),kappe=('#7a5232',LEDER),bauch=.172),
 'bogner':dict(w=0,gz=.108,haut=H1,kleid='#7d8a52',kleidart=STOFF,saum=.70,aermel=.38,unter='#c9b88f',stiefel='#4a3222',hose='#ffffff',weit=.07,schiene=('#5b3d24',LEDER),tuch=('#ffffff',TEAM),borte=('#ffffff',TEAM),koecher=1),
 'schwert':dict(w=0,gz=.108,haut=H1,kleid='#747c84',kleidart=KETTE,saum=.60,aermel=.60,stiefel='#33261c',hose='#ffffff',weit=.07,haube=('#666e76',KETTE),latz=('#ffffff',TEAM,.52),schiene=('#5b3d24',LEDER),kappe=('#7f878e',METALL),bauch=.178),
 'ritter':dict(w=0,gz=.108,haut=H1,kleid='#747c84',kleidart=KETTE,saum=.62,aermel=.62,stiefel='#757c83',schaft=.46,hose='#666e76',weit=.07,haube=('#666e76',KETTE),panzer=('#858d94',METALL),schulter=('#8b939a',METALL),schiene=('#7f878e',METALL),latz=('#ffffff',TEAM,.5),topfhelm=1,bauch=.19),
 'langbogner':dict(w=0,gz=.108,haut=H1,kleid='#ffffff',saum=.66,aermel=.38,unter='#8d8263',stiefel='#33261c',hose='#ffffff',weit=.07,panzer=('#6b4a2e',LEDER),schiene=('#4a2f1a',LEDER),tuch=('#59663c',STOFF),koecher=1,bauch=.172),
}
def farbe(h): c=np.array([int(h[i:i+2],16) for i in(1,3,5)])/255;return c
def proben(k,f,p): return nd.map_coordinates(f,((p-k.o)/k.h).T,order=1,mode='nearest')
def gewichte(k,p,name,o):
    d,i=k.baum.query(p,k=8);w=1/(d+.004)**2;w/=w.sum(1,keepdims=True);G=np.einsum('vk,vkb->vb',w,k.G[i])
    if name in('kleid','schuerze','latz','borte','guertel'):
        y,x=p[:,1],p[:,0];r=np.clip((1.02-y)/.12,0,1)*(np.abs(x)<.35)
        R=np.zeros_like(G);s=np.clip(.5+x*3.6,0,1);bein=np.clip((1.02-y)/.30,0,1)*.80;wade=np.clip((.55-y)/.35,0,1)*.45
        R[:,KI['pelvis']]=1-bein
        for q,z in(('l',s),('r',1-s)): R[:,KI['thigh_'+q]]=bein*z*(1-wade);R[:,KI['calf_'+q]]=bein*z*wade
        G=G*(1-r[:,None])+R*r[:,None]
    if name in('haar','bart','band','kopftuch','kopf'): h=np.clip((p[:,1]-1.44)/.08,0,1)[:,None];K=np.zeros_like(G);K[:,KI['Head']]=1;G=G*(1-h)+K*h
    j=np.argsort(-G,1)[:,:3];g=np.take_along_axis(G,j,1);g/=g.sum(1,keepdims=True);return j,g
def schweisse(v,t):
    _,i,inv=np.unique(np.round(v/.0025).astype(int),axis=0,return_index=True,return_inverse=True);t=inv.reshape(-1)[t];return v[i],t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]
def baue(name):
    o=OUT[name];k=koe(o['w']);L=schichten(k,o);alle=np.minimum.reduce([f for _,f,*_ in L]);voll=nd.gaussian_filter((alle<0).astype('f4'),5)
    netze=[]
    for n,(nm,f,fa,art,anteil) in enumerate(L):
        f=np.pad(f,1,constant_values=1.)
        if f.min()>=0: print(name,nm,'leer');continue
        v,t,_,_=marching_cubes(f,0,spacing=(k.h,)*3);v,t=schweisse(v+k.o-k.h,t)
        andere=np.minimum.reduce([g for q,(_,g,*_) in enumerate(L) if q!=n]);b=proben(k,andere,v)<-.0065
        t=t[~b[t].all(1)]
        if len(t)<20: print(name,nm,'verdeckt');continue
        m=trimesh.Trimesh(v,t[:,::1],process=True);trimesh.smoothing.filter_taubin(m,iterations=8);
        m.update_faces(np.ones(len(m.faces),bool))
        if m.volume<0 and False: m.invert()
        netze.append((nm,m,fa,art,anteil))
    fertig=[]
    for ziel in(5200,1250):
        ges=sum(m.area*a for _,m,_,_,a in netze);P,N,C,A,J,W,T=[],[],[],[],[],[],[];o0=0
        def dazu(v,n,t,fa,art,ji,we,ao):
            nonlocal o0
            P.append(v);N.append(n);C.append(np.clip(farbe(fa)[None]*ao[:,None],0,1));A.append(np.full(len(v),art));J.append(ji);W.append(we);T.append(t+o0);o0+=len(v)
        for nm,m,fa,art,a in netze:
            zt=max(24 if ziel<2000 else 80,int(ziel*m.area*a/ges))
            v,t=(m.vertices,m.faces) if zt>=len(m.faces) else fs.simplify(m.vertices.astype('f4'),m.faces.astype('i4'),target_count=zt,agg=5)
            q=trimesh.Trimesh(v,t,process=False);v=np.array(q.vertices);gr=[f for l,f,*_ in L if l==nm][0]
            e=k.h*1.3;n=np.stack([proben(k,gr,v+d)-proben(k,gr,v-d) for d in np.eye(3)*e],1);vn=np.array(q.vertex_normals);n=n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9)
            if (vn*n).sum()<0: t=np.array(t)[:,::-1];vn=-vn
            n=n+vn*.6;n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
            ao=np.clip(1.34-.95*proben(k,voll,v+n*.02),.5,1.08);ji,we=gewichte(k,v,nm,o);dazu(v,n,np.array(t),fa,art,ji,we,ao)
        for m,fa,art,kn in starr(k,o):
            if ziel<2000 and m.area<.0012: continue
            m=trimesh.Trimesh(m.vertices,m.faces,process=True);sm=trimesh.graph.smooth_shade(m,angle=.7) if len(m.faces)>14 else trimesh.Trimesh(m.triangles.reshape(-1,3),np.arange(len(m.faces)*3).reshape(-1,3),process=False)
            v=np.array(sm.vertices);ji=np.zeros((len(v),3),int);ji[:,0]=KI[kn];we=np.zeros((len(v),3));we[:,0]=1;dazu(v,np.array(sm.vertex_normals),np.array(sm.faces),fa,art,ji,we,np.ones(len(v)))
        fertig.append(tuple(np.concatenate(x) for x in(P,N,C,A,J,W,T)))
    print(name,[(len(f[0]),len(f[6])) for f in fertig],flush=True);return name,fertig
# Waffen und Werkzeug, in der Ausgangshaltung an die Hand gelegt
HR=(-.795,1.437,.022);HL=(.795,1.437,.022)
def zeug():
    Z={};rohr=lambda r,h,n=8:trimesh.creation.cylinder(r,h,sections=n);kiste=lambda *g:trimesh.creation.box(g);kug=lambda r,n=1:trimesh.creation.icosphere(n,r);dr=lambda p,n=16:trimesh.creation.revolve(np.array(p,float),sections=n)
    def neu(n,kn,teile):
        T=[]
        for m,f,a,pos,*re in teile:
            m=m.copy();r=re[0] if re else (0,0,0);s=re[1] if len(re)>1 else (1,1,1);m.apply_scale(s);m.apply_transform(trimesh.transformations.euler_matrix(*r,'sxyz'));m.apply_translation(pos);T.append((m,f,a,kn))
        Z[n]=T
    x,y,z=HR;H='#8a6a45';E='#a3abb2'
    def spitze(l,b,d): m=trimesh.creation.cone(1,1,sections=4);m.apply_scale([b,d,l]);return m
    neu('schwert','hand_r',[(kiste(.045,.011,.62),E,METALL,(x,y,z+.42)),(spitze(.09,.03,.008),E,METALL,(x,y,z+.73)),(kiste(.012,.013,.55),'#747c84',METALL,(x,y,z+.38)),(kiste(.19,.03,.026),'#c9a24a',METALL,(x,y,z+.095)),(rohr(.015,.17),'#4a2f1a',LEDER,(x,y,z)),(kug(.024),'#c9a24a',METALL,(x,y,z-.1))])
    neu('streitaxt','hand_r',[(rohr(.016,.72),H,MATT,(x,y,z+.22)),(kiste(.17,.018,.10),E,METALL,(x-.08,y,z+.50)),(kiste(.03,.016,.20),'#dfe5e9',METALL,(x-.165,y,z+.50)),(kiste(.05,.04,.08),'#666e76',METALL,(x,y,z+.5))])
    k=[(dr([[0,-.2],[.017,-.2],[.02,.1],[.033,.28],[.058,.46],[.05,.56],[.02,.6],[0,.6]],9),'#7a5836',MATT,(x,y,z))]
    for i in range(6): a=i*1.05;k.append((trimesh.creation.cone(.013,.06,sections=4),'#5b5650',MATT,(x+np.cos(a)*.047,y+np.sin(a)*.047,z+.40+(i%2)*.08),(0,1.5708,a)))
    neu('keule','hand_r',k)
    neu('speerwaffe','hand_r',[(rohr(.0135,1.75),H,MATT,(x,y,z+.25)),(spitze(.17,.036,.012),'#5f5a54',MATT,(x,y,z+1.12)),(rohr(.02,.09),'#d9c49b',MATT,(x,y,z+1.09)),(rohr(.018,.1),'#ffffff',TEAM,(x,y,z+.92))])
    X,Y,Q=.60,1.437,.0
    neu('schild','lowerarm_l',[(dr([[0,.035],[.16,.024],[.31,-.006],[.31,-.018],[0,.01]],26),'#ffffff',TEAM,(X,Y+.085,Q),(-1.5708,0,0)),(dr([[.302,.004],[.325,.004],[.325,-.022],[.302,-.022],[.302,.004]],26),'#666e76',METALL,(X,Y+.085,Q),(-1.5708,0,0)),(dr([[0,.085],[.04,.075],[.065,.045],[.07,.02],[0,.02]],14),'#8b939a',METALL,(X,Y+.085,Q),(-1.5708,0,0)),(kiste(.56,.012,.045),'#e9e3d2',STOFF,(X,Y+.108,Q),(0,0,0),(.98,1,1)),(kiste(.045,.012,.56),'#e9e3d2',STOFF,(X,Y+.108,Q))])
    # Bogen in der linken Hand
    pts=np.array([[.795+.13*(1-v*v)-.07,1.437,.02+v*.62] for v in np.linspace(-1,1,13)]);T=[]
    for a,b in zip(pts[:-1],pts[1:]):
        m=trimesh.creation.cylinder(.014-.006*abs((a+b)[2]/2-.02)/.62,segment=[a,b],sections=6);T.append((m,'#7b5230',MATT,(0,0,0)))
    T.append((rohr(.021,.13),'#4a2f1a',LEDER,(.86,1.437,.02)))
    neu('bogen','hand_l',T);SE=[pts[0],pts[-1]]
    neu('axt','hand_r',[(rohr(.017,.85),H,MATT,(x,y,z+.27)),(kiste(.13,.024,.085),E,METALL,(x-.07,y,z+.62)),(kiste(.03,.014,.14),'#dfe5e9',METALL,(x-.14,y,z+.62))])
    neu('hacke','hand_r',[(rohr(.017,.9),H,MATT,(x,y,z+.28)),(kiste(.17,.035,.04),'#666e76',METALL,(x-.085,y,z+.70)),(trimesh.creation.cone(.025,.17,sections=5),'#666e76',METALL,(x,y,z+.70),(0,1.5708,0)),(kiste(.03,.07,.03),'#aab2b8',METALL,(x-.18,y,z+.70))])
    neu('hammer','hand_r',[(rohr(.014,.36),H,MATT,(x,y,z+.10)),(kiste(.13,.055,.055),'#666e76',METALL,(x,y,z+.28))])
    neu('sichel','hand_r',[(rohr(.015,.15),H,MATT,(x,y,z))]+[(kiste(.012,.03,.07),E,METALL,(x-.10*np.sin(a),y,z+.18-.10*np.cos(a)),(0,-a+1.57,0)) for a in np.linspace(0,3.6,9)])
    neu('angel','hand_r',[(trimesh.creation.cylinder(.012,segment=[[x,y,z-.12],[x,y,z+.6]],sections=6),H,MATT,(0,0,0)),(trimesh.creation.cylinder(.006,segment=[[x,y,z+.6],[x-.0,y+.0,z+1.9]],sections=5),'#a5814f',MATT,(0,0,0))])
    # Lasten vor der Brust (hängen an der Wirbelsäule)
    bx,by,bz=0,1.13,.36
    neu('holz','spine_02',[(rohr(.055,.78,9),'#7a5a3e',MATT,(dx,by+dy,bz+dz),(0,1.5708,.03*i)) for i,(dx,dy,dz) in enumerate([(0,0,-.06),(.03,0,.06),(-.02,.095,0)])]+[(rohr(.049,.79,9),'#d2a873',MATT,(dx,by+dy,bz+dz),(0,1.5708,.03*i)) for i,(dx,dy,dz) in enumerate([(0,0,-.06),(.03,0,.06),(-.02,.095,0)])])
    ko=[(dr([[0,-.1],[.12,-.1],[.16,.07],[.172,.075],[.172,.09],[.15,.09],[.145,.05],[0,.05]],14),'#a5814f',FELL,(bx,by,bz),(-1.5708,0,0)),(dr([[.165,.06],[.18,.06],[.18,.095],[.165,.095],[.165,.06]],14),'#7b5936',MATT,(bx,by,bz),(-1.5708,0,0))]
    neu('beeren','spine_02',ko+[(kug(.035,1 if i<3 else 0),'#b8203f',MATT,(bx+np.cos(i*2.4)*.03*np.sqrt(i),by+.075-.002*i,bz+np.sin(i*2.4)*.03*np.sqrt(i))) for i in range(16)])
    neu('korn','spine_02',ko+[(kug(.1,1),'#d8b86d',FELL,(bx,by+.05,bz),(0,0,0),(1.35,.6,1.35))]+[(rohr(.006,.2,4),'#e2c878',MATT,(bx-.1+i*.03,by+.13,bz-.05+(i*37%10)*.011),(1.3+.06*(i%5),.1*(i%3-1),0)) for i in range(8)])
    neu('fische','spine_02',ko+[(kug(.05,1),f,METALL,(bx-.03+i*.04,by+.09,bz+.0),(0,1.2+i*.5,.35),(2.6,.8,.45)) for i,f in enumerate(['#8fa9b8','#a9bcc6','#7d98a8'])])
    w=np.random.RandomState(4);st=[]
    for i,(dx,dy,dz,g) in enumerate([(0,0,0,.14),(-.1,.09,.02,.085),(.09,.1,-.01,.08)]):
        m=kug(1,1);m.vertices*=(1+.16*(w.rand(len(m.vertices),1)-.5));st.append((m,['#8f8a82','#a09a90','#7f7a72'][i],MATT,(bx+dx,by+dy-.02,bz+dz),(i,i*2,0),(g*1.2,g*.85,g)))
    neu('steine','spine_02',st)
    return {'w_'+n:x for n,x in Z.items()},SE
def baue_zeug():
    Z,SE=zeug();r={}
    for n,T0 in Z.items():
        P,N,C,A,J,W,T=[],[],[],[],[],[],[];o0=0
        for m,fa,art,kn in T0:
            sm=trimesh.graph.smooth_shade(trimesh.Trimesh(m.vertices,m.faces,process=True),angle=.75) if len(m.faces)>14 else trimesh.Trimesh(m.triangles.reshape(-1,3),np.arange(len(m.faces)*3).reshape(-1,3),process=False)
            v=np.array(sm.vertices);ji=np.zeros((len(v),3),int);ji[:,0]=KI[kn];we=np.zeros((len(v),3));we[:,0]=1
            P.append(v);N.append(np.array(sm.vertex_normals));C.append(np.repeat(farbe(fa)[None],len(v),0));A.append(np.full(len(v),art));J.append(ji);W.append(we);T.append(np.array(sm.faces)+o0);o0+=len(v)
        r[n]=[tuple(np.concatenate(x) for x in(P,N,C,A,J,W,T))]
    print({n:len(x[0][6]) for n,x in r.items()});return r,SE
if __name__=='__main__':
    import pickle
    wer=sys.argv[1:] or list(OUT);
    for q in set(OUT[n]['w'] for n in wer): koe(q)
    with Pool(4) as p: r=p.map(baue,wer,chunksize=1)
    try: alt=pickle.load(open('netze.pkl','rb'))
    except Exception: alt={}
    alt.update(dict(r));pickle.dump(alt,open('netze.pkl','wb'))
