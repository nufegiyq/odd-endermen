# How the endermen move, written ONCE. bedrock.py puts it in the Bedrock pack, java() writes it out as plug/src/enders/Gait.java. Change it here only.
# Positive x swings a hanging limb forward and tips a head up; front is -z, his right is +x.
# Inputs: t seconds, p how far through a stride (0-1), m walking (0-1), u running (0-1), w stared at (0-1), c carrying a block (0-1), k striking: how far through a hit (0-1), above 0 with the right hand, below 0 with the left, hy/hp where he looks.
# On blocks (Steps.java): gh only Bedrock, his body over where the game has him; gs shoulders over hips; ga gb gc gd right foot, left foot, right hand, left hand over his body.
# lw: how low the ceiling is, from 0 (3.85 blocks or more) to 1 (3 blocks): his arms go out instead of up. ROOF is used by Body.java.
IN='t p m u w c k hy hp tw lg gh gs ga gb gc gd lw'.split()
ROOF=(3.85,3.0)
SIZE=.9                    # drawn 53 high; the game lets him walk under a 3 block ceiling, so he must stay just under 3
A_=13.6; H=27.0; LIFT=3.3  # thigh and shin, hip above ankle, how high a foot comes up
REACH,CLOSER=8.5,-1.5      # how far a foot goes in front of the hip; further at a run
GROUND,RUN=.6,.3           # the share of a stride each foot is on the ground, and how much less at a run
TOE,HEEL=4.0,.9
ROUND=24                   # how far round a foot stays down on each side when he turns on the spot, degrees
PACE=(8.5,.12)             # how fast he turns, degrees a tick, and how much faster for each degree beyond 35 (also in Body.java)
STROLL=.64                 # how fast he wanders, as a share of the game's own; his speed goes with the square of it
S=lambda q: f'math.sin({q})'
C=lambda q: f'math.cos({q})'
HIT=18                     # ticks one hit takes from start to rest (Body.java reads it, bedrock.py too)
sm=lambda x: f'{x} * {x} * (3 - 2 * {x})'
def swipes(wind,late,length=.4): # one clawing arm: s? is how far it has swept (a upper arm, b forearm after it, c hand last), hb? how much the arm is busy with it. They come back by another way than they went
    out=[('ks','math.max(k, 0 - k)'),('qa',f'math.clamp(ks / {wind+.25:g}, 0, 1)'),('qb','math.clamp((ks - 0.5) / 0.5, 0, 1)'),('qk',f"{sm('qa')} * (1 - {sm('qb')})"),('qs','k < 0 ? 0 - qk : qk')]
    for q,g in(('r','k'),('l','0 - k')):
        out+=[(f'k{q}',f'math.clamp({g}, 0, 1)'),(f'ia{q}',f'math.clamp(k{q} / {late}, 0, 1)'),(f'ib{q}',f'math.clamp((k{q} - 0.55) / 0.45, 0, 1)'),(f'hb{q}',f"{sm('ia'+q)} * (1 - {sm('ib'+q)})")]
        for n,d in(('a',0),('b',.09),('c',.18)): out+=[(f'v{n}{q}',f'math.clamp((k{q} - {wind+d:g}) / {length}, 0, 1)'),(f's{n}{q}',sm(f'v{n}{q}'))]
    return out
