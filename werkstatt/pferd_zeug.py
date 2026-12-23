LED=hexf('#4a2c1a');WEI=hexf('#e6dcc4');GOLD=hexf('#b08a3e')
rumpf=lambda c:c[:,1]>.55
def decke(v):
    r=np.minimum(np.minimum(v[:,1]-1.02,(v[:,2]*vorn)+.52),.34-v[:,2]*vorn);return np.where((r<.05)[:,None],WEI,TEAM)
schale([((0,1.02,0),(0,1,0)),Z(-.52,1),Z(.34,-1)],.016,decke,nur=rumpf)
schale([((0,1.24,0),(0,1,0)),Z(-.27,1),Z(.2,-1)],.042,LED,nur=rumpf)
schale([Z(-.02,1),Z(.045,-1)],.026,LED*.7,nur=rumpf)                       # Bauchgurt
def ding(m,ank,farbe,knochen=None):
    m=m.copy();d=np.repeat(D[baum.query([ank])[1]],len(m.vertices),0);dazu(m.vertices,m.vertex_normals,m.faces,farbe,d)
def kug(p,s,n=2): m=trimesh.creation.icosphere(n);m.apply_scale(s);m.apply_translation(p);return m
R=lambda z:float(ru[abs(ru[:,2]-z)<.09][:,1].max())
ding(kug((0,R(.1)+.075,.2*vorn),(.075,.085,.035)),(0,R(.1),.1*vorn),LED*.85)      # Sattelknauf
ding(kug((0,R(-.1)+.07,-.27*vorn),(.15,.1,.035)),(0,R(-.1),-.1*vorn),LED*.85)      # Rückenlehne
ding(kug((0,R(-.1)+.035,-.04*vorn),(.13,.045,.24)),(0,R(0),0),LED*1.25)
for s in(-1,1):                                                              # Steigbügel
    b=trimesh.creation.box((.012,.42,.035));b.apply_translation((s*.335,1.05,.08*vorn));ding(b,(s*.3,1.2,.05*vorn),LED*.8)
    t=trimesh.creation.torus(.06,.011,major_sections=14,minor_sections=6);t.apply_transform(trimesh.transformations.rotation_matrix(0,(0,1,0)));t.apply_translation((s*.335,.79,.08*vorn));ding(t,(s*.3,1.2,.05*vorn),hexf('#8d949a'))
# Zaumzeug: Riemen quer zur Kopfachse
kopfm=lambda c:(c[:,2]*vorn>1.02)&(c[:,1]>1.5)
kk=X[(X[:,2]*vorn>1.12)&(X[:,1]>1.55)&(abs(X[:,0])<.12)];nas=X[np.argmax(X[:,2]*vorn)];ohr=X[(X[:,1]<2.1)&(X[:,2]*vorn>1.02)&(X[:,2]*vorn<1.2)];st_=np.array([0,2.0,1.1*vorn]);ax=np.array([0,nas[1],nas[2]])-st_;L_=np.linalg.norm(ax);ax/=L_;print('Kopf',nas.round(2),L_.round(2))
def riemen(t,b=.028,d=.011,f=LED*.75): p=st_+ax*L_*t;schale([(p-ax*b/2,ax),(p+ax*b/2,-ax)],d,f,nur=kopfm)
riemen(.7);riemen(.2)
schale([((.0,0,0),(0,0,1.)) ,(st_+ax*L_*.2,ax),(st_+ax*L_*.7,-ax),(st_+np.array([0,-.075,0])+np.cross((1,0,0),ax)*.0,np.cross((1,0,0),ax)*1.),(st_+np.array([0,-.075,0])+np.cross((1,0,0),ax)*.026,-np.cross((1,0,0),ax))],.011,LED*.75,nur=kopfm)
# Brustriemen
schale([((0,1.13,0),(0,1,0)),((0,1.17,0),(0,-1,0)),Z(.3,1)],.014,LED*.75,nur=lambda c:(c[:,1]>.9)&(c[:,2]*vorn<.95))
