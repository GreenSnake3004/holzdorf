# Fasst die gebackenen Modelle zu baeume.js zusammen
import json,os,sys
B={};F={}
for n in('eiche','linde','tanne','fels1','stumpf','stammholz'):
    if not os.path.exists(n+'.json'): continue
    d=json.load(open(n+'.json'))
    for k,v in(('bild','baum_'+n),('rinde','rinde_'+n),('relief','rinde_'+n+'_r')):
        if k in d: F[v]=d.pop(k)
    B[n]=d
s='// Echte Bäume und Steine von Poly Haven (CC0), auf wenige Flächen umgebacken mit werkstatt/baum.py. Nicht von Hand ändern.\nwindow.BAEUME = '+json.dumps(B,separators=(',',':'))+';\nObject.assign(window.FOTOS ||= {}, '+json.dumps(F,separators=(',',':'))+');\n'
open('/home/user/holzdorf/baeume.js','w').write(s); print(len(s)//1024,'KB',list(B),list(F))
