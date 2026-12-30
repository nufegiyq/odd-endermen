package enders;
import java.util.*;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.*;
import net.minecraft.world.entity.ai.goal.*;
import net.minecraft.world.phys.Vec3;
import org.bukkit.entity.*;

/** Everything he decides is the game's own: who stared at him, the chase, the hit, stealing blocks. Two changes: he strolls more slowly, and for the second it takes him to come back together he stands still. The Folded One also stalks and jumps (Spring), and leaves blocks alone. */
class Mind extends Goal {
    boolean angry, leaping; int strike, demo, hits; private final net.minecraft.world.entity.monster.Enderman me; private final Enderman mob; private Body body; private final boolean low, floats; private int calm, wait, sink, shown;
    private static final AttributeModifier STALK = new AttributeModifier(Identifier.fromNamespaceAndPath("oddenders", "stalk"), -.55, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
    Mind(Enderman mob, Rig rig) {
        this.mob = mob; low = rig.low(); floats = rig.floats(); me = (net.minecraft.world.entity.monster.Enderman) ((org.bukkit.craftbukkit.entity.CraftMob) mob).getHandle(); setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
        GoalSelector goals; try { var q = net.minecraft.world.entity.Mob.class.getDeclaredField("goalSelector"); q.setAccessible(true); goals = (GoalSelector) q.get(me); } catch (ReflectiveOperationException e) { throw new IllegalStateException(e); }
        for (WrappedGoal g : List.copyOf(goals.getAvailableGoals())) {
            if (g.getGoal() instanceof RandomStrollGoal q) { goals.removeGoal(q); goals.addGoal(g.getPriority(), new WaterAvoidingRandomStrollGoal(me, low ? Crawl.STROLL : floats ? Ghost.STROLL : Gait.STROLL, 0f)); }
            else if ((low || floats) && g.getGoal().getClass().getSimpleName().endsWith("BlockGoal")) goals.removeGoal(g.getGoal());          // both hands are on the ground, or made of ash
        }
        if (floats) try { var f = net.minecraft.world.entity.Entity.class.getDeclaredField("nextStep"); f.setAccessible(true); f.setFloat(me, Float.MAX_VALUE); } catch (ReflectiveOperationException e) { throw new IllegalStateException(e); }     // no feet, no footsteps
        goals.addGoal(0, this); if (low) goals.addGoal(1, new Spring());
    }
    void wear(Body b) { body = b; }
    /** Through a portal the game builds him anew: same creature, other insides. Then he needs a new mind too. */
    boolean stale() { return ((org.bukkit.craftbukkit.entity.CraftMob) mob).getHandle() != me; }
    @Override public boolean canUse() { return body != null && body.gathering(); }
    @Override public boolean requiresUpdateEveryTick() { return true; }
    @Override public void start() { me.getNavigation().stop(); }
    @Override public void tick() { me.getNavigation().stop(); LivingEntity t = me.getTarget(); if (t != null) me.getLookControl().setLookAt(t, 30, 30); }
    /** Every tick. True at the moment he gets angry. */
    boolean feel() {
        if (demo > 0) demo--; boolean now = demo > 0 || me.getTarget() != null && me.getTarget().isAlive(); if (now) calm = 25; else if (calm > 0) calm--; boolean news = now && !angry; angry = now || angry && calm > 0;
        if (strike > 0) strike--; if (low) stalk(); return news;
    }
    /** Close enough to jump, and rested: he slows down and creeps for most of a second first. */
    private void stalk() {
        if (shown > 0 && (++shown > 4 && me.onGround() || shown > 30)) { shown = 0; leaping = false; }
        if (wait > 0) wait--; boolean near = false; LivingEntity t = me.getTarget();
        if (t != null && t.isAlive() && wait == 0 && !leaping && me.onGround() && !body.gathering()) { double dx = t.getX() - me.getX(), dz = t.getZ() - me.getZ(), d = Math.hypot(dx, dz); near = d > 2.2 && d < 6.5 && Math.abs(t.getY() - me.getY()) < 2 && me.getSensing().hasLineOfSight(t); }
        sink = near ? sink + 1 : Math.max(0, sink - 2); AttributeInstance v = me.getAttribute(Attributes.MOVEMENT_SPEED); boolean on = v.hasModifier(STALK.id()); if (sink > 0 && !on) v.addTransientModifier(STALK); else if (sink == 0 && on) v.removeModifier(STALK.id());
    }
    /** For looking at (/enders jump): one jump straight ahead, at nobody. */
    void jump() { if (!low || leaping || !me.onGround() || body.gathering()) return; demo = Math.max(demo, 60); leaping = true; shown = 1; double y = Math.toRadians(me.getYRot()); me.setDeltaMovement(new Vec3(-Math.sin(y) * .6, .38, Math.cos(y) * .6)); me.needsSync = true; }
    private final class Spring extends Goal {
        private int air; private boolean hit;
        Spring() { setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP)); }
        @Override public boolean canUse() { return sink >= 14 && me.getTarget() != null && me.onGround(); }
        @Override public boolean canContinueToUse() { return air < 3 || !me.onGround() && air < 30 && !me.isInWater(); }
        @Override public boolean requiresUpdateEveryTick() { return true; }
        @Override public void start() {
            LivingEntity t = me.getTarget(); me.getNavigation().stop(); air = 0; hit = false; leaping = true; double dx = t.getX() - me.getX(), dz = t.getZ() - me.getZ(), d = Math.max(.1, Math.hypot(dx, dz)), v = Math.clamp((d - .7) * .15, .2, .95);
            me.setDeltaMovement(new Vec3(dx / d * v, .38, dz / d * v)); me.needsSync = true; float yaw = (float) (Math.toDegrees(Math.atan2(dz, dx)) - 90); me.setYRot(yaw); me.setYBodyRot(yaw); me.setYHeadRot(yaw);
        }
        @Override public void tick() { air++; LivingEntity t = me.getTarget(); if (t == null) return; me.getLookControl().setLookAt(t, 30, 30); if (!hit && t.isAlive() && me.isWithinMeleeAttackRange(t) && me.level() instanceof ServerLevel l) { hit = true; me.doHurtTarget(l, t); } }
        @Override public void stop() { leaping = false; sink = 0; wait = 80; }
    }
}
