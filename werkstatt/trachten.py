# Trachten der drei Völker: Umhänge, Mäntel und Kopfbedeckungen, die über jede Figur passen. Wird mit in figuren.js geschrieben.
import sys,numpy as np,pickle,trimesh
from figuren import *
import figuren as g
def ei(X,Y,Z,x,y,z,a,b,c): return (np.sqrt(((X-x)/a)**2+((Y-y)/b)**2+((Z-z)/c)**2)-1)*min(a,b,c)
def felder(volk,k):
    X,Y,Z,S=k.X,k.Y,k.Z,k.sdf;ax=np.abs(X);an=np.arctan2(Z,X);s3=gl(S,3.5);w=k.w;L=[]
    def kragen(d,unten,breit,welle=.018,n=5):   # liegt über Schultern und Brust, auch über einer Rüstung
        offen=np.clip(Z/.12,0,1)*(1-np.clip(ax/.06,0,1))*.05
        return np.maximum.reduce([s3-d-.022*np.clip((1.5-Y)/.12,0,1),unten+welle*np.sin(an*n)+.06*np.clip((ax-.12)/.14,0,1)-Y,ax-breit,Y-1.535+offen])
    def umhang(unten,welle,d=.012,weit=.10):     # hängt hinten herunter
        v=np.clip((1.46-Y)/(1.46-unten),0,1.1);r=1+.05*v*np.sin(an*11);rx=(.215+weit*v)*r;rz=(.175+(weit+.06)*v)*r
        f=np.abs((np.sqrt((X/rx)**2+((Z-.01)/rz)**2)-1)*.2)-d
        return np.maximum.reduce([f,Z+.035+.02*np.sin(Y*9),Y-1.47,unten+welle*np.sin(an*9)-Y])
    if volk=='wald':
        L.append(('mantel',gl(glattmin(kragen(.050,1.36,.27,.022,7),umhang(.62,.03),.03),.8),'#4c6a36',STOFF,1.2))
        kap=np.maximum(ei(X,Y,Z,0,1.50,-.095,.125,.075,.075),-ei(X,Y,Z,0,1.56,-.07,.08,.06,.05));L.append(('kapuze',gl(kap,.8),'#5c7d42',STOFF,.7))
    if volk=='berg':
        no=.012*np.sin(X*88+Y*47)*np.sin(Z*81+Y*62)+.006*np.sin(Y*140+X*60)
        L.append(('mantel',gl(kragen(.066,1.345,.30,.03,9)-no,.5),'#8d8172',FELL,1.5))
        L.append(('umhang',gl(umhang(.80,.04,.016,.07)-no*.6,.6),'#6b6157',FELL,.8))
    if volk=='steppe':
        saum=.36;v=np.clip((1.06-Y)/(1.06-saum),0,1.2);r=1+.05*v*np.sin(an*6);rx=(.178 if w else .19)+.125*v;rz=(.146 if w else .158)+.135*v
        rock=(np.sqrt((X/(rx*r))**2+((Z-.004)/(rz*r))**2)-1)*.18;schlitz=np.where(Z>0,.018+.10*v-ax,-9)
        unten=np.maximum.reduce([rock,Y-1.09,saum+.008*np.sin(an*6)-Y,schlitz])
        rumpf=np.maximum.reduce([s3-.038,ax-.235,.98-Y,Y-1.50+np.clip(Z/.12,0,1)*(1-np.clip(ax/.07,0,1))*.10,np.where(Z>0,.020+.035*np.clip((Y-1.10)/.35,0,1)-ax,-9)])
        rock=gl(glattmin(unten,rumpf,.03),.7);L.append(('kleid',rock,'#a88760',STOFF,1.6))
        kante=np.minimum(np.abs(Y-saum-.03)-.026,np.where((Z>0),ax-(.05+.10*v+.035*np.clip((Y-1.10)/.35,0,1)),9))
        L.append(('borte',np.maximum(rock-.006,kante),'#8c3f28',STOFF,.8))
        L.append(('guertel',np.maximum(gl(glattmin(rock,np.maximum(s3-.04,ax-.235),.02),1)-.010,np.abs(Y-1.05)-.058),'#ffffff',TEAM,.5))
    return L
