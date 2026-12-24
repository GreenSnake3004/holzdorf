# Liest ein gltf-Modell ohne Fremdwerkzeug: Punkte, Normalen, Bildkoordinaten, Dreiecke je Stoff
import json,numpy as np,os
from PIL import Image
M='/tmp/claude-0/s/583443291793/scratchpad/modelle/'
T={5126:np.float32,5123:np.uint16,5125:np.uint32,5121:np.uint8}; N={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def lade(name):
    g=json.load(open(M+name+'/m.gltf')); B=[np.memmap(M+name+'/'+os.path.basename(b['uri']),dtype=np.uint8,mode='r') for b in g['buffers']]
    def acc(i):
        a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]; t=T[a['componentType']]; n=N[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); s=v.get('byteStride')
        assert not s or s==n*np.dtype(t).itemsize
        x=np.frombuffer(B[v['buffer']][o:o+a['count']*n*np.dtype(t).itemsize],t).reshape(-1,n)
        return x.astype(np.float32)/np.iinfo(t).max if a.get('normalized') else x
    def mat(n):
        if 'matrix' in n: return np.array(n['matrix']).reshape(4,4).T
        m=np.eye(4)
        if 'rotation' in n:
            x,y,z,w=n['rotation']; m[:3,:3]=[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]
        if 'scale' in n: m[:3,:3]=m[:3,:3]*np.array(n['scale'])
        if 'translation' in n: m[:3,3]=n['translation']
        return m
    aus=[]
    def geh(i,m):
        n=g['nodes'][i]; m=m@mat(n)
        if 'mesh' in n:
            for p in g['meshes'][n['mesh']]['primitives']:
                a=p['attributes']; P=acc(a['POSITION'])@m[:3,:3].T.astype(np.float32)+m[:3,3].astype(np.float32); Q=acc(a['NORMAL'])@np.linalg.inv(m[:3,:3]).astype(np.float32)
                Q/=np.linalg.norm(Q,axis=1,keepdims=True)+1e-9; mt=g['materials'][p['material']]
                bild=lambda t:M+name+'/'+os.path.basename(g['images'][g['textures'][t['index']]['source']]['uri']) if t else None
                aus.append(dict(knoten=n.get('name'),stoff=mt['name'],P=P,N=Q,U=acc(a['TEXCOORD_0']),I=acc(p['indices']).reshape(-1,3).astype(np.int64),farbe=bild(mt.get('pbrMetallicRoughness',{}).get('baseColorTexture')),relief=bild(mt.get('normalTexture'))))
        for c in n.get('children',[]): geh(c,m)
    for i in g['scenes'][g.get('scene',0)]['nodes']: geh(i,np.eye(4))
    return aus
def bild(p): return np.asarray(Image.open(p).convert('RGB'))
def alpha(name):
    p=M+name+'/alpha_leaves_alpha.png'
    for f in os.listdir(M+name):
        if f.startswith('alpha_') and ('lea' in f or 'twig' in f): return np.asarray(Image.open(M+name+'/'+f).convert('L'))
def streue(t,schritt,rng,A=None,F=None,hoechst=60_000_000):
    """Streut Punkte auf die Dreiecke: Ort, Normale, Farbe"""
    a,b,c=(t['P'][t['I'][:,k]] for k in range(3)); fl=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2
    n=fl/schritt**2; n=np.floor(n+rng.random(len(n))).astype(int)
    if n.sum()>hoechst: n=(n*(hoechst/n.sum())+rng.random(len(n))).astype(int)
    d=np.repeat(np.arange(len(n)),n); r=rng.random((len(d),2),dtype=np.float32); w=r.sum(1)>1; r[w]=1-r[w]; w0=1-r.sum(1); G=np.stack([w0,r[:,0],r[:,1]],1); I=t['I'][d]
    f=lambda X:(X[I[:,0]]*G[:,:1]+X[I[:,1]]*G[:,1:2]+X[I[:,2]]*G[:,2:3])
    U=f(t['U'])%1; B=F if F is not None else bild(t['farbe']); H,W=B.shape[:2]; x=(U[:,0]*W).astype(int)%W; y=(U[:,1]*H).astype(int)%H
    if A is not None:
        k=A[(U[:,1]*A.shape[0]).astype(int)%A.shape[0],(U[:,0]*A.shape[1]).astype(int)%A.shape[1]]>110; I=I[k];G=G[k];x=x[k];y=y[k]
    return f(t['P']),f(t['N']),B[y,x],