def lines():
    a=A_; out=[('e','math.clamp(w * 3, 0, 1)'),('oq','math.clamp((w - 0.35) / 0.5, 0, 1)'),('o','oq * oq * (3 - 2 * oq)'),('v','math.clamp((w - 0.2) / 0.8, 0, 1)'),('aq','v * v * (3 - 2 * v) * (1 - c)'),('cq','c * c * (3 - 2 * c)'),*swipes(0,.16,.54),
        ('on','1 - math.max(tw, 0 - tw)'),('ta',f'{ROUND} * tw * m'),('id','(1 - m) * (1 - 0.7 * w)'),
        ('reach',f'({REACH} + {-CLOSER} * u) * on'),('d',f'{GROUND} - {RUN} * u'),('ez','m * (1 - u)'),
        ('drop',f"0.4 + m * ((1.2 + 0.7 * {C('p * 720 - 36')}) * (1 - u) + (2 + 0.3 * {C('p * 720')}) * u) + 1.2 * qk + 0.3 * aq + 0.9 * lw"),('sway',f"{S('p * 360 - 18')} * ez"),('rx',f"0 - 1.1 * sway + 0.9 * {S('t * 27')} * id")]
    for q,ph,st,g in(('l',0,.4,-1),('r',.5,-.4,1)):
        z=f'z{q}'; walk=f"({z} * {z} * (6 - 4 * {z}) - 1 - 2 * (1 - d) / d * {z} * (1 - {z}) * (1 - 2 * {z}))"      # the foot leaves and meets the ground at the speed of the ground
        out+=[(f'q{q}',f'math.mod(p + {ph}, 1)'),(z,f'math.clamp((q{q} - d) / (1 - d), 0, 1)'),(f'f{q}',f"q{q} < d ? 1 - 2 * q{q} / d : {walk} * (1 - u) - {C(f'{z} * 180')} * u"),
          (f'tip{q}',f"q{q} < d ? 26 * math.clamp((q{q} / d - 0.7) / 0.3, 0, 1) - 12 * math.clamp(1 - q{q} / d / 0.16, 0, 1) : 26 * math.clamp(1 - {z} / 0.5, 0, 1) - 12 * math.clamp(({z} - 0.5) / 0.5, 0, 1)"),(f'g{q}',f'tip{q} * ez * on'),
          (f'l{q}',f"{LIFT} * m * (1 + u) * {S(f'{z} * 180')} + math.max({TOE} * {S(f'g{q}')}, 0 - {HEEL} * {S(f'g{q}')})"),
          # where the foot has to be, seen from his middle: forward, and round him when he turns
          (f'x{q}',f"reach * f{q} * m + {TOE} * (1 - {C(f'math.max(0, g{q})')}) + ({st}) * (1 - m)"),(f't{q}',f'ta * f{q}'),(f'i{q}',f'{g} * (1.9 + 1.3 * aq * (1 - u) + 0.9 * (1 - on) * m)'),
          (f'fx{q}',f"i{q} * {C(f't{q}')} + x{q} * {S(f't{q}')} - {g*1.9} - rx"),(f'fz{q}',f"x{q} * {C(f't{q}')} - i{q} * {S(f't{q}')}"),(f'y{q}',f"{H} - drop - l{q} - {'ga' if g>0 else 'gb'}"),
          # the leg turns with the foot (r), then leans sideways (s) until it is over the spot, then the knee does the rest
          (f'r{q}',f"fz{q} / {C(f't{q}')}"),(f'j{q}',f"r{q} * {S(f't{q}')}"),(f'u{q}',f'math.sqrt(math.max(1, fx{q} * fx{q} + y{q} * y{q} - j{q} * j{q}))'),(f's{q}',f'math.atan2(fx{q}, y{q}) - math.atan2(j{q}, u{q})'),
          (f'n{q}',f'math.min({2*a-.02:g}, math.sqrt(r{q} * r{q} + u{q} * u{q}))'),
          (f'b{q}',f'180 - math.acos(math.clamp(({2*a*a:g} - n{q} * n{q}) / {2*a*a:g}, -1, 1))'),(f'h{q}',f'math.atan2(r{q}, u{q}) + b{q} / 2')]
    return out
