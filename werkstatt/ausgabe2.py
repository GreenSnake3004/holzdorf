# schreibt figuren.js: alle Netze und Bewegungen in einer Datei
import figuren as g,numpy as np,pickle,json,base64,trimesh
K={ # Name: (Bewegung, Bilder pro Sekunde, von, bis)
 'steh':('Idle_Loop',8),'schau':('Idle_LookAround_Loop',8),'geh':('Walk_Loop',18),'lauf':('Jog_Fwd_Loop',20),'trag':('Walk_Carry_Loop',14),'faellen':('TreeChopping_Loop',20),'pickel':('Mining_Loop',20),'ernte':('Farm_Harvest',12),'pfluecken':('Farm_PickingTree',12),'hammer':('Fixing_Kneeling',12),'angeln':('Fish_OH_Idle_Loop',8),
 'hieb':('Sword_Regular_Combo',20),'schlag':('Sword_Attack',20),'wache':('Idle_Shield_Loop',8),'zielen':('Bow_Aim_Neutral',8),'spannen':('Bow_Notch',14),'schuss':('Bow_Shoot',20),'wurf':('OverhandThrow',20),'schub':('Push_Loop',10),'reit':('Idle_Shield_Loop',8),'reithieb':('Sword_Regular_Combo',20),'tod1':('Death01',14),'tod2':('Death02',14)}
FRAU='steh schau geh lauf trag faellen pickel ernte pfluecken hammer angeln tod1 tod2'.split()
def dreh(a,b):   # Drehung, die Richtung a auf b legt
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);c=a@b;K_=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K_+K_@K_/(1+c)
def sitz(W):     # Beine im Sattel: Oberschenkel nach vorn und außen, Unterschenkel hängen herunter
    W=dict(W);P=W['pelvis'].copy();ruhe=g.welt(g.stand('Idle_Loop',0,False),g.koe(0).E);R=ruhe['pelvis']@np.linalg.inv(P)
    for b in W: W[b]=R@W[b]      # Becken gerade und immer an derselben Stelle
    for s in 'lr':
        kette=[x+'_'+s for x in('thigh','calf','foot','ball')]
        for b in kette: W[b]=ruhe[b].copy()
        v=1 if W['thigh_'+s][0,3]>0 else -1
        for i,ziel in((0,(v*.62,-.62,.62)),(1,(v*.04,-1,-.22))):
            p=W[kette[i]][:3,3].copy();D=dreh(W[kette[i+1]][:3,3]-p,np.array(ziel,float));T=np.eye(4);T[:3,:3]=D;T[:3,3]=p-D@p
            for b in kette[i:]: W[b]=T@W[b]
    return W
rows=[];clips={}
for w in(0,1):
    k=g.koe(w)
    for n,(c,fps) in K.items():
        if w and n not in FRAU: continue
        G,a=g.CL[c];d=max(G.acc(s['input']).max() for s in a['samplers']);z=max(2,int(round(d*fps)));clips[('f_' if w else '')+n]=[len(rows),z,round(float(d),3)]
        for i in range(z+1):
            W=g.welt(g.stand(c,d*i/z,bool(w)),k.E)
            if n.startswith('reit'): W=sitz(W)
            m=np.stack([W[b]@k.ibm[b] for b in g.KN])[:,:3,:];m=m.copy()
            wz=W['root'][:3,3]*0
            rows.append(m)
A=np.stack(rows).astype('f2');roh=[];off=0
def leg(a):
    global off
    b=a.tobytes();b+=b'\0'*(-len(b)%4);o=off;roh.append(b);off+=len(b);return o
meta={'knochen':len(g.KN),'bilder':len(rows),'posen':leg(A),'clips':clips,'netze':{}}
Z,SE=g.baue_zeug();netze=dict(pickle.load(open('netze.pkl','rb')));
for n,x in {**netze,**Z}.items():
    meta['netze'][n]=[]
    for P,N,C,Ar,J,W,T in x:
        T=T.astype(int);w8=np.round(W*255);w8[:,0]=255-w8[:,1]-w8[:,2]
        meta['netze'][n].append([len(P),len(T)*3,leg(np.round(np.c_[P,np.zeros(len(P))]*15000).astype('i2')),leg(np.c_[np.round(np.clip(N,-1,1)*127),Ar].astype('i1')),leg(np.round(np.c_[C,np.zeros(len(P))]*255).astype('u1')),leg(np.c_[J,np.zeros(len(P))].astype('u1')),leg(np.c_[w8,np.zeros(len(P))].astype('u1')),leg(T.astype('u2'))])
meta['sehne']=[list(map(float,p)) for p in SE]
b=b''.join(roh);open('figuren.js','w').write('// Figuren für Holzdorf: Körper und Bewegungen von Quaternius (CC0, frei nutzbar), Kleidung und Ausrüstung selbst gebaut.\nwindow.FIGUREN = '+json.dumps(meta,separators=(',',':'))+';\nwindow.FIGUREN.daten = "'+base64.b64encode(b).decode()+'";\n')
print(len(b)//1024,'KB roh',len(rows),'Bilder',{k:v for k,v in clips.items()})
