import json,struct,sys,numpy as np
M='/tmp/claude-0/s/583443291793/scratchpad/modelle/tilakverse-assets/quaternius/'
class Glb:
    def __init__(s,f):
        d=open(f,'rb').read();n=struct.unpack('<I',d[12:16])[0];s.j=json.loads(d[20:20+n]);s.b=d[28+n:]
        s.names=[x.get('name') for x in s.j['nodes']]
    def acc(s,i):
        a=s.j['accessors'][i];v=s.j['bufferViews'][a['bufferView']];t={5126:'f4',5123:'u2',5121:'u1',5125:'u4'}[a['componentType']];k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
        o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride') or 0;z=np.dtype(t).itemsize*k
        if st and st!=z: return np.stack([np.frombuffer(s.b,t,k,o+st*q) for q in range(a['count'])])
        r=np.frombuffer(s.b,t,a['count']*k,o).reshape(a['count'],k);return r
if __name__=='__main__':
    U=Glb(M+'universal-animation-library/Unreal-Godot/UAL1.glb');V=Glb(M+'universal-animation-library-2/Unreal-Godot/UAL2.glb');F=Glb(M+'universal-animation-library-2/Female Mannequin/Unreal-Godot/Mannequin_F.glb')
    for g in(U,V,F):
        s=g.j['skins'][0];print(len(s['joints']),[g.names[i] for i in s['joints']][:4],[ (n.get('name'),n.get('scale'),n.get('rotation'),n.get('translation')) for n in g.j['nodes'] if 'mesh' in n or n.get('name') in('Armature','root','pelvis')])
        for k in('thigh_l','upperarm_l','Head','spine_02'): print(k,g.j['nodes'][g.names.index(k)].get('translation'))
    for g in(U,V):
        for a in g.j['animations']:
            if a['name'] in 'Idle_Loop Idle_LookAround_Loop Idle_Talking_Loop Walk_Loop Jog_Fwd_Loop Walk_Carry_Loop TreeChopping_Loop Mining_Loop Farm_Harvest Farm_PickingTree Farm_PlantSeed Fixing_Kneeling Fish_OH_Idle_Loop Sword_Attack Sword_Regular_Combo Sword_Regular_A Sword_Light_Combo Sword_Idle Idle_Shield_Loop Bow_Aim_Neutral Bow_Shoot Bow_Notch OverhandThrow Death01 Death02 Interact Walk_Fwd_Loop'.split():
                print(a['name'],round(max(g.acc(q['input']).max() for q in a['samplers']),2),{q.get('interpolation') for q in a['samplers']},len(a['channels']))