def kopf(volk,k):     # feste Teile am Kopf: einfache Mütze und Helm
    T={};rev=lambda p,n=18:trimesh.creation.revolve(np.array(p,float),sections=n);kug=lambda r,n=1:trimesh.creation.icosphere(n,r);kiste=lambda *g:trimesh.creation.box(g)
    def neu(n,teile):
        R=[]
        for m,f,a,pos,*re in teile:
            m=m.copy();r=re[0] if re else (0,0,0);s=re[1] if len(re)>1 else (1,1,1);m.apply_scale(s);m.apply_transform(trimesh.transformations.euler_matrix(*r,'sxyz'));m.apply_translation(pos);R.append((m,f,a,'Head'))
        T[n]=R
    auf=(-1.5708-.06,0,0);oben=(0,1.715,-.006);eng=(.97,1.16,1);fellring=lambda r,d,f,y=0:[(kug(d*1.12,0),f,FELL,(np.cos(a)*r,1.715+y,-.006-np.sin(a)*r*1.16),(a,a*2,0),(1.15,1,1.15)) for a in np.linspace(0,6.283,15)[:-1]]
    kegel=lambda pts,n=10:[(trimesh.creation.cylinder(a[3],segment=[a[:3],b[:3]],sections=n),a[4],a[5],(0,0,0)) for a,b in zip(pts[:-1],pts[1:])]
    if volk=='wald':
        spitz=rev([[0,.15],[.02,.146],[.06,.10],[.094,.03],[.104,.0],[.15,-.012],[.152,-.004],[.108,.012],[.098,.035],[.0,.156]]);feder=[(kiste(.008,.17,.034),'#e9e2cf',MATT,(.098,1.83,-.03),(-.5,0,-.12)),(kiste(.010,.05,.036),'#b6442f',MATT,(.107,1.905,-.07),(-.5,0,-.12))]
        neu('hut',[(spitz,'#5d7d3e',STOFF,oben,(-1.5708+.10,0,0),(.98,1.22,1)),(rev([[.103,.008],[.111,.008],[.107,.032],[.098,.032],[.103,.008]]),'#ffffff',TEAM,oben,(-1.5708+.10,0,0),(.98,1.2,1))]+feder)
        neu('helm',[(rev([[0,.135],[.05,.122],[.09,.082],[.106,.03],[.108,-.012],[.098,-.012],[.09,.03],[0,.11]]),'#6f8a72',METALL,oben,auf,(.98,1.18,1)),(kiste(.016,.09,.012),'#c9a24a',METALL,(0,1.674,.125),(.08,0,0)),(kiste(.018,.018,.24),'#c9a24a',METALL,(0,1.84,-.006))]+[(kiste(.006,.12-.012*i,.05),'#5f8a43',STOFF,(q*(.105+.012*i),1.80+.012*i,-.02-.045*i),(-.65,q*.25,q*-.3)) for q in(-1,1) for i in range(3)])
        # Steinzeit: Laubkranz mit Geweih
        g_=[]
        for q in(-1,1):
            p=[(q*.05,1.76,-.01),(q*.11,1.85,-.03),(q*.13,1.95,-.02),(q*.10,2.03,.02)];g_+=[(trimesh.creation.cylinder(.012-.002*i,segment=[p[i],p[i+1]],sections=6),'#cdb48a',MATT,(0,0,0)) for i in range(3)]+[(trimesh.creation.cylinder(.007,segment=[p[1],(q*.19,1.90,.01)],sections=5),'#cdb48a',MATT,(0,0,0)),(trimesh.creation.cylinder(.007,segment=[p[2],(q*.20,2.0,-.04)],sections=5),'#cdb48a',MATT,(0,0,0))]
        neu('ur',g_+[(kug(.03,0),['#5f8a43','#7ea24f','#48702f'][i%3],STOFF,(np.cos(a)*.098,1.735,-.006-np.sin(a)*.115),(a,i,0),(1.3,.6,.9)) for i,a in enumerate(np.linspace(0,6.283,15)[:-1])])
    if volk=='berg':
        neu('hut',[(rev([[0,.115],[.05,.105],[.09,.07],[.102,.02],[.102,0],[0,.09]]),'#6b4a30',LEDER,oben,auf,eng)]+fellring(.103,.036,'#a39787',.004)+[(kug(.045,1),'#a39787',FELL,(q*.092,1.645,-.01),(0,0,0),(.55,1.25,.95)) for q in(-1,1)])
        hoerner=[]
        for q in(-1,1):
            p=[(q*.095,1.765,-.006),(q*.155,1.785,.0),(q*.195,1.835,.01),(q*.205,1.90,.03),(q*.19,1.95,.045)];hoerner+=[(trimesh.creation.cylinder([.026,.021,.015,.008][i],segment=[p[i],p[i+1]],sections=8),'#e6dcc2',MATT,(0,0,0)) for i in range(4)]
        neu('helm',[(rev([[0,.128],[.05,.118],[.09,.08],[.106,.03],[.108,-.006],[.098,-.006],[.09,.03],[0,.105]]),'#7d858c',METALL,oben,auf,(.98,1.18,1)),(rev([[.106,-.008],[.116,-.008],[.114,.022],[.104,.022],[.106,-.008]]),'#b08a3e',METALL,oben,auf,(.98,1.18,1)),(kiste(.018,.085,.012),'#b08a3e',METALL,(0,1.676,.126),(.08,0,0)),(kiste(.05,.014,.012),'#b08a3e',METALL,(0,1.706,.127))]+hoerner)
        neu('ur',fellring(.10,.042,'#7d7165',.0)+[(kug(.112,2),'#8d8172',FELL,(0,1.728,-.012),(0,0,0),(.95,.92,1.1))]+[(trimesh.creation.cone(.028,.055,sections=6),'#7d7165',FELL,(q*.066,1.815,-.01),(-1.5708,0,0)) for q in(-1,1)])
    if volk=='steppe':
        rand=lambda f:[(rev([[.10,-.012],[.138,-.006],[.142,.030],[.118,.044],[.098,.03],[.10,-.012]]),f,FELL,oben,auf,(.98,1.16,1))]
        neu('hut',rand('#5b4030')+[(rev([[0,.235],[.012,.225],[.035,.16],[.07,.09],[.104,.03],[.10,.02],[0,.2]]),'#9c4a30',STOFF,oben,auf,eng),(kug(.018,1),'#ecc65c',MATT,(0,1.955,-.022))]+[(kiste(.012,.15,.012),'#ecc65c',STOFF,(np.cos(a)*.055,1.83,-.012-np.sin(a)*.064),(np.sin(a)*.42,0,np.cos(a)*.38)) for a in np.linspace(0,6.283,5)[:-1]])
        schweif=[(kug(.03,1),'#ffffff',TEAM,(0,1.965-.035*i,-.022-.022*i-.006*i*i),(0,0,0),(.8,1.4,.9)) for i in range(6)]
        neu('helm',[(rev([[0,.225],[.008,.215],[.02,.17],[.055,.115],[.09,.07],[.106,.02],[.106,-.01],[.096,-.01],[.09,.03],[0,.12]]),'#a7915c',METALL,oben,auf,(.98,1.18,1))]+[(rev([[.104,-.016],[.122,-.012],[.124,.014],[.106,.02],[.104,-.016]]),'#5b4030',FELL,oben,auf,(.98,1.18,1))]+schweif+[(kiste(.012,.10,.12),'#8a7848',METALL,(q*.104,1.63,-.02),(0,0,q*.08)) for q in(-1,1)]+[(kiste(.16,.11,.012),'#8a7848',METALL,(0,1.62,-.125),(-.15,0,0))])
        neu('ur',rand('#8a6a48')+[(rev([[0,.12],[.05,.108],[.09,.07],[.10,.03],[0,.1]]),'#b98a55',FELL,oben,auf,eng)]+[(kiste(.03,.14,.03),'#6b4a30',FELL,(q*.10,1.62,-.03),(0,0,q*.05)) for q in(-1,1)])
    return T
