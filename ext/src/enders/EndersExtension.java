package enders;
import java.util.*;
import org.geysermc.event.subscribe.Subscribe;
import org.geysermc.geyser.api.entity.custom.CustomEntityDefinition;
import org.geysermc.geyser.api.entity.data.GeyserEntityDataTypes;
import org.geysermc.geyser.api.event.java.ServerSpawnEntityEvent;
import org.geysermc.geyser.api.event.lifecycle.*;
import org.geysermc.geyser.api.extension.Extension;
import org.geysermc.geyser.api.util.Identifier;

/** Shows Bedrock players each new enderman's own body, and lets the plugin tell it what has changed. */
public class EndersExtension implements Extension {
    private static final Identifier ID = Identifier.of("oddenders:ender"), FOLD = Identifier.of("oddenders:folded"), GHOST = Identifier.of("oddenders:unraveled"); private final CustomEntityDefinition body = CustomEntityDefinition.of(ID), folded = CustomEntityDefinition.of(FOLD), ghost = CustomEntityDefinition.of(GHOST);
    @Subscribe public void onDefine(GeyserDefineEntitiesEvent e) { e.register(body); e.register(folded); e.register(ghost); logger().info("3 enderman bodies registered"); }
    @Subscribe public void onProperties(GeyserDefineEntityPropertiesEvent e) {
        var p = System.getProperties(); p.put("oddenders.block", e.registerIntegerProperty(ID, Identifier.of("enders:block"), 0, 16, 0)); for (String n : new String[]{"angry", "strike", "gone"}) p.put("oddenders." + n, e.registerBooleanProperty(ID, Identifier.of("enders:" + n), false)); for (String n : new String[]{"angry", "strike", "gone", "leap"}) { p.put("oddenders.folded." + n, e.registerBooleanProperty(FOLD, Identifier.of("enders:" + n), false)); p.put("oddenders.unraveled." + n, e.registerBooleanProperty(GHOST, Identifier.of("enders:" + n), false)); } for (String n : new String[]{"phase", "hip", "sho", "fa", "fb"}) p.put("oddenders." + n, e.registerFloatProperty(ID, Identifier.of("enders:" + n), -1f, 16f, -1f)); for (String n : new String[]{"phase", "hip", "sho", "fa", "fb", "fc", "fd"}) p.put("oddenders.folded." + n, e.registerFloatProperty(FOLD, Identifier.of("enders:" + n), -1f, 16f, -1f)); p.put("oddenders.low", e.registerFloatProperty(ID, Identifier.of("enders:low"), 0f, 1f, 0f)); p.put("oddenders.unraveled.low", e.registerFloatProperty(GHOST, Identifier.of("enders:low"), 0f, 1f, 0f)); logger().info("enderman properties registered");
    }
    @Subscribe public void onSpawn(ServerSpawnEntityEvent e) { if (System.getProperties().get("oddenders.ids") instanceof Map<?, ?> ids && ids.get(e.uuid()) instanceof int[] look) { e.definition(look[0] == 1 ? folded : look[0] == 2 ? ghost : body); e.preSpawnConsumer(z -> z.override(GeyserEntityDataTypes.SCALE, 1f)); } }
}
