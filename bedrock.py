# The Bedrock half of the pack. The movement itself comes from motion.py, the same as on the Java side.
import re,motion
def molang(e,names): # t -> query.life_time, everything else -> variable.name
    e=str(e); return re.sub(r'(?<![\w.])([a-z]\w*)(?![\w.(])',lambda q: 'query.life_time' if q[1]=='t' else 'variable.'+q[1] if q[1] in names else q[1],e)
VERSION=[0,5,2]
def turning(pre,Q): # those with legs: the body follows at a pace the limbs can keep up with, and the stepping is shared between going on and turning round. The same as in Body.java
    out=[q for q in pre if not q.startswith(('variable.p =','variable.m =','variable.was ='))]
    return out+["variable.lg = query.life_time < 0.3 ? 0 : math.min_angle(query.body_y_rotation - variable.by);",f"variable.dy = math.clamp(variable.lg * math.min(1, query.delta_time * 9), 0 - ({Q.PACE[0]*20:g} + 90 * variable.w + 200 * variable.u + math.max(0, math.abs(variable.lg) - 35) * {Q.PACE[1]*20:g}) * query.delta_time, ({Q.PACE[0]*20:g} + 90 * variable.w + 200 * variable.u + math.max(0, math.abs(variable.lg) - 35) * {Q.PACE[1]*20:g}) * query.delta_time);",
      "variable.lg = variable.lg - variable.dy;","variable.by = query.body_y_rotation - variable.lg;",f"variable.go = math.max(0, query.modified_distance_moved - variable.was) * {Q.PER()};","variable.was = query.modified_distance_moved;",f"variable.ro_ = math.abs(variable.dy) / ({Q.TURN.replace(' u',' variable.u')});",
      "variable.tw = variable.tw + ((variable.dy < 0 ? -1 : 1) * variable.ro_ / (variable.go + variable.ro_ + 0.00001) - variable.tw) * math.min(1, query.delta_time * 8);",
      "variable.m = variable.m + (math.max(math.min(query.modified_move_speed * 6.0, 1.0), math.min(1, math.abs(variable.dy) / math.max(0.001, query.delta_time) / 24)) - variable.m) * math.min(1, query.delta_time * 8);","variable.p = math.mod(variable.p + variable.go + variable.ro_, 1);"]
def motes(): # purple motes for the angry Unraveled One: the same look, number and life as the game's own on Java
    return {"format_version":"1.10.0","particle_effect":{"description":{"identifier":"oddenders:motes","basic_render_parameters":{"material":"particles_alpha","texture":"textures/particle/particles"}},"components":{
      "minecraft:emitter_local_space":{"position":False,"rotation":False},"minecraft:emitter_rate_steady":{"spawn_rate":60,"max_particles":240},"minecraft:emitter_lifetime_looping":{"active_time":1},
      "minecraft:emitter_shape_box":{"offset":[0,0,0],"half_dimensions":[0.35,1.25,0.35],"direction":["math.random(-1, 1)","math.random(0.5, 2)","math.random(-1, 1)"]},
      "minecraft:particle_initial_speed":"math.random(0.1, 0.4)","minecraft:particle_lifetime_expression":{"max_lifetime":"math.random(2, 3)"},"minecraft:particle_motion_dynamic":{"linear_acceleration":[0,0.12,0]},
      "minecraft:particle_appearance_billboard":{"size":["(variable.particle_random_2 * 0.02 + 0.05) * (1 - variable.particle_age / variable.particle_lifetime)"]*2,"facing_camera_mode":"lookat_xyz","uv":{"texture_width":128,"texture_height":128,"uv":["math.floor(variable.particle_random_1 * 7.99) * 8",0],"uv_size":[8,8]}},
      "minecraft:particle_appearance_tinting":{"color":["variable.particle_random_3 * 0.6 + 0.4","(variable.particle_random_3 * 0.6 + 0.4) * 0.3","(variable.particle_random_3 * 0.6 + 0.4) * 0.9",1]}}}}
