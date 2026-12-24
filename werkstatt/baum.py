# Backt einen echten 3D-Baum auf wenige Flächen mit Foto-Zweigen um: baum.py name
import sys,json,base64,io,numpy as np,meshoptimizer as mo
from scipy.cluster.vq import kmeans2
from scipy.ndimage import distance_transform_edt
from lade import *
REZ={ # Modell, Stämme, Blätter, dünne Äste, Ausschnitt, Bündel je Baum, Dreiecke Stamm, Blattfläche vergrößern
 'eiche':dict(m='island_tree_01',stamm=['island_tree_01'],blatt=['island_tree_01_leaves'],ast=['island_tree_01_branches'],n=64,st=900),
 'linde':dict(m='tree_small_02',stamm=['tree_small_02_trunk'],blatt=['tree_small_02_leaves'],ast=['tree_small_02_branches'],n=64,st=900),
 'tanne':dict(m='fir_sapling_medium',stamm=[],blatt=['fir_sapling_medium_twigs'],ast=['fir_sapling_medium_branches','fir_sapling_medium_branches_dead'],n=32,st=0,teile=2)}
def kurz(g,rng,ziel):
    P=g['P'].astype(np.float32).copy(); I=g['I'].astype(np.uint32).ravel().copy(); aus=np.zeros_like(I); n=mo.simplify(aus,I,P,target_index_count=ziel*3,target_error=.2); I=aus[:n].reshape(-1,3).astype(int)
    k,inv=np.unique(I,return_inverse=True); return P[k],g['N'][k],g['U'][k],inv.reshape(-1,3)
