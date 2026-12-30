# How the Folded One moves: on all fours, low when angry, and he jumps. Same rules as motion.py (written once, for Java and Bedrock). Change it here only.
# Every limb is aimed at the spot its hand or foot has to be: "aim" points it there, then it folds in two about an axis turned sideways, so elbows and knees stick out.
# His back is two parts, torso (hips) and chest (shoulders), that move against each other like a cat's.
# tw: how much of his stepping is turning on the spot, -1 (left) to 1 (right): then hands and feet step round him instead of forward. lg: only Bedrock, degrees his body is still behind.
# Inputs as in motion.py, but c is not a block (he carries none): it is how far he is into a jump (0-1).
from motion import IN,S,C,sm,SHOWN as SH_
import motion
SIZE=.86; STROLL=.5; T_=14.0; LEG=11.0; ARM=10.8
WALK,RUNS=9.2,30.9        # ground covered while a foot is down, as a share of a stride: calm and at a run
CLASS='Crawl'; STRIDE=f'2 * ({WALK} + ({RUNS} - {WALK}) * u) / 16'; PER=lambda: f'2 / (({WALK} + {RUNS-WALK:g} * variable.u) * {SIZE})'
PACE=(5.5,.09); ROUND=22; DUTY=.66; TURN=f'{2*ROUND} / ({DUTY} * (1 - u) + 0.34 * u)'
HIP=(0,14,8); MID=(0,14,1); SHO=(0,15.6,-5.4); HEAD=(0,17.6,-9.2)
SHOWN={k:v.replace('o >','ow >') for k,v in SH_.items()}
def lines():
    L=lambda a,b,by='aq': f'({a} + {b-a:g} * {by})'
    out=[('e','math.clamp(w * 3, 0, 1)'),('oq','math.clamp((w - 0.35) / 0.5, 0, 1)'),('o','oq * oq * (3 - 2 * oq)'),('v','math.clamp((w - 0.1) / 0.8, 0, 1)'),('aq','v * v * (3 - 2 * v)'),('j','c * c * (3 - 2 * c)'),('n','1 - j'),
      # the bite: he shoots forward on planted hands and feet (lu), mouth wide open (op), it snaps shut (bt), he shakes what he has got (sk), lets go and draws back
      ('ks','math.max(k, 0 - k)'),('la','math.clamp(ks / 0.2, 0, 1)'),('lb','math.clamp((ks - 0.58) / 0.42, 0, 1)'),('lu',f"{sm('la')} * (1 - {sm('lb')}) * (1 - 0.7 * j)"),('bt','math.clamp((ks - 0.13) / 0.1, 0, 1) * (1 - math.clamp((ks - 0.62) / 0.3, 0, 1))'),('op','math.clamp(ks / 0.1, 0, 1) * math.clamp((0.24 - ks) / 0.1, 0, 1)'),('sk',f"{S('(ks - 0.13) * 1500')} * bt * lu"),('ow','o * (1 - bt)'),
      ('ez','m * (1 - u)'),('gal','m * u * n'),('tg','math.atan2(gs, 16) * n'),('d',f"{DUTY} * (1 - u) + 0.34 * u"),('amp',f'({WALK} + {RUNS-WALK:g} * u) * d * m * (1 - math.max(tw, 0 - tw))'),('ta',f'{ROUND} * tw * m * n'),('id','(1 - m) * n * (1 - 0.6 * w)'),
      ('th',f"(6.8 - 26.3 * aq + 10 * aq * u + 11 * lu) * n + 8 * j + 7 * {S('p * 360 + 60')} * gal + tg"),('ps',f"8 * {C('p * 360')} * ez - 5 * tw * m"),('pc',f"10 * {S('p * 360')} * ez - 11 * tw * m + 6 * sk + 2 * {S('t * 27')} * id"),
      ('ro',f"4.5 * {C('p * 360 - 119')} * ez + 1.5 * {S('t * 33')} * id"),('rc',f"8 * {C('p * 360 - 209')} * ez - 2 * {S('t * 33')} * id"),('ar',f"(5 - 3 * aq + 1.4 * {S('t * 75')}) * n * (1 - u)"),('t1','th + ar'),('t2','th - ar'),
      ('hx',f"1.1 * {C('p * 360 - 119')} * ez + 0.8 * {S('t * 33')} * id"),('hh',f"14 - 0.4 * aq + 3 * j + 0.7 * {C('p * 720')} * ez + (1 + 1.3 * {C('p * 360')}) * gal + 0.25 * {S('t * 75')} + 1.5 * lu + 0.25 * gs * n"),('hz','8 + aq - 6.5 * lu'),
      *[(a+e,f) for a,o,t,y,z in(('m',('hx','hh','hz'),'t1','ps','ro'),('s',('mx','my','mz'),'t2','pc','rc')) for e,f in(('x',f"{o[0]} - {T_/2:g} * {C(t)} * {S(y)} * {C(z)} - {T_/2:g} * {S(t)} * {S(z)}"),('y',f"{o[1]} - {T_/2:g} * {C(t)} * {S(y)} * {S(z)} + {T_/2:g} * {S(t)} * {C(z)}"),('z',f"{o[2]} - {T_/2:g} * {C(t)} * {C(y)}"))],
      ('ny','(2.6 - 3.8 * aq + 1.6 * aq * u + 2.6 * lu) * n + 1.4 * j'),('nz','0 - 3.6 - 2.4 * aq * n - 0.6 * j - 1.2 * lu')]
    for q,g in(('r',1),('l',-1)):
        for b in('f','h'): # foot, hand: where it has to be
            i=b+q; ph={'fr':'0','fl':'0.5 - 0.4 * u','hr':'0.75 - 0.25 * u','hl':'0.25 + 0.35 * u'}[i]; st={'fr':-2,'fl':2,'hr':-1.1,'hl':1.1}[i]; z=f'z{i}'
            walk=f"({z} * {z} * (6 - 4 * {z}) - 1 - 2 * (1 - d) / d * {z} * (1 - {z}) * (1 - 2 * {z}))"
            out+=[(f'q{i}',f'math.mod(p + {ph}, 1)'),(z,f'math.clamp((q{i} - d) / (1 - d), 0, 1)'),(f's{i}',f"q{i} < d ? 1 - 2 * q{i} / d : {walk} * (1 - u) - {C(f'{z} * 180')} * u"),(f'u{i}',f"{S(f'{z} * 180')} * m")]
            turned=lambda X,Z: [(f'ix{i}',X),(f'iz{i}',Z),(f't{i}',f'ta * s{i}'),(f'x{i}',f"ix{i} * {C(f't{i}')} - iz{i} * {S(f't{i}')}"),(f'w{i}',f"ix{i} * {S(f't{i}')} + iz{i} * {C(f't{i}')}")]
            if b=='f': out+=[*turned(f"{g} * ({L(3.9,5.4)} * n + 3.7 * j)",f"(7.4 + 0.6 * aq - amp * s{i} + ({st}) * (1 - m)) * n + 27 * j"),(f'y{i}',f"(1 + u{i} * ((3.8 - 1.6 * aq) * (1 - u) + 3.2 * u) + {'ga' if g>0 else 'gb'}) * n + 8 * j")]
            else:
                X=f"{g} * ((4.8 + 3.2 * aq - 2.5 * aq * u) * n + 7.5 * j)"; Y=f"(1 + u{i} * ((4.4 - 2 * aq) * (1 - u) + 3.4 * u) + {'gc' if g>0 else 'gd'}) * n + 14.5 * j"; Z=f"(0 - 8.4 - 2.2 * aq + 2 * aq * u - amp * s{i} + ({st}) * (1 - m)) * n - 21 * j"
                out+=turned(X,Z); X,Z=f'x{i}',f'w{i}'
                out+=[(f'y{i}',Y)]
            side,A,o=(2.2,LEG,('hx','hh - 0.2','hz')) if b=='f' else (4.2,ARM,('sx','sy','sz'))
            out+=[*(lambda y,z: [(f'a{i}',f"{o[0]} + {g*side} * {C(y)} * {C(z)}"),(f'b{i}',f"{o[1]} + {g*side} * {C(y)} * {S(z)}"),(f'c{i}',f"{o[2]} - ({g*side}) * {S(y)}")])(*(('ps','ro') if b=='f' else ('pc','rc'))),(f'dx{i}',f'x{i} - a{i}'),(f'dy{i}',f'y{i} - b{i}'),(f'dz{i}',f'w{i} - c{i}'),
                  (f'l{i}',f'dx{i} * dx{i} + dy{i} * dy{i}'),(f'r{i}',f'math.sqrt(l{i} + dz{i} * dz{i})'),(f'al{i}',f'math.atan2(0 - dz{i}, math.sqrt(l{i}))'),(f'ga{i}',f'math.atan2(dx{i}, 0 - dy{i})'),(f'be{i}',f'math.acos(math.clamp(r{i} / {2*A:g}, 0, 1))')]
    return out