def mix3(calm,mad,held): return f'(({calm}) * (1 - aq) * (1 - cq) + ({mad}) * aq * (1 - cq) + ({held}) * cq)'
def angles(): # bone -> [x,y,z, shift x,y,z]
    c1=C('p * 360'); free='(1 - w)'; b1=S('t * 50'); late=lambda d: C(f'p * 360 - {d}')
    A={'root':[0,'lg',0,'rx','gh - drop',0]}
    for q in'rl': A['leg_'+q]=[f'h{q}',f'0 - t{q}',f's{q}']; A['shin_'+q]=[f'0 - b{q}',0,0]; A['foot_'+q]=[f'b{q} - h{q} - g{q}',0,f'0 - s{q}']
    A['hips']=[0,f'0 - {c1} * 9 * ez',f'3 * sway']
    # his back is two parts: the waist goes with the hips, the chest against them. Angry he rears up; at a run he leans into it
    lean='(0 - 1.5 * m * (1 - u) - 15 * u * m + 6 * aq * (1 - u) - 17 * qk)'; tw1=f'(0 - {c1} * 3 * ez + 5 * tw * m + 9 * qs)'; tw2=f'({late(12)} * (10 - 5 * u) * m - 16 * tw * m + 2.5 * {S("t * 27 - 50")} * id + 24 * qs)'
    A['body']=[f'{lean} * 0.45 + {b1} * 0.4 + 1.2 * {C("p * 720 - 60")} * ez',tw1,f'2.4 * sway - 1.4 * {S("t * 27")} * id']
    A['chest']=[f'{lean} * 0.55 + {b1} * 0.8 - 1.5 * {C("p * 720 - 100")} * ez',tw2,f'0 - 3.4 * {S("p * 360 - 40")} * ez + 1.8 * {S("t * 27 - 30")} * id']
    A['head']=[f'0 - 3 + 9 * u * m + 10 * qk - 5 * aq * (1 - u) - math.clamp(hp, -35, 35) * 0.6 + {S("t * 720")} * 1.1 * w + 2.4 * {C("p * 720 - 150")} * ez',f'0 - hy * 0.8 - ({tw1} + {tw2}) * 0.75 + {S("t * 22")} * 7 * {free}',f'(8 + {S("t * 31")} * 2) * {free} + 2.2 * {S("p * 360 - 80")} * ez']     # calm: his head hangs to one side
    A['jaw']=['8 * o',0,0,0,'0 - 4.4 * o',0]
    for q,s_ in(('r',1),('l',-1)):
        n=0 if s_>0 else 180; sw=lambda amp,d: f"{C(f'p * 360 - {d+n}')} * {amp} * m"                    # each arm against its own leg; the forearm and then the hand come after it, as if they hung there
        slow=lambda sp,d: S(f't * {sp} + {d+(70 if s_>0 else 0)}')                # raised, his arms are never quite still and never quite together
        path=lambda base,swept: f'(({base}) * (1 - hb{q}) + ({swept}) * hb{q})'                          # from where the arm is held, down across him, and back up on the outside
        A['arm_'+q]=[mix3(f"0 - 3.6 + {sw('(15 + 7 * u)',8)} - 16 * u * m + 1.5 * {S(f't * 41 + {n}')} * id",path(f"4 + 40 * lw + (8 - 14 * lw) * u + {sw(7,8)} + {slow(110,0)} * 3",f"4 + 36 * sa{q} + 63 * (0.5 - 0.5 * {C(f'sa{q} * 360')})"),'0 - 34.5'),0,mix3(f'{s_} * (2.6 + {b1} * 0.6)',f'{s_} * '+path(f'122 - 68 * lw + {slow(95,30)} * 4',f'122 - 68 * lw - (150 - 68 * lw) * sa{q}'),f'{s_} * 3.4')]
        A['fore_'+q]=[mix3(f"12 + 9 * m + {sw('(9 - 3 * u)',50)} * (1 - u)",path(f"24 + 46 * lw + {slow(110,50)} * 4",f"24 + 21 * sb{q} - 25 * (0.5 - 0.5 * {C(f'sb{q} * 360')})"),'123.5'),0,mix3(f'{s_} * -1.5',f'{s_} * '+path(f'62 - 82 * lw + {slow(95,80)} * 4',f'(62 - 82 * lw) * (1 - sb{q})'),0)]
        for h in('hand_','claw_'): A[h+q]=[mix3(f"0 - 4 + {sw(9,95)} * (1 - u)",path(f"38 - 72 * lw + {slow(130,0)} * 7",f"38 + 22 * sc{q} - 62 * (0.5 - 0.5 * {C(f'sc{q} * 360')})"),'8'),f'{s_} * 90 * cq',0]     # carrying: a quarter turn, palms on the sides of the block, fingers along it. Angry: hooked over like claws
    A['held']=[0,0,0]
    return A