SPOTS=dict(hip='ch',sho='cs',fa='ca',fb='cb',fc='cc',fd='cd')
def ground(P,Q): # steps on blocks: the plugin sends heights in the world (counted in sixteens, -1 means none), here they become heights over where this player's game has him. Also keeps his stride in time with the plugin's, so the right foot is in the air
    four=Q.CLASS=='Crawl'; k=f'{16/Q.SIZE:.5f}'; L=[f"variable.p = {P('phase')} < 0 ? variable.p : math.mod(variable.p + (math.mod({P('phase')} - variable.p + 1.5, 1) - 0.5) * math.min(1, query.delta_time * 5) + 1, 1);","variable.rf = math.mod(query.position(1) + 1024, 16);"]
    use=[n for n in SPOTS if four or n not in('fc','fd')]
    for n in use:
        c='variable.'+SPOTS[n]; o='variable.o'+SPOTS[n][1]; q=P(n)
        L+=[f"{c} = {c} < 0 ? {q} : {c};",f"{c} = {q} < 0 ? -1 : math.mod({c} + (math.mod({q} - {c} + 24, 16) - 8) * math.min(1, query.delta_time * 22) + 16, 16);",f"{o} = {c} < 0 ? 0 : (math.mod({c} - variable.rf + 24, 16) - 8) * {k};"]
    return L+["variable.gh = variable.oh;","variable.gs = variable.os - variable.oh;"]+[f"variable.g{SPOTS[n][1]} = variable.o{SPOTS[n][1]} - variable.oh;" for n in use if n[0]=='f']
def hit(on): # the same stretch of time as in Body.java: it starts when the game says he hits, and each time it is the other hand's turn
    return ["variable.sd = variable.sd == 0 ? -1 : variable.sd;",f"variable.kn = {on} && variable.kw == 0 ? 1 : 0;",f"variable.kw = {on} ? 1 : 0;","variable.sd = variable.kn > 0 ? 0 - variable.sd : variable.sd;",f"variable.kt = variable.kt > 0 ? variable.kt + query.delta_time / {motion.HIT/20:g} : 0;","variable.kt = variable.kn > 0 ? 0.01 : variable.kt;","variable.kt = variable.kt >= 1 ? 0 : variable.kt;","variable.k = variable.sd * variable.kt;"]
