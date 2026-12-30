# How the Unraveled One moves: he floats, always. No legs, no feet: his body thins out into a tail that waves behind him, and calm he slowly blows away.
# Angry, his ash rushes back: he is whole, leans in, and one hand reaches out. Same rules as motion.py (written once, for Java and Bedrock). Change it here only.
# Inputs as in motion.py. He carries no blocks (c does nothing) and does not count steps: he moves by the clock.
from motion import IN,S,C,swipes,SHOWN as SH_
import motion
SIZE=.9; STROLL=.6; CLASS='Ghost'; STRIDE='2'; PER=lambda: '0.5'
TAIL=6; SEG=4.5; HIP=(0,26,0)
MOTES=[(-4.2,38.6,1.2),(-3.6,37.2,1.8),(-4.6,38.9,.6),(-2.2,46.2,2.6),(-1.4,48,2.4),(-2.8,33,1.8),(-5.4,27.4,1.4),(-2.2,29,1.8)]     # where the loose ash comes off: shoulder, back of the head, one side
SHOWN={**SH_,**{f'ash_{i}':f'z{i} > 0.02' for i in range(len(MOTES))}}
WHOLE=[f'ash_{i}' for i in range(len(MOTES))]
def lines():
    out=[('e','math.clamp(w * 3, 0, 1)'),('oq','math.clamp((w - 0.35) / 0.5, 0, 1)'),('o','oq * oq * (3 - 2 * oq)'),('v','math.clamp(w / 0.8, 0, 1)'),('aq','v * v * (3 - 2 * v)'),('cq','1 - aq'),*swipes(.06,.26,.54),
         ('lean','(7 + 7 * m) * cq + (14 + 10 * m + 5 * u) * aq'),('bob',f"5.6 + 1.2 * aq + {S('t * 80')} * (1.5 - 0.4 * aq) * (1 - 0.5 * lw) - 5.2 * lw")]
    for i in range(len(MOTES)): out+=[(f'g{i}',f'math.mod(t * {.26+.03*(i%3):g} + {i*.381%1:.3f}, 1)'),(f'z{i}',f'math.clamp((g{i} - 0.08) * 7, 0, 1) * math.clamp((0.92 - g{i}) * 3, 0, 1) * (1 - 0.5 * g{i}) * cq * cq')]    # nothing to see at the moment it starts over
    return out
def angles():
    mix=lambda calm,mad: f'(({calm}) * cq + ({mad}) * aq)'
    A={'root':[0,0,0,f"{S('t * 53')} * 0.7 * cq",'bob',0],'body':['0 - lean - 12 * qk',f"{S('t * 47')} * 3 * cq + 32 * qs",f"{S('t * 53 + 30')} * 2 * cq"],
       'head':[f'lean * 0.85 - 3 + 8 * qk - math.clamp(hp, -35, 35) * 0.6 + {S("t * 720")} * 1.1 * w',f'0 - hy * 0.8 - 25 * qs + {S("t * 22")} * 7 * (1 - w)',f'(7 + {S("t * 31")} * 3) * (1 - w)'],'jaw':['8 * o',0,0,0,'0 - 4.4 * o',0],'held':[0,0,0]}
    for i in range(TAIL): # a wave runs down the tail; the lower, the wider
        a=(2.2+i*1.5); first=f'0 - lean * 0.9' if i==0 else f'0 - {1.2+.9*i:g} * (1 + 0.7 * m + 0.5 * u)'
        A[f'tail_{i}']=[f"{first} - 6 * lw + {S(f't * 95 - {i*52}')} * {a:g}",f"{S(f't * 61 - {i*40}')} * {i*2:g}",f"{S(f't * 71 - {i*48}')} * {a*.8:g}"]
    for q,s_ in(('r',1),('l',-1)):
        w1=S(f't * 80 - {70 if s_>0 else 110}')
        path=lambda base,swept: f'(({base}) * (1 - hb{q}) + ({swept}) * hb{q})'
        up,out,fo,fz=(47,20,52,-22) if s_>0 else (-20,27,56,-26)
        A['arm_'+q]=[mix(f'0 - 13 + {w1} * 3 - 5 * m',path(f'{up} + {w1} * 2.5',f"8 + 30 * sa{q} + 62 * (0.5 - 0.5 * {C(f'sa{q} * 360')})")),0,mix(f'{s_} * (6 + {w1} * 1.2)',f'{s_} * '+path(f'{out}',f'112 - 150 * sa{q}'))]
        A['fore_'+q]=[mix(f'13 + {w1} * 4',path(f'{fo} + {w1} * 2',f"38 - 8 * sb{q} - 26 * (0.5 - 0.5 * {C(f'sb{q} * 360')})")),0,mix(f'{s_} * -3',f'{s_} * '+path(f'{fz}',f'34 - 34 * sb{q}'))]
        for h in('hand_','claw_'): A[h+q]=[mix(f'0 - 4 + {w1} * 5',path('0 - 22' if s_>0 else '12',f"10 + 34 * sc{q} - 44 * (0.5 - 0.5 * {C(f'sc{q} * 360')})")),0,0]
    for i,(x,y,z) in enumerate(MOTES):
        A[f'ash_{i}']=[f'g{i} * {130+20*i}',f'g{i} * {(-1)**i*(90+15*i)}',0,f'g{i} * {-2.5-1.5*(i%3):g} * cq',f'g{i} * {5+2.5*(i%4):g} * cq * (1 - 0.8 * lw)',f'g{i} * ({13+2*(i%3)} + 6 * m) * cq']
    return A
def scales(): return {**motion.scales(),**{f'ash_{i}':[f'math.max(0.01, z{i})']*3 for i in range(len(MOTES))}}