def scales(): return {'eyes':[1,'math.max(0.02, e)',1],'maw':[1,'math.max(0.02, o)',1],'strands':[1,'math.max(0.02, o)',1]}
SHOWN={'eyes':'w > 0','lids':'w <= 0','maw':'o > 0.02','strands':'o > 0.02','hand_r':'aq < 0.4','hand_l':'aq < 0.4','claw_r':'aq >= 0.4','claw_l':'aq >= 0.4'}
CLASS='Gait'; TURN=f'{2*ROUND} / ({GROUND} - {RUN} * u)'; STRIDE=f'2 * ({REACH} - ({CLOSER}) * u) / ({GROUND} - {RUN} * u) / 16'; PER=lambda: f'({GROUND} - {RUN} * variable.u) * 2 / ({REACH} - ({CLOSER}) * variable.u) / {SIZE}'
def java(Q=None):
    import re,sys; Q=Q or sys.modules[__name__]; own=Q.CLASS=='Gait'
    j=lambda e: re.sub(r'(?<![\w.])(\d+)(?![\w.])',r'\1d',str(e)).replace('math.','M.')
    o=['package enders;','import java.util.*;','/** WRITTEN BY motion.py, crawl.py and ghost.py. Do not edit: change those and run build.sh. */',f'final class {Q.CLASS} {{ static final double STROLL = {Q.STROLL}; static final int HIT = {HIT}; static final double OPEN = {ROOF[0]}, LOW = {ROOF[1]}; /** blocks to a whole stride */ static double stride(double u) {{ return {Q.STRIDE}; }}'+(f' /** degrees to a whole stride when he turns on the spot */ static double turn(double u) {{ return {Q.TURN}; }}' if hasattr(Q,'TURN') else '')]
    if own: o.append(f"    record In({', '.join('double '+n for n in IN)}) {{}}")
    o+=['    private static final class M { static double sin(double a) { return Math.sin(Math.toRadians(a)); } static double cos(double a) { return Math.cos(Math.toRadians(a)); } static double acos(double a) { return Math.toDegrees(Math.acos(a)); } static double atan2(double a, double b) { return Math.toDegrees(Math.atan2(a, b)); } static double sqrt(double a) { return Math.sqrt(a); } static double min(double a, double b) { return Math.min(a, b); } static double max(double a, double b) { return Math.max(a, b); } static double clamp(double a, double l, double h) { return Math.max(l, Math.min(h, a)); } static double mod(double a, double b) { return a % b; } }',
       '    /** x y z in degrees, shift x y z, size x y z, 1 if it is to be seen */','    static Map<String, double[]> of(Gait.In s) {',f"        double {', '.join(f'{n} = s.{n}()' for n in IN)}; Map<String, double[]> o_ = new HashMap<>();"]
    o+=[f'        double {n} = {j(e)};' for n,e in Q.lines()]
    A=Q.angles(); Z=Q.scales()
    for b in list(A)+[n for n in list(Z)+['lids'] if n not in A]:
        a=(list(A.get(b,[]))+[0]*6)[:6]+list(Z.get(b,[1,1,1])); o.append(f'        o_.put("{b}", new double[]{{{", ".join(j(q) for q in a)}, {j(Q.SHOWN[b])+" ? 1 : 0" if b in Q.SHOWN else 1}}});')
    return '\n'.join(o+['        return o_;','    }','}'])+'\n'
