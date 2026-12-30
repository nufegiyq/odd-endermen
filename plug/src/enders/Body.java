package enders;
import java.util.*;
import org.bukkit.*;
import org.bukkit.block.data.BlockData;
import org.bukkit.entity.*;
import org.bukkit.inventory.ItemStack;
import org.bukkit.plugin.Plugin;
import org.bukkit.util.Transformation;
import org.joml.*;
import java.lang.Math;

/** What Java players see: pieces riding one invisible anchor that follows the real, invisible enderman. Grown out of the wither skeletons' Body.java. */
public class Body {
    static final String TAG = "oddender_part", NS = "oddenders"; private static final Set<String> LIGHTS = Set.of("eyes", "maw");
    /** Private tests only (-Doddenders.trace=FILE): writes down every pose sent to players. */
    private static final java.io.PrintStream TRACE = open(System.getProperty("oddenders.trace"));
    private static java.io.PrintStream open(String f) { try { return f == null ? null : new java.io.PrintStream(new java.io.FileOutputStream(f), true); } catch (java.io.IOException e) { return null; } }
    private final Rig rig; private final Enderman mob; private final ItemDisplay anchor; private final Plugin plugin; private final BlockDisplay held;
    private final Map<String, ItemDisplay> parts = new LinkedHashMap<>(); private final Set<String> out = new HashSet<>(); private final Set<UUID> viewers = new HashSet<>(); private final java.util.Random r = new java.util.Random();
    private Location last, shown; private double step = r.nextDouble(), move, run, body, headYaw, headPitch, turn, angry, carry, strike, vx, vz; private double lastY; private int age, red, hold, hits, hand = -1; private double swing, rest; private boolean hitting; private boolean over, walking, away; private BlockData block;
    private final List<Wind> old = new ArrayList<>(); private Wind in; private double wx, wz, low, over_;

    public Body(Plugin plugin, Enderman mob, Rig rig) {
        this.plugin = plugin; this.mob = mob; this.rig = rig; age = r.nextInt(400) * 2; last = mob.getLocation(); body = last.getYaw(); Location at = flat(last); shown = at.clone(); steps = rig.floats() ? null : new Steps(rig.low(), rig.size, last.getY());
        anchor = at.getWorld().spawn(at, ItemDisplay.class, d -> { base(d); d.setShadowRadius(rig.low() ? .7f : .5f); d.setShadowStrength(rig.floats() ? .5f : 1); });
        for (Rig.Bone b : rig.bones) if (b.solid()) { ItemDisplay part = at.getWorld().spawn(at, ItemDisplay.class, d -> { base(d); if (LIGHTS.contains(b.name())) d.setBrightness(new Display.Brightness(15, 15)); }); parts.put(b.name(), part); anchor.addPassenger(part); }
        held = at.getWorld().spawn(at, BlockDisplay.class, d -> { base(d); d.setBlock(Material.AIR.createBlockData()); }); anchor.addPassenger(held); pose(0);
    }
    static ItemStack item(String n, boolean red) {
        ItemStack i = new ItemStack(Material.PAPER); i.editMeta(m -> { m.setItemModel(new NamespacedKey(NS, n)); if (red) { var c = m.getCustomModelDataComponent(); c.setColors(List.of(Color.fromRGB(255, 110, 100))); m.setCustomModelDataComponent(c); } }); return i;
    }
    static void base(Display d) { d.setVisibleByDefault(false); d.setPersistent(false); d.setTeleportDuration(2); d.setInterpolationDuration(2); d.setViewRange(1f); d.addScoreboardTag(TAG); if (d instanceof ItemDisplay i) i.setItemDisplayTransform(ItemDisplay.ItemDisplayTransform.NONE); }
    static void move(Display d, Rig.Pose p, int ticks) { d.setInterpolationDuration(ticks); d.setInterpolationDelay(0); d.setTransformation(new Transformation(p.pos(), p.rot(), p.size(), new Quaternionf())); }
    /** Blocks are drawn from their corner, not their middle. */
    static void block(Display d, Rig.Pose p, float big, int ticks) { move(d, new Rig.Pose(p.rot().transform(new Vector3f(-big / 2)).add(p.pos()), p.rot(), new Vector3f(big), true), ticks); }
    private static Location flat(Location l) { l = l.clone(); l.setYaw(0); l.setPitch(0); return l; }
    private static double wrap(double d) { return ((d % 360) + 540) % 360 - 180; }

