package enders;
import com.sun.net.httpserver.HttpServer;
import java.io.*;
import java.net.InetSocketAddress;
import java.security.MessageDigest;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import io.papermc.paper.event.player.*;
import net.kyori.adventure.util.TriState;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.*;
import net.minecraft.network.syncher.*;
import org.bukkit.*;
import org.bukkit.command.*;
import org.bukkit.craftbukkit.entity.*;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.entity.*;
import org.bukkit.event.player.*;
import org.bukkit.plugin.java.JavaPlugin;
import org.geysermc.geyser.api.GeyserApi;
import org.geysermc.geyser.api.entity.data.GeyserEntityDataTypes;
import org.geysermc.geyser.api.entity.property.type.*;

/** The new endermen. Each is the game's own enderman, made invisible, wearing a body of its own: health, staring, stealing blocks, teleporting and drops are the game's. The body is in Body.java, the wind he travels on in Wind.java. */
public class EndersPlugin extends JavaPlugin implements Listener {
    private static final UUID PACK = UUID.fromString("7c4f1e88-2b0d-4a5b-93f6-d5e1a0c96b37"); private static final int PORT = Integer.getInteger("oddenders.port", 8819);       // only for java-pack-url "local"
    private static final String TAG = "oddender";
    private static final class One { float[] on; float lw; Enderman mob; Body body; Mind mind; String look; byte flags; int bits, blinked = -999, gone; final Map<UUID, Integer> plain = new HashMap<>(); }
    private final Map<UUID, One> all = new LinkedHashMap<>(); private final List<Body> dust = new ArrayList<>(); private final Map<UUID, int[]> ids = new ConcurrentHashMap<>(); private final Map<Integer, UUID> eids = new ConcurrentHashMap<>();
    private final Set<UUID> hasPack = new HashSet<>(); private Map<String, Rig> rigs; private List<String> blocks; private HttpServer web; private byte[] pack, hash; private volatile String packUrl; private EntityDataAccessor<Byte> flagSlot;

    @Override public void onEnable() {
        try (var in = new BufferedReader(new InputStreamReader(getResource("rig.txt"))); var b = new BufferedReader(new InputStreamReader(getResource("blocks.txt"))); var z = getResource("oddenders-java.zip")) {
            rigs = Rig.read(in.lines().toList()); blocks = b.lines().toList(); pack = z.readAllBytes(); hash = MessageDigest.getInstance("SHA-1").digest(pack);
            var f = net.minecraft.world.entity.Entity.class.getDeclaredField("DATA_SHARED_FLAGS_ID"); f.setAccessible(true); @SuppressWarnings("unchecked") var slot = (EntityDataAccessor<Byte>) f.get(null); flagSlot = slot;
        } catch (Exception e) { throw new IllegalStateException(e); }
        System.getProperties().put("oddenders.ids", ids);
        for (World w : getServer().getWorlds()) for (Entity e : w.getEntities()) if (e.getScoreboardTags().contains(TAG) || e.getScoreboardTags().contains(Body.TAG)) e.remove();
        saveDefaultConfig(); getServer().getPluginManager().registerEvents(this, this); checkPack(); getServer().getScheduler().runTaskTimer(this, this::tick, 1, 1);
    }
    @Override public void onDisable() {
        if (web != null) web.stop(0); for (One g : List.copyOf(all.values())) { if (g.body != null) g.body.remove(); g.mob.remove(); } all.clear(); ids.clear(); eids.clear(); dust.forEach(Body::remove); System.getProperties().remove("oddenders.ids");
        for (Player p : getServer().getOnlinePlayers()) { var pipe = ((CraftPlayer) p).getHandle().connection.connection.channel.pipeline(); if (pipe.get("oddenders") != null) pipe.remove("oddenders"); }
    }
    private static final double SMALL = .52;                                              // the Folded One is a bit over a block and a half high: he fits where a player fits, and his eyes are where they look
    private One make(Location at, String look) {
        One g = new One(); g.look = look; boolean low = look.equals("folded");
        at.getWorld().spawn(at, Enderman.class, z -> { z.addScoreboardTag(TAG); z.setInvisible(true); settle(z); if (low) z.getAttribute(org.bukkit.attribute.Attribute.SCALE).setBaseValue(SMALL); g.mob = z; ids.put(z.getUniqueId(), new int[]{low ? 1 : look.equals("unraveled") ? 2 : 0}); eids.put(z.getEntityId(), z.getUniqueId()); all.put(z.getUniqueId(), g); });
        if (!g.mob.isValid()) { forget(g); return null; }
        g.mind = new Mind(g.mob, rigs.get(look)); g.body = new Body(this, g.mob, rigs.get(look)); g.mind.wear(g.body); for (Player p : getServer().getOnlinePlayers()) if (pieces(p)) g.body.show(p); return g;
    }
    private static void settle(Enderman z) { z.setPersistent(false); z.setRemoveWhenFarAway(false); z.setDespawnInPeacefulOverride(TriState.FALSE); }
    private void forget(One g) { all.remove(g.mob.getUniqueId()); ids.remove(g.mob.getUniqueId()); eids.values().removeIf(g.mob.getUniqueId()::equals); }