def netz(teile):
    P,N,C,A,J,W,T=[],[],[],[],[],[],[];o=0
    for v,n,t,fa,art,ji,we,ao in teile: P.append(v);N.append(n);C.append(np.clip(farbe(fa)[None]*ao[:,None],0,1));A.append(np.full(len(v),art));J.append(ji);W.append(we);T.append(t+o);o+=len(v)
    return tuple(np.concatenate(x) for x in(P,N,C,A,J,W,T))
def baue_soft(volk,w):
    k=koe(w);alle=felder(volk,k);aus=[]
    for ziel in(1300,320):
        fern=volk=='steppe' and ziel<999;L=alle[:1] if fern else alle   # von Weitem: Gürtel und Saum nur aufgemalt
        teile=[];ms=[]
        for n,(nm,f,fa,art,an) in enumerate(L):
            v,t,_,_=marching_cubes(np.pad(f,1,constant_values=1.),0,spacing=(k.h,)*3);v,t=schweisse(v+k.o-k.h,t);b=np.zeros(len(v),bool)
            if len(L)>1: b|=proben(k,np.minimum.reduce([q[1] for i,q in enumerate(L) if i!=n]),v)<-.008
            b|=proben(k,k.sdf,v)<.004     # was im Körper steckt, sieht niemand
            t=t[~b[t].all(1)];m=trimesh.Trimesh(v,t);trimesh.smoothing.filter_taubin(m,iterations=6);ms.append((nm,m,f,fa,art,an))
        ges=sum(m.area*a for _,m,*_,a in ms)
        for nm,m,f,fa,art,a in ms:
            v,t=fs.simplify(m.vertices.astype('f4'),m.faces.astype('i4'),target_count=max(40,int(ziel*m.area*a/ges)),agg=5 if ziel>999 else 9);q=trimesh.Trimesh(v,t,process=False);v=np.array(q.vertices);e=k.h*1.3
            n=np.stack([proben(k,f,v+d)-proben(k,f,v-d) for d in np.eye(3)*e],1);vn=np.array(q.vertex_normals);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
            if (vn*n).sum()<0: t=np.array(t)[:,::-1];vn=-vn
            n=n+vn*.6;n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
            if nm in('kleid','borte','guertel'): ji,we=gewichte(k,v,nm,{})
            else:   # Umhang: oben an der Brust, unten ein wenig mit den Beinen
                u=np.clip((1.42-v[:,1])/.45,0,1);b=np.clip((.98-v[:,1])/.35,0,1)*.32;s=np.clip(.5+v[:,0]*3.6,0,1);G=np.zeros((len(v),len(KN)));G[:,KI['spine_03']]=1-u;G[:,KI['spine_01']]=u*(1-b);G[:,KI['thigh_l']]=u*b*s;G[:,KI['thigh_r']]=u*b*(1-s)
                sch=np.clip((np.abs(v[:,0])-.13)/.14,0,.75)*(v[:,1]>1.25)
                for q_,mk in(('l',v[:,0]>0),('r',v[:,0]<=0)): G[mk]*=(1-sch[mk])[:,None];G[mk,KI['clavicle_'+q_]]+=sch[mk]*.5;G[mk,KI['upperarm_'+q_]]+=sch[mk]*.5
                ji=np.argsort(-G,1)[:,:3];we=np.take_along_axis(G,ji,1);we/=we.sum(1,keepdims=True)
            teile.append((v,n,np.array(t),fa,art,ji,we,np.clip(1.05-.25*(proben(k,k.sdf,v)<.03),.6,1.1)))
        q=netz(teile)
        if fern: y=q[0][:,1];m=np.abs(y-1.05)<.075;q[2][m]=1;q[3][m]=TEAM;q[2][y<.42]=farbe('#8c3f28')
        aus.append(q)
    print(volk,w,[len(x[6]) for x in aus],flush=True);return aus
def baue_fest(T):
    te=[]
    for m,fa,art,kn in T:
        m=trimesh.Trimesh(m.vertices,m.faces,process=True);sm=trimesh.graph.smooth_shade(m,angle=.75) if len(m.faces)>14 else trimesh.Trimesh(m.triangles.reshape(-1,3),np.arange(len(m.faces)*3).reshape(-1,3),process=False)
        v=np.array(sm.vertices);ji=np.zeros((len(v),3),int);ji[:,0]=KI[kn];we=np.zeros((len(v),3));we[:,0]=1;te.append((v,np.array(sm.vertex_normals),np.array(sm.faces),fa,art,ji,we,np.ones(len(v))))
    return [netz(te)]
if __name__=='__main__':
    alt={n:x for n,x in pickle.load(open('netze.pkl','rb')).items() if not n.startswith('t_')}
    for volk in('wald','berg','steppe'):
        for w in(0,1): alt['t_'+volk+('_f' if w else '')]=baue_soft(volk,w)
        for n,T in kopf(volk,koe(0)).items(): alt['t_'+volk+'_'+n]=baue_fest(T);print(volk,n,len(alt['t_'+volk+'_'+n][0][6]))
    pickle.dump(alt,open('netze.pkl','wb'))