    public void show(Player p) { if (viewers.add(p.getUniqueId())) { p.showEntity(plugin, anchor); parts.values().forEach(d -> p.showEntity(plugin, d)); p.showEntity(plugin, held); winds().forEach(w -> w.show(p)); } }
    public void hide(Player p) { if (viewers.remove(p.getUniqueId())) { parts.values().forEach(d -> p.hideEntity(plugin, d)); p.hideEntity(plugin, held); p.hideEntity(plugin, anchor); } }
    private List<Wind> winds() { var l = new ArrayList<>(old); if (in != null) l.add(in); return l; }
    public void remove() { over = true; winds().forEach(Wind::remove); old.clear(); in = null; drop(); }
    private void drop() { parts.values().forEach(Entity::remove); parts.clear(); held.remove(); anchor.remove(); }
    public void hurt() { red = 10; dress(); }
    public boolean gathering() { return in != null || hold > 0; }
    private Wind blow(Location at, Map<String, Rig.Pose> pose, boolean leaving) { Wind w = new Wind(plugin, rig, at, pose, leaving, angry > .4, wx, wz, leaving && in == null ? block : null); for (UUID u : viewers) if (Bukkit.getPlayer(u) instanceof Player p) w.show(p); return w; }
    /** The enderman is somewhere else already. What he was stays here a moment and blows away; what he is comes in on the same wind. */
    public void blink() {
        if (over) return; double y = Math.toRadians(body); int side = r.nextBoolean() ? 1 : -1; wx = side * Math.cos(y); wz = side * Math.sin(y);
        if (in != null) { in.remove(); in = null; hold = 0; }                                 // off again before he was whole: only ash, the pieces start over there
        else if (hold == 0 && winds().size() < 3) old.add(blow(shown, now(), true));
        hold = 3;                                                                              // the loose pieces need a moment to reach the players' screens
    }
    /** Killed: the wind takes him for good. */
    public void die() { if (over) return; over = true; double y = Math.toRadians(body); wx = Math.cos(y); wz = Math.sin(y); if (in != null) { in.remove(); in = null; } else old.add(blow(shown, now(), true)); hold = 3; }
    private Map<String, Rig.Pose> now() { return rig.pose(new Rig.State(age / 20.0, step, move, run, angry, carry, strike, body, headYaw, headPitch, turn, steps == null ? FLAT : steps.offsets(), low)); }
    private static final double[] FLAT = new double[6]; private final Steps steps;
    /** For Bedrock (bedrock.py): how far through a stride, then body, shoulders, feet and hands, as heights in the world counted in sixteens. */
    float low() { return Math.round(low * 50) / 50f; }
    float[] heights() { if (steps == null || over) return null; float[] o = new float[steps.h.length + 3]; o[0] = move > .1 ? (float) step : -1; o[1] = sixteen(steps.hip); o[2] = sixteen(steps.sho); for (int i = 0; i < steps.h.length; i++) o[i + 3] = sixteen(steps.h[i]); return o; }
    private static float sixteen(double y) { return (float) (y + 1024 - 16 * Math.floor((y + 1024) / 16)); }

