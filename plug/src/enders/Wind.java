package enders;
import java.util.*;
import org.bukkit.*;
import org.bukkit.block.data.BlockData;
import org.bukkit.entity.*;
import org.bukkit.plugin.Plugin;
import org.joml.*;
import java.lang.Math;

/** The wind takes him apart, or puts him back together. A second of loose pieces on an anchor of their own; ash runs along with them for everyone, with or without the pack. */
final class Wind {
    static final int LEAVE = 18, ARRIVE = 20; private static final Color ASH = Color.fromRGB(0x15121a), GRAY = Color.fromRGB(0x2c2833), PURPLE = Color.fromRGB(0xb93df8);
    private record Piece(Rig.Slice s, ItemDisplay d) {}
    private final Plugin plugin; private final Rig rig; private final ItemDisplay anchor; private final List<Piece> pieces = new ArrayList<>(); private final java.util.Random r = new java.util.Random(); private final Set<UUID> viewers = new HashSet<>();
    private final Map<Display, Rig.Pose> sent = new HashMap<>(); private final boolean leaving, lit; final double wx, wz; private Map<String, Rig.Pose> home; private BlockDisplay held; private int age; private Location at;

    Wind(Plugin plugin, Rig rig, Location at, Map<String, Rig.Pose> home, boolean leaving, boolean lit, double wx, double wz, BlockData block) {
        this.plugin = plugin; this.rig = rig; this.home = home; this.leaving = leaving; this.lit = lit; this.wx = wx; this.wz = wz; this.at = at.clone();
        anchor = at.getWorld().spawn(at, ItemDisplay.class, Body::base);
        for (Rig.Slice s : rig.slices) if (lit || !s.glow()) {
            ItemDisplay d = at.getWorld().spawn(at, ItemDisplay.class, q -> { Body.base(q); q.setItemStack(Body.item(rig.look + "_s_" + s.name(), false)); if (s.glow()) q.setBrightness(new Display.Brightness(15, 15)); Body.move(q, spot(s), 0); });
            pieces.add(new Piece(s, d)); anchor.addPassenger(d);
        }
        if (leaving && block != null) { held = at.getWorld().spawn(at, BlockDisplay.class, q -> { Body.base(q); q.setBlock(block); Body.block(q, home.get("held"), rig.size * .5f, 0); }); anchor.addPassenger(held); }
    }
    double gone() { return leaving ? Math.min(1, age / (double) LEAVE) : Math.max(0, 1 - age / (double) ARRIVE); }
    private Rig.Pose spot(Rig.Slice s) { return rig.blown(s, home.get(s.bone()), gone(), leaving ? 1 : -1, wx, wz); }
    void show(Player p) { if (viewers.add(p.getUniqueId())) { p.showEntity(plugin, anchor); pieces.forEach(q -> p.showEntity(plugin, q.d)); if (held != null) p.showEntity(plugin, held); } }
    int count() { return pieces.size(); }
    void remove() { pieces.forEach(q -> q.d.remove()); if (held != null) held.remove(); anchor.remove(); }
    /** False once it is over. Coming in, the pieces follow the body they belong to. */
    boolean tick(Map<String, Rig.Pose> now, Location where) {
        age++; if (now != null) home = now; if (where != null && where.distanceSquared(at) > 1e-6) { at = where.clone(); anchor.teleport(at); }
        if (age % 2 == 0) {
            for (Piece q : pieces) { Rig.Pose p = spot(q.s); if (!p.equals(sent.put(q.d, p))) Body.move(q.d, p, 2); }
            if (held != null) { double g = gone(); Rig.Pose h = home.get("held"); Vector3f v = new Vector3f(h.pos()).add((float) (wx * g * g * 1.6), (float) (-h.pos().y * g * g * .5), (float) (wz * g * g * 1.6)); Body.block(held, new Rig.Pose(v, h.rot(), h.size(), true), rig.size * .5f * (float) Math.max(.01, 1 - g), 2); }
        }
        ash(); return age < (leaving ? LEAVE : ARRIVE) + 2;
    }
    private void ash() {
        for (int i = 0; i < 5; i++) {
            Rig.Slice s = rig.slices.get(r.nextInt(rig.slices.size())); double g = Math.clamp(gone() + r.nextDouble() * .25, 0, 1); if (g <= s.late() * .45) continue; Vector3f p = rig.blown(s, home.get(s.bone()), g, leaving ? 1 : -1, wx, wz).pos();
            boolean hot = lit && s.glow(); at.getWorld().spawnParticle(Particle.DUST, at.getX() + p.x, at.getY() + p.y, at.getZ() + p.z, 1, .12, .12, .12, 0, new Particle.DustOptions(hot ? PURPLE : r.nextBoolean() ? ASH : GRAY, .7f + r.nextFloat() * .4f));
        }
    }
}