def b64(a): return base64.b64encode(a.tobytes()).decode()
def webp(im,q): b=io.BytesIO(); im.save(b,'WEBP',quality=q,method=6,alpha_quality=90,exact=True); return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
def backe(name):
    r=REZ[name]; T=lade(r['m']); A=alpha(r['m']); rng=np.random.default_rng(7); K=128; SP,Z=16,8; atlas=np.zeros((Z*K,SP*K,4),np.uint8); nr=0; baeume=[]
    if r.get('teile'):   # mehrere Bäume im Modell: nach Mitte trennen
        xs=[]; 
        for t in T:
            if t['stoff'] in r['blatt']: xs.append((t['P'][:,1].max()-t['P'][:,1].min(),t['knoten'],t['P'][:,0].mean()))
        xs.sort(reverse=True); print(xs); knoten=[x[1] for x in xs[:r['teile']]]
    else: knoten=[None]
    for kn in knoten:
        TT=[t for t in T if kn is None or t['knoten']==kn]; bl=[t for t in TT if t['stoff'] in r['blatt']]; as_=[t for t in TT if t['stoff'] in r['ast']]; st=[t for t in TT if t['stoff'] in r['stamm']]
        al=np.concatenate([t['P'] for t in TT]); unten=np.quantile(al[:,1],.0005); fuss=al[al[:,1]<unten+.12*(al[:,1].max()-unten)]; mx,mz=np.median(fuss[:,0]),np.median(fuss[:,2]); hoch=al[:,1].max()-unten; nullp=np.array([mx,unten,mz],np.float32)
        s=hoch/1500
        def alle(L,A):
            X=[streue(t,s,rng,A,hoechst=26_000_000) for t in L]; return [np.concatenate([x[k] for x in X]) for k in range(3)]
        P,N,C=alle(bl,A); PA,NA,CA=alle(as_,None) if as_ else (P[:0],N[:0],C[:0]); P=np.concatenate([P,PA]);N=np.concatenate([N,NA]);C=np.concatenate([C,CA]); P=(P-nullp)/hoch; k=P[:,1]>.02;P,N,C=P[k],N[k],C[k]
        w=rng.choice(len(P),60000,replace=False); mitten,_=kmeans2(P[w].astype(np.float64),r['n'],minit='++',seed=3,iter=25); 
        from scipy.spatial import cKDTree
        zu=cKDTree(mitten).query(P,workers=4)[1]; mitte=P[w].mean(0); sp=P[w].std(0)*2.0; karten=[]
        print(name,kn,'Punkte',len(P),'hoch',hoch,'breit',(np.ptp(P[w][:,0]),np.ptp(P[w][:,2])))
        # Selbstschatten: tief in der Krone dunkler
        tief=np.linalg.norm((P-mitte)/sp,axis=1); ao=np.clip(.42+.62*tief,.4,1.06)
        for j in range(r['n']):
            q=zu==j; p,n,c,o=P[q],N[q],C[q],ao[q]; 
            if len(p)<200: continue
            m=p.mean(0); _,_,V=np.linalg.svd((p[rng.choice(len(p),min(4000,len(p)))]-m),full_matrices=False)
            for a,b in((0,1),(0,2)):
                e1,e2=V[a],V[b]; e3=np.cross(e1,e2)
                if e3@(m-mitte+np.array([0,.25,0]))<0: e2=-e2; e3=-e3
                u,v,z=(p-m)@e1,(p-m)@e2,(p-m)@e3; u0,u1=np.quantile(u,[.004,.996]); v0,v1=np.quantile(v,[.004,.996]); R=K*3; rand=6
                x=((u-u0)/(u1-u0)*(R-2*rand)+rand).astype(int); y=((v1-v)/(v1-v0)*(R-2*rand)+rand).astype(int); g=(x>=0)&(x<R)&(y>=0)&(y<R); x,y,zz=x[g],y[g],z[g]
                i=np.argsort(zz,kind='stable'); x,y=x[i],y[i]; li=.70+.42*np.clip(np.abs(n[g][i]@(e3*.5+np.array([0,.8,0]))),0,1); f=c[g][i]*(li*o[g][i])[:,None]
                B=np.zeros((R,R,3),np.float32); D=np.zeros((R,R),np.float32); B[y,x]=f; D[y,x]=1
                # Lücken zwischen den Punkten schließen
                from scipy.ndimage import binary_closing
                D2=binary_closing(D>0,iterations=1)|(D>0); d,ix=distance_transform_edt(D==0,return_indices=True); B=B[ix[0],ix[1]]; D=D2.astype(np.float32)
                B4=B.reshape(K,3,K,3,3); D4=D.reshape(K,3,K,3); al4=D4.mean((1,3)); fa=(B4*D4[...,None]).sum((1,3))/np.maximum(D4.sum((1,3)),1)[...,None]; leer=al4==0; ix=distance_transform_edt(leer,return_indices=True)[1]; fa=fa[ix[0],ix[1]]
                zx,zy=nr%SP*K,nr//SP*K; atlas[zy:zy+K,zx:zx+K,:3]=np.clip(fa,0,255); atlas[zy:zy+K,zx:zx+K,3]=np.clip(al4*1.35,0,1)*255; atlas[zy:zy+K,zx,3]=atlas[zy:zy+K,zx+K-1,3]=0; atlas[zy,zx:zx+K,3]=atlas[zy+K-1,zx:zx+K,3]=0
                du,dv=(u1-u0)*rand/(R-2*rand),(v1-v0)*rand/(R-2*rand); E=[m+e1*U+e2*W for U,W in((u0-du,v0-dv),(u1+du,v0-dv),(u1+du,v1+dv),(u0-du,v1+dv))]; karten.append(np.concatenate([*E,[nr]])); nr+=1
        stamm=None
        if st:
            p,n,u,i=kurz(st[0],rng,r['st']); p=(p-nullp)/hoch; print('Stamm',len(i),len(p)); stamm=dict(p=b64((p*8192).round().astype('<i2')),n=b64((n*127).round().astype('i1')),u=b64(((u%1.0001)*8192).round().astype('<i2')),i=b64(i.astype('<u2').ravel()))
        baeume.append(dict(karten=b64((np.array(karten)[:,:12]*8192).round().astype('<i2')),nr=[int(x[12]) for x in karten],mitte=[round(float(x),4) for x in mitte],stamm=stamm))
    im=Image.fromarray(atlas); im.save(f'atlas_{name}.png'); d=dict(bild=webp(im,80),baeume=baeume)
    if r['stamm']: 
        t=[t for t in T if t['stoff']==r['stamm'][0]][0]; d['rinde']=webp(Image.open(t['farbe']).convert('RGB').resize((512,512),Image.LANCZOS),78); d['relief']=webp(Image.open(t['relief']).convert('RGB').resize((512,512),Image.LANCZOS),80)
    json.dump(d,open(f'{name}.json','w')); print(name,'Tafeln',nr,{k:len(v)//1024 for k,v in d.items() if isinstance(v,str)},'KB')
backe(sys.argv[1])