    private void tick() {
        dust.removeIf(h -> !h.tick(null));
        for (One g : List.copyOf(all.values())) {
            if (g.body == null) continue;
            if (!g.mob.isValid()) { if (all.containsKey(g.mob.getUniqueId())) { g.body.remove(); forget(g); } continue; }
            if (!g.mob.isInvisible()) g.mob.setInvisible(true);
            if (g.mind.stale()) { int hits = g.mind.hits; g.mind = new Mind(g.mob, rigs.get(g.look)); g.mind.hits = hits; g.mind.wear(g.body); settle(g.mob); eids.values().removeIf(g.mob.getUniqueId()::equals); eids.put(g.mob.getEntityId(), g.mob.getUniqueId()); }      // he came through a portal
            if (g.mind.feel()) scream(g); g.body.tick(g.mind); if (g.gone > 0) g.gone--;
            byte f = flags(g.mob); int bits = (g.mind.angry ? 1 : 0) | (g.mind.strike > 0 ? 2 : 0) | (g.gone > 0 ? 4 : 0) | (g.mind.leaping ? 8 : 0) | block(g) << 4; boolean news = f != g.flags || bits != g.bits; g.flags = f; g.bits = bits;
            float[] on = g.body.heights(); if (on != null && !Arrays.equals(on, g.on)) { g.on = on; for (UUID id : g.plain.keySet()) if (Bukkit.getPlayer(id) instanceof Player p && bedrock(p)) Phone.steps(p, g, on); }
            float lw = g.body.low(); if (lw != g.lw && !g.look.equals("folded")) { g.lw = lw; for (UUID id : g.plain.keySet()) if (Bukkit.getPlayer(id) instanceof Player p && bedrock(p)) Phone.low(p, g); }
            for (var it = g.plain.entrySet().iterator(); it.hasNext(); ) {                      // players without the pieces are told he is not invisible
                var e = it.next(); Player p = Bukkit.getPlayer(e.getKey()); if (p == null) { it.remove(); continue; }
                int wait = e.getValue(); if (wait > 0) e.setValue(wait - 1); if (news || wait == 9 || wait == 5 || wait == 1) tell(g, p);
            }
        }
    }
    /** What he carries, for Bedrock: 0 nothing, else its place in blocks.txt from 1; something not on the list looks like dirt. */
    private int block(One g) { var b = g.mob.getCarriedBlock(); if (b == null || b.getMaterial().isAir()) return 0; int i = blocks.indexOf(b.getMaterial().getKey().getKey()); return i < 0 ? 2 : i + 1; }
    /** A player's own game makes this sound for anything it knows is an enderman. Ours it doesn't know. */
    private void scream(One g) { for (Player p : g.mob.getTrackedBy()) if (pieces(p) || bedrock(p)) p.playSound(g.mob.getLocation(), Sound.ENTITY_ENDERMAN_STARE, SoundCategory.HOSTILE, 1.6f, 1); }
    private byte flags(Entity e) { return ((CraftEntity) e).getHandle().getEntityData().get(flagSlot); }
    private void tell(One g, Player p) { ((CraftPlayer) p).getHandle().connection.send(new ClientboundSetEntityDataPacket(g.mob.getEntityId(), List.of(SynchedEntityData.DataValue.create(flagSlot, (byte) (g.flags & ~0x20))))); if (bedrock(p)) Phone.tell(p, g, block(g)); }
    static boolean bedrock(Player p) { return Bukkit.getPluginManager().isPluginEnabled("Geyser-Spigot") && Phone.uses(p); }
    private static final class Phone {
        static boolean uses(Player p) { return GeyserApi.api().connectionByUuid(p.getUniqueId()) != null; }
        private static final String[] SPOTS = {"phase", "hip", "sho", "fa", "fb", "fc", "fd"};
        static void steps(Player p, One g, float[] v) {
            var c = GeyserApi.api().connectionByUuid(p.getUniqueId()); if (c == null) return; var z = c.entities().byJavaId(g.mob.getEntityId()); if (z == null) return; var q = System.getProperties(); String at = g.look.equals("slender") ? "oddenders." : "oddenders.folded.";
            z.updatePropertiesBatched(u -> { for (int i = 0; i < v.length; i++) if (q.get(at + SPOTS[i]) instanceof GeyserFloatEntityProperty k) u.update(k, v[i]); });
        }
        static void low(Player p, One g) { var c = GeyserApi.api().connectionByUuid(p.getUniqueId()); if (c == null) return; var z = c.entities().byJavaId(g.mob.getEntityId()); if (z != null && System.getProperties().get(g.look.equals("slender") ? "oddenders.low" : "oddenders.unraveled.low") instanceof GeyserFloatEntityProperty k) z.updatePropertiesBatched(u -> u.update(k, g.lw)); }
        static void tell(Player p, One g, int block) {
            var c = GeyserApi.api().connectionByUuid(p.getUniqueId()); if (c == null) return; var z = c.entities().byJavaId(g.mob.getEntityId()); if (z == null) return; var q = System.getProperties();
            z.updatePropertiesBatched(u -> { if (g.look.equals("slender") && q.get("oddenders.block") instanceof GeyserIntEntityProperty k) u.update(k, block); boolean[] v = {g.mind.angry, g.mind.strike > 0, g.gone > 0, g.mind.leaping}; String[] n = {"angry", "strike", "gone", "leap"}; for (int i = 0; i < 4; i++) if (q.get((g.look.equals("slender") ? "oddenders." : "oddenders." + g.look + ".") + n[i]) instanceof GeyserBooleanEntityProperty k) u.update(k, v[i]); });
            z.override(GeyserEntityDataTypes.SCALE, 1f); if (g.on != null) steps(p, g, g.on); if (!g.look.equals("folded")) low(p, g);
        }
    }

