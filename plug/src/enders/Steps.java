package enders;
import org.bukkit.*;
import org.bukkit.util.Vector;

/** Steps up and down blocks. Every foot (and hand) keeps the height of the ground it came down on until it is lifted again, and is set down on the ground where it lands; his body rises and sinks with them.
 *  Without this he would glide: the game lifts an enderman a whole block at once. When a foot is down, and how far it reaches, is the same as in motion.py and crawl.py. */
final class Steps {
    private final boolean low; private final float size; final double[] h, from; private final boolean[] down; double hip, sho; boolean settled = true;
    Steps(boolean low, float size, double y) { this.low = low; this.size = size; int n = low ? 4 : 2; h = new double[n]; from = new double[n]; down = new boolean[n]; reset(y); }
    void reset(double y) { hip = sho = y; for (int i = 0; i < h.length; i++) { h[i] = from[i] = y; down[i] = true; } settled = true; }
    private static double smooth(double x) { x = Math.clamp(x, 0, 1); return x * x * (3 - 2 * x); }
    /** right foot, left foot, right hand, left hand: where in the stride each one begins */
    private double phase(int i, double u) { return !low ? (i == 0 ? .5 : 0) : switch (i) { case 0 -> 0; case 1 -> .5 - .4 * u; case 2 -> .75 - .25 * u; default -> .25 + .35 * u; }; }
    /** The ground at a spot, if he could stand on it; else the height he is at. */
    private static double ground(World w, double x, double z, double y) {
        var hit = w.rayTraceBlocks(new Location(w, x, y + 1.45, z), new Vector(0, -1, 0), 3.1, FluidCollisionMode.NEVER, true); if (hit == null) return y; double g = hit.getHitPosition().getY(); return g > y + 1.2 ? y : g;
    }
    /** The game makes him hop now and then on the way up, most of all on stairs. A little hop is not flying: he strides over it. This is the ground under him if it is near, else NaN. */
    static double under(World w, double x, double y, double z) { var hit = w.rayTraceBlocks(new Location(w, x, y + .1, z), new Vector(0, -1, 0), 1.9, FluidCollisionMode.NEVER, true); return hit == null ? Double.NaN : hit.getHitPosition().getY(); }
    /** The ground for one foot or hand. Beside something narrow, like a fence post or a wall, it may be further down than a step: then he stays up on what he stands on. */
    private static double under(World w, double x, double z, double fx, double fz, double ahead, double side, double y, boolean moving) {
        double g = ground(w, x + fx * ahead - fz * side, z + fz * ahead + fx * side, y); if (g > y - 1.05) return g; double m = ground(w, x + fx * ahead, z + fz * ahead, y); return m > g + .2 ? m : moving && Math.abs(ahead) > .7 ? g : y;
    }
    /** How low the ceiling is over him and just ahead: 0 open, 1 three blocks. What stands beside him (a wall at head height) does not count. */
    static double roof(World w, double x, double y, double z, double dx, double dz) {
        double h = 9; for (double[] o : new double[][]{{0, 0}, {.7, 0}, {-.7, 0}, {0, .7}, {0, -.7}, {dx, dz}}) { var hit = w.rayTraceBlocks(new Location(w, x + o[0], y + 2.6, z + o[1]), new Vector(0, 1, 0), 1.4, FluidCollisionMode.NEVER, true); if (hit != null && hit.getHitPosition().getY() - y > 2.61) h = Math.min(h, hit.getHitPosition().getY() - y); }
        return Math.clamp((Gait.OPEN - h) / (Gait.OPEN - Gait.LOW), 0, 1);
    }
    void tick(World w, double x, double y, double z, double yaw, double step, double stride, double move, double run, double angry, double turn, boolean free) {
        double u = run, d = low ? .66 * (1 - u) + .34 * u : .6 - .3 * u, px = size / 16, r = Math.toRadians(yaw), fx = -Math.sin(r), fz = Math.cos(r), on = 1 - Math.abs(turn); settled = true;
        if (free) { for (int i = 0; i < h.length; i++) { h[i] += (y - h[i]) * .5; from[i] = h[i]; down[i] = false; } hip += (y - hip) * .6; sho += (y - sho) * .6; settled = false; return; }     // jumping or falling: nothing to stand on
        for (int i = 0; i < h.length; i++) {
            boolean hand = i > 1; double side = (i % 2 == 0 ? 1 : -1) * (!low ? 1.9 : hand ? 4.8 + 3.2 * angry : 3.9 + 1.5 * angry), rest = (!low ? 1.5 : hand ? 10.4 + 2.2 * angry : -6 - .6 * angry), reach = (low ? (9.2 + 21.7 * u) * d : 8.5 + 1.5 * u) * on, q = (step + phase(i, u)) % 1;
            boolean moving = move > .15, stance = q < d; if (moving && stance && down[i] && Math.abs(h[i] - y) < 1.3) { from[i] = h[i]; continue; }                    // it is down: it stays where it is
            double ahead = !moving ? rest * px : stance ? (rest + reach * (1 - 2 * q / d)) * px : (rest + reach) * px + (1 - q) * stride * on, g = under(w, x, z, fx, fz, ahead, side * px, y, moving);
            if (!moving) { double n = Math.clamp(g - h[i], -.14, .14); h[i] = from[i] = h[i] + n; down[i] = true; if (n != 0) settled = false; }
            else if (stance) { double n = Math.clamp(g - h[i], -.5, .5); h[i] = from[i] = h[i] + n; down[i] = Math.abs(g - h[i]) < 1e-6; }       // set down; if he turned round halfway it takes a moment
            else { down[i] = false; double s = (q - d) / (1 - d); double want = from[i] + (g - from[i]) * (g > from[i] ? smooth(s / .6) : smooth((s - .12) / .88));       // up early, so that it clears the edge; down late
                for (double more : new double[]{0, .3, .6}) { double at = (rest - reach * Math.cos(Math.PI * s)) * px + more * (1 - s); at = Math.min(at, ahead); want = Math.max(want, ground(w, x + fx * at - fz * side * px, z + fz * at + fx * side * px, y)); }       // and over whatever is on the way
                h[i] += Math.clamp(want - h[i], -.5, .5); }
        }
        double k = .22 + .33 * u, lo = Math.min(h[0], h[1]), mid = (h[0] + h[1]) / 2, a = low ? Math.min(mid, lo + .3) : lo; double was = hip, fast = .34 + .12 * u; hip += (a - hip) * k; hip = Math.min(hip, lo + (low ? .34 : .1)); hip = Math.clamp(Math.clamp(hip, was - fast, was + fast), y - 1.7, y + 1.7); if (Math.abs(a - hip) < .002) hip = a; else settled = false;
        if (low) { double l2 = Math.min(h[2], h[3]), b = Math.min((h[2] + h[3]) / 2, l2 + .45); sho += Math.clamp((b - sho) * (k + .08), -fast, fast); sho = Math.clamp(sho, y - 1.7, y + 1.7); if (Math.abs(b - sho) < .002) sho = b; else settled = false; } else sho = hip;
    }
    /** For the pose: body (always 0 here, the anchor carries it), shoulders over hips, then each foot and hand over the hips, in drawn units. */
    double[] offsets() { double k = 16 / size; double[] o = {0, (sho - hip) * k, 0, 0, 0, 0}; for (int i = 0; i < h.length; i++) o[i + 2] = (h[i] - hip) * k; return o; }
}