def angles():
    off=lambda e,r: f'{e} - ({r})'; free='(1 - w)'
    A={'root':[0,'lg',0,0,'gh',0],'torso':['t1','ps','ro','hx','hh - 14','hz - 8'],'chest':['t2','pc','rc','mx','my - 14','mz - 1'],'neck':['math.atan2(ny, 0 - nz)','pc * 0.4',0,'sx','sy - 15.6','sz + 5.4'],
       'head':[f'0 - 4 - 3 * aq * n + 9 * j + 14 * op + 3 * lu - 9 * bt * lu - math.clamp(hp, -35, 35) * 0.6 + {S("t * 720")} * 1.1 * w + 3 * {S("p * 720 + 40")} * ez',f'0 - hy * 0.8 + {S("t * 22")} * 9 * {free} - 3 * {S("p * 360")} * ez + 17 * sk',f'(4 + {S("t * 31")} * 4) * {free} + 3.5 * {C("p * 360 - 209")} * ez + 15 * sk','sx','sy + ny - 18.2','sz + nz + 9'],'jaw':['8 * ow + 12 * op',0,0,0,'0 - 4.4 * ow - 0.6 * op',0]}
    for q,g in(('r',1),('l',-1)):
        for b,up,lo,end,rest,swiv in(('f','leg_','shin_','foot_',(2.2,13.8,8),f'{-g} * (23 + 22 * aq)'),('h','arm_','fore_','hand_',(4.2,15.6,-5.4),f'{-g} * (99 - 32 * aq)')):
            i=b+q; A['aim_'+up+q]=[f'al{i}',0,f'ga{i}',off(f'a{i}',g*rest[0]),off(f'b{i}',rest[1]),off(f'c{i}',rest[2])]; A[up+q]=[f'be{i}',swiv,0]; A[lo+q]=[f'0 - 2 * be{i}',0,0]
            ex,ez=(3.9,7.4) if b=='f' else (4.8,-8.4); at=[off(f'x{i}',g*ex),f'y{i} - 1',off(f'w{i}',ez)]; tip=f'0 - 30 * u{i} * n - 48 * j' if b=='f' else f'0 - (36 - 14 * u) * u{i} * n - 14 * j'
            for e in((end,) if b=='f' else ('hand_','claw_')): A[e+q]=[tip,f'0 - t{i}',0,*at]
    A['held']=[0,0,0]; return A
def scales(): return {**motion.scales(),'maw':[1,'math.max(0.02, ow)',1],'strands':[1,'math.max(0.02, ow)',1]}