    // ---- what a Java player with the pack is told: the invisible thing underneath is a wither skeleton, stretched to an enderman's height. Their game would draw an enderman's glowing eyes, purple sparks and stolen block even if he is invisible.
    // The Folded One is long and low, so for them he is a hoglin: a wide box to aim at. Both have the same first 16 data slots.
    private static final double TALL = 2.9 / 2.4, WIDE = .95;
    private double size(int[] id) { return id[0] == 1 ? WIDE : TALL; }
    private void calm(Player p) {
        var pipe = ((CraftPlayer) p).getHandle().connection.connection.channel.pipeline(); if (pipe.get("oddenders") != null) return;
        pipe.addBefore("packet_handler", "oddenders", new io.netty.channel.ChannelOutboundHandlerAdapter() { @Override public void write(io.netty.channel.ChannelHandlerContext c, Object m, io.netty.channel.ChannelPromise done) throws Exception { Object n = m; try { n = swap(m); } catch (RuntimeException e) { getLogger().warning("left a message as it was: " + e); } if (n == null) done.setSuccess(); else super.write(c, n, done); } });
    }
    @SuppressWarnings("unchecked") private Object swap(Object m) {
        if (m instanceof ClientboundBundlePacket b) {
            var l = new ArrayList<Packet<? super ClientGamePacketListener>>(); boolean mine = false;
            for (var q : b.subPackets()) { Object n = swap(q); mine |= n != q; if (n instanceof ClientboundBundlePacket k) k.subPackets().forEach(l::add); else if (n != null) l.add((Packet<? super ClientGamePacketListener>) n); }
            return mine ? new ClientboundBundlePacket(l) : m;
        }
        if (m instanceof ClientboundAddEntityPacket a && a.getType() == net.minecraft.world.entity.EntityTypes.ENDERMAN && ids.containsKey(a.getUUID())) {
            var tall = new net.minecraft.world.entity.ai.attributes.AttributeInstance(net.minecraft.world.entity.ai.attributes.Attributes.SCALE, x -> {}); int[] id = ids.get(a.getUUID()); if (id == null) return m; eids.put(a.getId(), a.getUUID()); /* a new number after a portal, and what follows goes by the number */ tall.setBaseValue(size(id));
            return new ClientboundBundlePacket(List.of(new ClientboundAddEntityPacket(a.getId(), a.getUUID(), a.getX(), a.getY(), a.getZ(), a.getXRot(), a.getYRot(), id[0] == 1 ? net.minecraft.world.entity.EntityTypes.HOGLIN : net.minecraft.world.entity.EntityTypes.WITHER_SKELETON, a.getData(), a.getMovement(), a.getYHeadRot()), new ClientboundUpdateAttributesPacket(a.getId(), List.of(tall))));
        }
        if (m instanceof ClientboundUpdateAttributesPacket u && eids.get(u.getEntityId()) instanceof UUID who && ids.get(who) instanceof int[] id && u.getValues().stream().anyMatch(v -> v.attribute().equals(net.minecraft.world.entity.ai.attributes.Attributes.SCALE))) {
            var l = new ArrayList<net.minecraft.world.entity.ai.attributes.AttributeInstance>(); for (var v : u.getValues()) { var i = new net.minecraft.world.entity.ai.attributes.AttributeInstance(v.attribute(), x -> {}); boolean big = v.attribute().equals(net.minecraft.world.entity.ai.attributes.Attributes.SCALE); i.setBaseValue(big ? size(id) : v.base()); if (!big) v.modifiers().forEach(i::addTransientModifier); l.add(i); }
            return new ClientboundUpdateAttributesPacket(u.getEntityId(), l);
        }
        if (m instanceof ClientboundSetEntityDataPacket d && eids.containsKey(d.id()) && d.packedItems().stream().anyMatch(v -> v.id() > 15)) { // 16 and up are an enderman's own; a skeleton has none, and their game would drop the connection
            var l = d.packedItems().stream().filter(v -> v.id() <= 15).toList(); return l.isEmpty() ? null : new ClientboundSetEntityDataPacket(d.id(), (List<SynchedEntityData.DataValue<?>>) (List<?>) l);
        }
        return m;
    }
    private boolean pieces(Player p) { return hasPack.contains(p.getUniqueId()) && !bedrock(p); }
    @EventHandler public void onTrack(PlayerTrackEntityEvent e) { One g = all.get(e.getEntity().getUniqueId()); if (g != null && !pieces(e.getPlayer())) g.plain.put(e.getPlayer().getUniqueId(), 10); }
    @EventHandler public void onUntrack(PlayerUntrackEntityEvent e) { One g = all.get(e.getEntity().getUniqueId()); if (g != null) g.plain.remove(e.getPlayer().getUniqueId()); }
    @EventHandler public void onJoin(PlayerJoinEvent e) { Player p = e.getPlayer(); hasPack.remove(p.getUniqueId()); offerPack(p); }
    private void offerPack(Player p) { String url = packUrl; if (url != null && !bedrock(p)) p.addResourcePack(PACK, url, hash, "This lets you see the new endermen properly.", false); }
    /** Java players are only sent to the address if it holds exactly the pack this plugin was built with. Until then they see the game's own endermen. */
    private void checkPack() {
        String set = getConfig().getString("java-pack-url"), url = set == null ? "" : set.trim(); packUrl = null;
        if (web != null) { web.stop(0); web = null; }
        if (url.isEmpty()) { getLogger().info("No java-pack-url, so Java players see the game's own endermen"); return; }
        if (url.equals("local")) try {
            web = HttpServer.create(new InetSocketAddress("127.0.0.1", PORT), 0);
            web.createContext("/oddenders.zip", x -> { x.getResponseHeaders().set("Content-Type", "application/zip"); x.sendResponseHeaders(200, pack.length); try (OutputStream o = x.getResponseBody()) { o.write(pack); } }); web.start();
            url = "http://127.0.0.1:" + PORT + "/oddenders.zip";
        } catch (IOException e) { getLogger().warning("Could not serve the Java pack: " + e.getMessage()); return; }
        String at = url;
        getServer().getScheduler().runTaskAsynchronously(this, () -> {
            String wrong;
            try (var http = java.net.http.HttpClient.newBuilder().followRedirects(java.net.http.HttpClient.Redirect.NORMAL).connectTimeout(java.time.Duration.ofSeconds(15)).build()) {
                var r = http.send(java.net.http.HttpRequest.newBuilder(java.net.URI.create(at)).timeout(java.time.Duration.ofSeconds(30)).build(), java.net.http.HttpResponse.BodyHandlers.ofByteArray());
                wrong = r.statusCode() != 200 ? "it answered " + r.statusCode() : Arrays.equals(r.body(), pack) ? null : "it holds a different file";
            } catch (Exception e) { wrong = e.getClass().getSimpleName() + " " + e.getMessage(); }
            String why = wrong; if (!isEnabled()) return;
            getServer().getScheduler().runTask(this, () -> {
                if (why == null) { packUrl = at; getLogger().info("Java pack checked and ready"); Bukkit.getOnlinePlayers().stream().filter(p -> !hasPack.contains(p.getUniqueId())).forEach(this::offerPack); }
                else getLogger().warning("Java pack not used: " + why + ". Java players see the game's own endermen. Fix it, then type: enders pack");
            });
        });
    }
    @EventHandler public void onPack(PlayerResourcePackStatusEvent e) {
        if (!PACK.equals(e.getID())) return; Player p = e.getPlayer(); getLogger().info("Java pack: " + e.getStatus()); if (e.getStatus() != PlayerResourcePackStatusEvent.Status.SUCCESSFULLY_LOADED) return;
        hasPack.add(p.getUniqueId()); calm(p); List<One> near = List.copyOf(all.values());
        for (One g : near) { g.plain.remove(p.getUniqueId()); p.hideEntity(this, g.mob); if (g.body != null) g.body.show(p); }                         // away and back, so their game is told again, the new way
        getServer().getScheduler().runTaskLater(this, () -> { if (p.isOnline()) for (One g : near) if (g.mob.isValid()) p.showEntity(this, g.mob); }, 2);
    }
    @EventHandler public void onQuit(PlayerQuitEvent e) { UUID u = e.getPlayer().getUniqueId(); hasPack.remove(u); for (One g : all.values()) { g.plain.remove(u); if (g.body != null) g.body.hide(e.getPlayer()); } }