def write(w,told,blocks):
    P=lambda n: f"query.property('enders:{n}')"; ease=lambda n,to,by: f"variable.{n} = variable.{n} + ({to} - variable.{n}) * math.min(1, query.delta_time * ({by}));"; names_=[q[0] for q in blocks]; anims={}; rcs={}
    for look,Q,pieces in told:
        names=set(Q.IN)|{n for n,_ in Q.lines()}; tx=lambda e: molang(e,names); neg=lambda q: 0 if q==0 else f'0 - ({tx(q)})'; bones={}; one=look=='slender'
        for b,a in Q.angles().items():
            a=(list(a)+[0]*6)[:6]; b_={"rotation":[neg(a[0]),neg(a[1]),tx(a[2]) if a[2]!=0 else 0]}
            if any(q!=0 for q in a[3:]): b_["position"]=[neg(a[3]),tx(a[4]) if a[4]!=0 else 0,tx(a[5]) if a[5]!=0 else 0]
            bones[b]=b_
        for b,s in Q.scales().items(): bones.setdefault(b,{})["scale"]=[tx(q) for q in s]
        gather={}
        for s,n,mid,p in pieces: # the wind brings him in; the same numbers as Wind.java
            if n in Q.scales(): continue
            tt=f"math.clamp((variable.g - {p['late']*.45:.4f}) / 0.55, 0, 1)"; q=f'{tt} * {tt}'; gather['s_'+s]={"position":[f"{p['far']:.3f} * {q}",f"{p['up']:.3f} * {q}",f"{p['side']:.3f} * {q}"],"rotation":[f"{p['sx']:.2f} * {tt}",f"{p['sy']:.2f} * {tt}",0],"scale":f"math.max(0.01, (1 - 0.55 * {tt}) * math.min(1, (1 - {tt}) * 5))"}
        nm='' if one else '.'+look; anims[f'animation.oddenders{nm}.move']={"loop":True,"bones":bones}; anims[f'animation.oddenders{nm}.gather']={"loop":True,"bones":gather}
        third=f"variable.c = math.clamp(variable.c + ({P('block')} > 0 ? 3 : -3) * query.delta_time, 0, 1);" if one else f"variable.c = math.clamp(variable.c + ({P('leap')} ? 7 : -5) * query.delta_time, 0, 1);"
        pre=[f"variable.w = math.clamp(variable.w + ({P('angry')} ? 1.25 : -0.9) * query.delta_time, 0, 1);",third,*hit(P('strike')),f"variable.g = {P('gone')} ? 1 : math.max(0, variable.g - query.delta_time);",
             "variable.hy = math.clamp(query.target_y_rotation, -45, 45);","variable.hp = math.clamp(query.target_x_rotation, -35, 35);","variable.m = math.min(query.modified_move_speed * 6.0, 1.0);",ease('u',"math.clamp((query.modified_move_speed - 0.48) * 1.5, 0, 1)",6),
             f"variable.p = math.mod(variable.p + math.max(0, query.modified_distance_moved - variable.was) * {Q.PER()}, 1);","variable.was = query.modified_distance_moved;"]; pre=pre if not hasattr(Q,'TURN') else turning(pre,Q)+ground(P,Q); pre=pre+([] if look=='folded' else [ease('lw',P('low'),8)])+[f"variable.{n} = {tx(e)};" for n,e in Q.lines()]
        rc=[f"controller.render.oddenders{'.body' if one else nm}"]; tex={look:"textures/entity/enders_slender"}; geo={look:f"geometry.oddenders.{look}"}; mats={"default":"entity_emissive_alpha"}
        if one: rc+=[{f"controller.render.oddenders.{k}":f"{P('block')} > 0 && variable.g <= 0"} for k in('side','top')]; mats["block"]="entity_alphatest"; geo|={k:f"geometry.oddenders.{k}" for k in('side','top')}; tex|={**{f'{n}_top':f'textures/blocks/{t}' for n,t,_ in blocks},**{f'{n}_side':f'textures/blocks/{s}' for n,_,s in blocks}}
        w(f"bpack/entity/{'ender' if one else look}.entity.json",{"format_version":"1.10.0","minecraft:client_entity":{"description":{"identifier":f"oddenders:{'ender' if one else look}","materials":mats,"textures":tex,"geometry":geo,
          "scripts":{"scale":str(Q.SIZE),"initialize":[f"variable.{n} = 0;" for n in ['was','g','sd','kn','kw','kt','by','dy','go','ro_',*Q.IN[1:],*(n for n,_ in Q.lines()),*(['rf',*('o'+c[1] for c in SPOTS.values())] if hasattr(Q,'TURN') else [])]]+([f'variable.{c} = -1;' for c in SPOTS.values()] if hasattr(Q,'TURN') else []),"pre_animation":pre,"animate":["move",{"gather":"variable.g > 0"},*(["glow"] if look=='unraveled' else [])]},
          "animations":{"move":f"animation.oddenders{nm}.move","gather":f"animation.oddenders{nm}.gather",**({"glow":"controller.animation.oddenders.glow"} if look=='unraveled' else {})},"render_controllers":rc,**({"particle_effects":{"motes":"oddenders:motes"}} if look=='unraveled' else {})}}})
        whole='variable.g < 0.3'; vis=[{"*":True}]+[{b:tx(e)+(f' && {whole}' if b in('eyes','lids','maw','strands') or b in getattr(Q,'WHOLE',()) else '')} for b,e in Q.SHOWN.items()]
        rcs[rc[0]]={"geometry":f"Geometry.{look}","materials":[{"*":"Material.default"}],"textures":[f"Texture.{look}"],"part_visibility":vis}
    w('bpack/particles/oddenders_motes.json',motes())
    w('bpack/animation_controllers/oddenders.json',{"format_version":"1.10.0","animation_controllers":{"controller.animation.oddenders.glow":{"initial_state":"calm","states":{"calm":{"transitions":[{"angry":"variable.w > 0.3 && variable.g <= 0"}]},"angry":{"particle_effects":[{"effect":"motes","locator":"middle"}],"transitions":[{"calm":"variable.w <= 0.3 || variable.g > 0"}]}}}}})
    w('bpack/animations/oddenders.json',{"format_version":"1.8.0","animations":anims})
    for k in('side','top'): rcs[f'controller.render.oddenders.{k}']={"arrays":{"textures":{"Array.skins":[f'Texture.{n}_{k}' for n in names_]}},"geometry":f"Geometry.{k}","materials":[{"*":"Material.block"}],"textures":[f"Array.skins[math.max(0, {P('block')} - 1)]"]}
    w('bpack/render_controllers/ender.json',{"format_version":"1.8.0","render_controllers":rcs})
    w('bpack/manifest.json',{"format_version":2,"header":{"name":"New endermen","description":"The Slender One, the Folded One and the Unraveled One","uuid":"3e9d0b52-6c1f-4f7a-9a25-b84c07d1e6f3","version":VERSION,"min_engine_version":[1,21,0]},"modules":[{"type":"resources","uuid":"8f42a6d1-57be-4c03-b1e9-206d9c73fa58","version":VERSION}]})
    w('bpack/textures/textures_list.json',["textures/entity/enders_slender"])