    /** Returns false once he is gone and the last ash with him. */
    public boolean tick(Mind f) {
        age++; old.removeIf(w -> { if (w.tick(null, null)) return false; w.remove(); return true; });
        if (over) { if (hold > 0 && --hold == 0) drop(); return hold > 0 || !old.isEmpty(); }
        if (red > 0 && --red == 0) dress();
        Location now = mob.getLocation();
        if (hold > 0) {
            if (--hold > 0) return true;
            away = true; dress(); last = now; shown = flat(now); if (steps != null) steps.reset(now.getY()); body = now.getYaw(); vx = vz = move = run = turn = 0; angry = f.angry ? 1 : 0; anchor.teleport(shown); in = blow(shown, now(), false);
        }
        double dx = now.getX() - last.getX(), dz = now.getZ() - last.getZ(); vx += (dx - vx) * .3; vz += (dz - vz) * .3; double speed = Math.hypot(vx, vz); walking = speed > (walking ? .018 : .03);       // only movement that gets somewhere counts as walking
        move += ((walking ? Math.min(1, speed * 24) : 0) - move) * .35; if (move < .02) move = 0; run += (Math.clamp((speed - .12) * 6, 0, 1) - run) * .2; if (run < .01) run = 0;
        double left = wrap(mob.getBodyYaw() - body);
        if (rig.floats()) { body = wrap(body + left * .5); if (move > 0) step += Math.min(speed / Math.max(.15, rig.stride(run)), .2); }
        else {                                                                                 // he turns no faster than his hands and feet can step round, and shares his steps between going on and turning
            double most = (rig.low() ? 5.5 : 8.5) + 4.5 * angry + 10 * run + Math.max(0, Math.abs(left) - 35) * (rig.low() ? .09 : .12), by = Math.clamp(left * .4, -most, most); body = wrap(body + by); double go = move > 0 ? Math.min(speed / Math.max(.15, rig.stride(run)), .2) : 0, round = Math.abs(by) < .05 ? 0 : Math.abs(by) / rig.turn(run);
            step += Math.min(.25, go + round); turn += (Math.signum(by) * round / (go + round + 1e-5) - turn) * .4; move += (Math.max(move, Math.min(1, Math.abs(by) / 1.2)) - move) * .5;
        }
        double up = now.getY() - lastY; lastY = now.getY(); boolean climbs = mob.isClimbing() && !mob.isOnGround(); if (climbs && steps != null && Math.abs(up) > .01) { step += Math.min(.12, Math.abs(up) * .45); move += (1 - move) * .35; }      // hand over hand
        step -= Math.floor(step);
        if (!rig.low()) { if (age % 2 == 0) over_ = Steps.roof(now.getWorld(), now.getX(), now.getY(), now.getZ(), vx * 8, vz * 8); double by = Math.clamp((over_ - low) * .35, -.12, .2); low = Math.abs(over_ - low) < .01 ? over_ : low + by; }
        angry = Math.clamp(angry + (f.angry ? 1 / 16.0 : -1 / 22.0), 0, 1); if (angry < .001) angry = 0; if (angry > .999) angry = 1;
        BlockData b = mob.getCarriedBlock(); if (b != null && b.getMaterial().isAir()) b = null; if (!Objects.equals(b, block)) { if (b != null) held.setBlock(b); block = b; seenBlock(); } carry = rig.low() ? Math.clamp(carry + (f.leaping ? .34 : -.25), 0, 1) : Math.clamp(carry + (block != null ? .15 : -.15), 0, 1); if (carry < .01) carry = 0;
        if (f.hits != hits) { hits = f.hits; hand = -hand; swing = 0; hitting = true; } if (hitting && (swing += 1.0 / Gait.HIT) >= 1) { swing = 0; hitting = false; } strike = hand * swing;
        headYaw += (Math.clamp(wrap(now.getYaw() - body), -45, 45) - headYaw) * .5; headPitch += (Math.clamp(now.getPitch(), -35, 35) - headPitch) * .5;
        // the one who floats does not climb a step, he rises over it
        double ox = now.getX() - shown.getX(), oz = now.getZ() - shown.getZ(), off = Math.hypot(ox, oz); boolean moved = false;
        if (off > 2 || !now.getWorld().equals(shown.getWorld())) { shown = flat(now); if (steps != null) steps.reset(now.getY()); moved = true; } else if (off > .001 && (walking || off > .15)) { shown.add(ox * .5, 0, oz * .5); moved = true; }
        if (steps != null) { double floor = now.getY(); boolean free = f.leaping; if (!free && !mob.isOnGround()) { double g = mob.getFallDistance() > 1.3 ? Double.NaN : Steps.under(now.getWorld(), now.getX(), floor, now.getZ()); if (Double.isNaN(g) || climbs || (mob.isInWater() || mob.isInLava()) && floor - g > 1) free = true; else floor = g; } steps.tick(now.getWorld(), shown.getX(), floor, shown.getZ(), body, step, Math.max(.15, rig.stride(run)), move, run, angry, turn, free); if (Math.abs(steps.hip - shown.getY()) > 1e-4) { shown.setY(steps.hip); moved = true; } }
        double oy = steps != null ? 0 : now.getY() - shown.getY(); if (oy != 0) { shown.setY(rig.floats() && Math.abs(oy) > .01 && Math.abs(oy) < 3 ? shown.getY() + oy * .3 : now.getY()); moved = true; } if (moved) anchor.teleport(shown); last = now;
        if (TRACE != null) TRACE.println(Bukkit.getCurrentTick() + " anchor 2 " + shown.getX() + " " + shown.getY() + " " + shown.getZ() + " " + move + " " + run + " " + speed + " " + angry + " " + carry + " " + strike + " " + (in != null ? in.gone() : 0) + " " + mob.getEntityId() + " " + body + " " + turn + " " + mob.getBodyYaw() + " " + now.getY() + " " + step + (steps == null ? "" : " " + Arrays.toString(steps.h).replaceAll("[\\[\\],]", "")));
        if (in != null) { if (!in.tick(now(), shown)) { in.remove(); in = null; away = false; sent.clear(); pose(0); dress(); } return true; }
        if (rig.floats() && angry > .3) { var near = mob.getTrackedBy().stream().filter(v -> !EndersPlugin.bedrock(v)).toList(); if (!near.isEmpty()) glow(spots(angry > .7 ? 3 : 1), near); }
        boolean busy = steps != null && !steps.settled || low != over_ || move > 0 || angry > 0 || carry > 0 && (carry < 1 || rig.low()) || hitting || strike != rest; rest = strike; if (!viewers.isEmpty() && (busy || age % 4 == 0)) pose(busy ? 2 : 4);
        return true;
    }
    /** Angry, the Unraveled One burns off purple: motes from all over him, most from his tail, that drift up and stay behind when he rushes. Everyone but Bedrock players, whose pack does it (bedrock.py). */
    private void glow(Rig.Pose[] at, Collection<Player> near) {
        for (Rig.Pose p : at) near.forEach(v -> v.spawnParticle(Particle.REVERSE_PORTAL, shown.getX() + p.pos().x, shown.getY() + p.pos().y, shown.getZ() + p.pos().z, 0, (r.nextDouble() - .5) * .03 - vx * .1, .012 + r.nextDouble() * .03, (r.nextDouble() - .5) * .03 - vz * .1, 1));
    }
    private Rig.Pose[] spots(int n) { var p = now(); Rig.Pose[] o = new Rig.Pose[n]; for (int i = 0; i < n; i++) { Rig.Slice s = rig.slices.get(r.nextInt(rig.slices.size())); o[i] = rig.blown(s, p.get(s.bone()), 0, 1, 0, 0); } return o; }
    private void seenBlock() { if (block == null || away) held.setBlock(Material.AIR.createBlockData()); else held.setBlock(block); }
    /** Gives every piece its look, or none while it is not to be seen. */
    private void dress() { parts.forEach((n, d) -> d.setItemStack(away || out.contains(n) ? null : item(rig.look + "_" + n, red > 0 && !LIGHTS.contains(n)))); seenBlock(); }
    /** The game replays a piece's last move if it is sent the same pose twice, so still legs would jiggle. Found by the zombies session. */
    private final Map<String, Rig.Pose> sent = new HashMap<>();
    private void pose(int ticks) {
        var p = now(); boolean news = false; for (String n : parts.keySet()) if (p.get(n).seen() ? out.remove(n) : out.add(n)) news = true; if (news || age < 0 || sent.isEmpty()) dress();
        for (var e : parts.entrySet()) { Rig.Pose q = p.get(e.getKey()); if (q.equals(sent.put(e.getKey(), q))) continue; move(e.getValue(), q, ticks); if (TRACE != null) TRACE.println(Bukkit.getCurrentTick() + " " + e.getKey() + " " + ticks + " " + q.pos().x + " " + q.pos().y + " " + q.pos().z + " " + q.rot().x + " " + q.rot().y + " " + q.rot().z + " " + q.rot().w); }
        Rig.Pose h = p.get("held"); if (block != null && !h.equals(sent.put("held", h))) block(held, h, rig.size * .5f, ticks);
    }
}