    // ---- the wind
    /** In daylight the game sends him off about once a second until he finds shade. With a second to come back together he would never be whole, so there he waits. */
    @EventHandler(ignoreCancelled = true) public void onEscape(com.destroystokyo.paper.event.entity.EndermanEscapeEvent e) {
        One g = all.get(e.getEntity().getUniqueId()); if (g == null || g.body == null) return; int since = Bukkit.getCurrentTick() - g.blinked;
        switch (e.getReason()) { case RUNAWAY -> { if (since < 120) e.setCancelled(true); } case STARE -> { if (since < 30) e.setCancelled(true); } default -> { } }
    }
    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true) public void onTeleport(EntityTeleportEvent e) {
        One g = all.get(e.getEntity().getUniqueId()); if (g == null || g.body == null || e.getTo() == null || e.getFrom().getWorld().equals(e.getTo().getWorld()) && e.getFrom().distanceSquared(e.getTo()) < 1) return;
        g.blinked = Bukkit.getCurrentTick(); g.gone = 4; g.body.blink();
    }
    @EventHandler(priority = EventPriority.MONITOR) public void onHit(EntityDamageByEntityEvent e) { One g = all.get(e.getDamager().getUniqueId()); if (g != null && g.mind != null) { g.mind.strike = 5; g.mind.hits++; } }
    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true) public void onHurt(EntityDamageEvent e) { One g = all.get(e.getEntity().getUniqueId()); if (g != null && g.body != null) g.body.hurt(); }
    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true) public void onDeath(EntityDeathEvent e) {
        One g = all.get(e.getEntity().getUniqueId()); if (g == null) return; forget(g); if (g.body != null) { g.body.die(); dust.add(g.body); }
        for (UUID u : g.plain.keySet()) if (Bukkit.getPlayer(u) instanceof Player p) { g.flags = flags(g.mob); tell(g, p); }
    }

    // ---- for operators
    @Override public boolean onCommand(CommandSender s, Command c, String label, String[] a) {
        String w = a.length == 0 ? "come" : a[0].toLowerCase(Locale.ROOT); int n = 1; Player p = s instanceof Player q ? q : null; Material m = Material.GRASS_BLOCK; String look = null; boolean named = false;
        for (int i = 1; i < a.length; i++) { if (rigs.containsKey(a[i].toLowerCase(Locale.ROOT))) look = a[i].toLowerCase(Locale.ROOT); else if (a[i].matches("\\d{1,2}")) n = Integer.parseInt(a[i]); else if (Bukkit.getPlayerExact(a[i]) instanceof Player q) p = q; else if (Material.matchMaterial(a[i]) instanceof Material q && q.isBlock()) { m = q; named = true; } else { s.sendMessage("I don't know \"" + a[i] + "\"."); return true; } }
        switch (w) {
            case "come", "crowd", "show" -> {
                if (p == null) { s.sendMessage("Say who for: enders come NAME"); return true; }
                n = w.equals("crowd") ? Math.clamp(n, 1, 30) : 1; int made = 0; Location l = p.getLocation(); double yaw = Math.toRadians(l.getYaw());
                for (int i = 0; i < n && all.size() < 40; i++) {
                    int row = i / 6, col = i % 6; double side = n == 1 ? 0 : (col - 2.5) * 2.4, far = (w.equals("show") ? 4 : 8) + row * 2.6; Location ok = ground(l.clone().add(-Math.sin(yaw) * far - Math.cos(yaw) * side, 0, Math.cos(yaw) * far - Math.sin(yaw) * side)); if (ok == null) continue;
                    ok.setYaw(l.getYaw() + 180); ok.setPitch(0); One g = make(ok, look != null ? look : w.equals("crowd") ? List.of("slender", "folded", "slender", "slender", "unraveled", "slender", "folded", "slender", "slender", "folded").get(i % 10) : "slender"); if (g != null) { made++; if (w.equals("show")) g.mob.setAware(false); }
                }
                s.sendMessage(made == 0 ? "No room here. Try somewhere more open." : w.equals("show") ? "He stands still. Try /enders stare, /enders blink, " + (all.values().stream().anyMatch(g -> g.look.equals("folded")) ? "/enders jump" : all.values().stream().anyMatch(g -> g.look.equals("slender")) ? "/enders block" : "/enders come unraveled") + ", /enders walk." : made == 1 ? "Here he comes. Don't look him in the face." : made + " of them.");
                if (made > 0 && w.equals("come") && p.getGameMode() == GameMode.CREATIVE) s.sendMessage("Endermen ignore you in creative. For a fight: /gamemode survival");
            }
            case "stare" -> { for (One g : all.values()) g.mind.demo = 100; s.sendMessage(all.isEmpty() ? "Nobody here." : "Now you've done it."); }
            case "blink" -> { int k = 0; for (One g : List.copyOf(all.values())) if (!g.body.gathering() && hop(g)) k++; s.sendMessage(k == 0 ? "Nobody here could." : "Gone with the wind."); }
            case "block" -> { for (One g : all.values()) if (g.look.equals("slender")) g.mob.setCarriedBlock(g.mob.getCarriedBlock() == null || g.mob.getCarriedBlock().getMaterial().isAir() || named ? m.createBlockData() : null); s.sendMessage(all.isEmpty() ? "Nobody here." : "Done."); }
            case "jump" -> { int k = 0; for (One g : all.values()) if (g.look.equals("folded")) { g.mind.jump(); k++; } s.sendMessage(k == 0 ? "Only the Folded One jumps: /enders show folded" : "Hop."); }
            case "stay", "walk" -> { boolean go = w.equals("walk"); for (One g : all.values()) { g.mob.setAware(go); if (!go) { g.mob.getPathfinder().stopPathfinding(); var h = ((CraftMob) g.mob).getHandle(); h.xxa = 0; h.zza = 0; } } s.sendMessage(go ? "Off they go." : "Standing still."); }
            case "pack" -> { reloadConfig(); checkPack(); s.sendMessage("Settings read again. The server log says whether the Java pack is ready."); }
            case "remove" -> { int k = all.size(); for (One g : List.copyOf(all.values())) { if (g.body != null) g.body.remove(); g.mob.remove(); forget(g); } s.sendMessage("Removed " + k + "."); }
            default -> { return false; }
        }
        return true;
    }
    /** A short jump, so the person who asked can see both ends of it. */
    private boolean hop(One g) {
        for (int i = 0; i < 12; i++) { double w = Math.random() * Math.PI * 2; Location l = g.mob.getLocation(), to = ground(l.clone().add(Math.cos(w) * 6, 0, Math.sin(w) * 6)); if (to == null) continue; to.setYaw(l.getYaw()); to.setPitch(l.getPitch()); l.getWorld().playSound(l, Sound.ENTITY_ENDERMAN_TELEPORT, SoundCategory.HOSTILE, 1, 1); if (g.mob.teleport(to)) { to.getWorld().playSound(to, Sound.ENTITY_ENDERMAN_TELEPORT, SoundCategory.HOSTILE, 1, 1); return true; } }
        return false;
    }
    @Override public List<String> onTabComplete(CommandSender s, Command c, String label, String[] a) { if (a.length > 1) { List<String> o = new ArrayList<>(rigs.keySet()); for (Player p : getServer().getOnlinePlayers()) o.add(p.getName()); o.removeIf(x -> !x.toLowerCase(Locale.ROOT).startsWith(a[a.length - 1].toLowerCase(Locale.ROOT))); return o; } List<String> o = new ArrayList<>(List.of("come", "crowd", "show", "stare", "blink", "block", "jump", "stay", "walk", "remove", "pack")); o.removeIf(x -> !x.startsWith(a[0].toLowerCase(Locale.ROOT))); return o; }
    private static Location ground(Location at) {
        for (int d : new int[]{0, 1, -1, 2, -2, 3, -3}) { Location q = at.clone().add(0, d, 0); if (q.getBlock().isPassable() && !q.getBlock().isLiquid() && q.clone().add(0, 1, 0).getBlock().isPassable() && q.clone().add(0, 2, 0).getBlock().isPassable() && q.clone().add(0, -1, 0).getBlock().isSolid()) { q.setY(q.getBlockY()); return q; } }
        return null;
    }
}
