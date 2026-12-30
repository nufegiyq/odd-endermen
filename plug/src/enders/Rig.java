package enders;
import java.util.*;
import org.joml.*;
import java.lang.Math;

/** Works out where each piece goes. Bones and loose pieces come from rig.txt, angles from Gait (written by motion.py). Drawn facing -z with his right at +x; turned round once here. Grown out of the wither skeletons' Rig.java. */
public class Rig {
    public record Bone(String name, String parent, Vector3f pivot, boolean solid) {}
    public record Pose(Vector3f pos, Quaternionf rot, Vector3f size, boolean seen) {}
    /** One loose piece and how the wind takes it. */
    public record Slice(String name, String bone, Vector3f middle, boolean glow, double late, double far, double up, double side, double sx, double sy) {}
    public record State(double t, double step, double move, double run, double angry, double carry, double strike, double bodyYaw, double headYaw, double headPitch, double turn, double[] on, double low) {}
    public final String look; public final float size; public final List<Bone> bones = new ArrayList<>(); public final List<Slice> slices = new ArrayList<>(); private final Map<String, Bone> by = new HashMap<>();
    private Rig(String look, float size) { this.look = look; this.size = size; }
    public static Map<String, Rig> read(List<String> lines) {
        Map<String, Rig> all = new LinkedHashMap<>(); Rig r = null;
        for (String l : lines) {
            String[] a = l.trim().split(" "); if (a[0].equals("look")) { all.put(a[1], r = new Rig(a[1], Float.parseFloat(a[2]))); continue; }
            double[] v = new double[a.length]; for (int i = 3; i < a.length; i++) v[i] = Double.parseDouble(a[i]); Vector3f at = new Vector3f((float) v[3], (float) v[4], (float) v[5]);
            if (a[0].equals("bone")) { Bone b = new Bone(a[1], a[2], at, v[6] == 1); r.bones.add(b); r.by.put(b.name, b); } else r.slices.add(new Slice(a[1], a[2], at, v[6] == 1, v[7], v[8], v[9], v[10], v[11], v[12]));
        }
        return all;
    }
    public Bone bone(String n) { return by.get(n); }
    public double stride(double run) { return (low() ? Crawl.stride(run) : floats() ? Ghost.stride(run) : Gait.stride(run)) * size; }
    /** degrees to a whole stride when he turns on the spot */
    public double turn(double run) { return low() ? Crawl.turn(run) : Gait.turn(run); }
    /** The Folded One goes on all fours and has a movement of his own (crawl.py). For him "carry" is how far he is into a jump. */
    public boolean low() { return look.equals("folded"); }
    /** The Unraveled One has no legs and never touches the ground (ghost.py). */
    public boolean floats() { return look.equals("unraveled"); }
    Map<String, double[]> raw(State s) { var in = new Gait.In(s.t, s.step, s.move, s.run, s.angry, s.carry, s.strike, s.headYaw, s.headPitch, s.turn, 0, s.on[0], s.on[1], s.on[2], s.on[3], s.on[4], s.on[5], s.low); return low() ? Crawl.of(in) : floats() ? Ghost.of(in) : Gait.of(in); }
    private static final double[] STILL = {0, 0, 0, 0, 0, 0, 1, 1, 1, 1};
    public Map<String, Pose> pose(State s) {
        Map<String, Pose> out = new LinkedHashMap<>(); var raw = raw(s);
        for (Bone b : bones) {
            double[] a = raw.getOrDefault(b.name, STILL); double x = a[0], y = a[1] - (b.name.equals("root") ? s.bodyYaw : 0), z = a[2];
            Quaternionf q = new Quaternionf().rotationZYX((float) -Math.toRadians(z), (float) Math.toRadians(y), (float) -Math.toRadians(x));     // turned to face +z: x and z change sign
            Vector3f off = new Vector3f(b.pivot); Pose p = out.get(b.parent); if (p != null) off.sub(by.get(b.parent).pivot); off.add((float) a[3], (float) a[4], (float) a[5]); turned(off); if (p == null) off.rotateY((float) -Math.toRadians(s.bodyYaw));
            Vector3f big = new Vector3f((float) a[6], (float) a[7], (float) a[8]).mul(size);
            out.put(b.name, p == null ? new Pose(off, q, big, a[9] == 1) : new Pose(p.rot.transform(off).add(p.pos), new Quaternionf(p.rot).mul(q), big, a[9] == 1));
        }
        return out;
    }
    private Vector3f turned(Vector3f v) { return v.mul(-size / 16f, size / 16f, -size / 16f); }
    /** Where a loose piece is. g: 0 in its place, 1 blown away. way: 1 leaving with the wind, -1 still on his way in. The wind blows along (wx, wz). The same sums as in bedrock.py. */
    public Pose blown(Slice s, Pose home, double g, int way, double wx, double wz) {
        double tt = Math.clamp((g - s.late * .45) / .55, 0, 1), q = tt * tt / 16; Vector3f at = home.rot.transform(turned(new Vector3f(s.middle).sub(by.get(s.bone).pivot))).add(home.pos);
        at.add((float) (way * wx * s.far * q - wz * s.side * q), (float) (s.up * q), (float) (way * wz * s.far * q + wx * s.side * q)); if (at.y < .06f) at.y = .06f;
        Quaternionf turn = new Quaternionf().rotationYXZ((float) Math.toRadians(s.sy * tt), (float) Math.toRadians(s.sx * tt), 0).mul(home.rot);
        return new Pose(at, turn, new Vector3f((float) (size * Math.max(.01, (1 - .55 * tt) * Math.min(1, (1 - tt) * 5)))), true);
    }
}
