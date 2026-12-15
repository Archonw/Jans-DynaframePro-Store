package de.archonw.framecompanion;

import android.content.Context;
import android.content.SharedPreferences;

import org.json.JSONArray;
import org.json.JSONObject;

import java.util.ArrayList;
import java.util.List;

/**
 * Frame Deck (0.8.0): a Stream-Deck-like grid of big buttons for an old phone. This class is the layout:
 * levels ("folders") of tiles, saved as JSON in app-private storage. The first level is "home"; every
 * folder tile opens another level. Three folder kinds fill themselves from the frame (all playlists,
 * all scenes and games, all automations), so nothing has to be set up by hand.
 */
final class Deck {

    // ---- what a tile does
    static final String PREV = "prev", PLAYPAUSE = "playpause", NEXT = "next", STOP = "stop", SHUFFLE = "shuffle",
            SCREEN = "screen", SCREEN_ON = "screen-on", SCREEN_OFF = "screen-off", ALL_OFF = "all-off", ALL_ON = "all-on",
            VOL_UP = "vol-up", VOL_DOWN = "vol-down", MUTE = "mute",
            PLAYLIST = "playlist", SCENE = "scene", AUTOMATION = "automation",
            FOLDER = "folder", AUTO_PLAYLISTS = "auto-playlists", AUTO_SCENES = "auto-scenes", AUTO_AUTOMATIONS = "auto-automations",
            // 0.8.3: remote frames (folder of all, one remote frame as folder, its on/off and what it shows)
            AUTO_REMOTES = "auto-remotes", REMOTE = "remote", RF_POWER = "rf-power", RF_SRC = "rf-src";

    static final String HOME = "home";

    /** Tile colours (index stored in the tile). 0 = neutral glass. */
    static final int[] COLORS = {
            0x33FFFFFF, 0xFFD8A13B, 0xFF3D7BD9, 0xFF8B5CF6, 0xFF14A098, 0xFF3FA34D, 0xFFE0702A, 0xFFD94552, 0xFFDB4FA0, 0xFF5B6475};

    /** Icons offered in the tile editor (Bootstrap Icons code points, all in the bundled font). */
    static final int[] ICONS = {
            0xf4f4, 0xf4c3, 0xf563, 0xf557, 0xf592, 0xf544, 0xf302, 0xf4ff, 0xf497, 0xf5a2, 0xf610, 0xf60a, 0xf60c,
            0xf2cb, 0xf2ca, 0xf42b, 0xf3c3, 0xf219, 0xf675, 0xf2d4, 0xf448, 0xf2fa, 0xf5e6, 0xf589, 0xf495, 0xf5a1,
            0xf56d, 0xf3eb, 0xf5e1, 0xf415, 0xf586, 0xf882, 0xf468, 0xf46c, 0xf424, 0xf49e, 0xf6df, 0xf48d, 0xf706,
            0xf7ea, 0xf192, 0xf4a3, 0xf1e8, 0xf2bd, 0xf7cc, 0xf81c, 0xf7e0, 0xf4b0, 0xf189, 0xf291, 0xf101, 0xf4cf,
            0xf77a, 0xf324, 0xf5ed, 0xf6a6, 0xf3f8, 0xf459, 0xf7f6, 0xf3cd, 0xf617, 0xf844, 0xf1de, 0xf3d7, 0xf504};

    static final int I_FOLDER = 0xf3d7, I_TV = 0xf5ed, I_CONTROLLER = 0xf2d4, I_LIGHTNING = 0xf46c, I_COLLECTION = 0xf2ca,
            I_GRID = 0xf3f8, I_STAR = 0xf586, I_MOON = 0xf497, I_POWER = 0xf4ff;

    private final SharedPreferences p;
    JSONObject root;

    Deck(Context c) {
        p = c.getSharedPreferences("framecompanion", Context.MODE_PRIVATE);
        try { root = new JSONObject(p.getString("deck", "")); } catch (Exception e) { root = null; }
        if (root == null || root.optJSONObject("folders") == null) root = defaults(c, new Store(c));
        else if (!root.optBoolean("rfAdded")) {
            // 0.8.3: older decks get the Remote Frames folder as first button of "More" (or Home if there is no More)
            JSONObject fs = root.optJSONObject("folders");
            String target = fs.optJSONObject("more") != null ? "more" : HOME;
            JSONArray old = tiles(target), now = new JSONArray();
            now.put(tile(AUTO_REMOTES, null, c.getString(R.string.deck_remotes), 0, 9));
            for (int i = 0; i < old.length(); i++) now.put(old.opt(i));
            put(folder(target), "tiles", now);
            put(root, "rfAdded", true);
            save();
        }
    }

    void save() { p.edit().putString("deck", root.toString()).apply(); }

    boolean isNew() { return !p.contains("deck"); }

    // ---- settings
    String host() { return root.optString("host", ""); }
    void setHost(String h) { put(root, "host", h); }
    /** 0 = automatic (landscape 4 x 3, portrait 3 x 4). */
    int cols() { return root.optInt("cols", 0); }
    int rows() { return root.optInt("rows", 0); }
    void setGrid(int c, int r) { put(root, "cols", c); put(root, "rows", r); }
    /** landscape | portrait | auto */
    String orientation() { return root.optString("orientation", "landscape"); }
    void setOrientation(String o) { put(root, "orientation", o); }
    /** Minutes without a touch until the phone screen dims (0 = never). */
    int dimMinutes() { return root.optInt("dim", 2); }
    void setDimMinutes(int m) { put(root, "dim", m); }
    boolean keepOn() { return root.optBoolean("keepOn", true); }
    void setKeepOn(boolean on) { put(root, "keepOn", on); }
    boolean labels() { return root.optBoolean("labels", true); }
    void setLabels(boolean on) { put(root, "labels", on); }

    /** Open the deck instead of the frame list when the app starts. */
    static boolean startHere(Context c) {
        return c.getSharedPreferences("framecompanion", Context.MODE_PRIVATE).getBoolean("deckStart", false);
    }

    static void setStartHere(Context c, boolean on) {
        c.getSharedPreferences("framecompanion", Context.MODE_PRIVATE).edit().putBoolean("deckStart", on).apply();
    }

    // ---- folders and tiles
    JSONObject folder(String id) {
        JSONObject f = root.optJSONObject("folders").optJSONObject(id);
        if (f == null) {
            f = new JSONObject();
            put(f, "name", id);
            put(f, "tiles", new JSONArray());
            put(root.optJSONObject("folders"), id, f);
        }
        if (f.optJSONArray("tiles") == null) put(f, "tiles", new JSONArray());
        return f;
    }

    JSONArray tiles(String folderId) { return folder(folderId).optJSONArray("tiles"); }

    String newFolder(String name) {
        String id = "f" + Long.toString(System.currentTimeMillis(), 36);
        JSONObject f = new JSONObject();
        put(f, "name", name);
        put(f, "tiles", new JSONArray());
        put(root.optJSONObject("folders"), id, f);
        return id;
    }

    /** Removes folders no tile points to any more. */
    void tidy() {
        java.util.Set<String> used = new java.util.HashSet<>();
        used.add(HOME);
        JSONObject fs = root.optJSONObject("folders");
        boolean again = true;
        while (again) {
            again = false;
            for (String id : new ArrayList<>(used)) {
                JSONArray t = fs.optJSONObject(id) == null ? null : fs.optJSONObject(id).optJSONArray("tiles");
                if (t == null) continue;
                for (int i = 0; i < t.length(); i++) {
                    JSONObject x = t.optJSONObject(i);
                    if (x != null && FOLDER.equals(x.optString("t")) && used.add(x.optString("target"))) again = true;
                }
            }
        }
        List<String> drop = new ArrayList<>();
        java.util.Iterator<String> it = fs.keys();
        while (it.hasNext()) { String k = it.next(); if (!used.contains(k)) drop.add(k); }
        for (String k : drop) fs.remove(k);
    }

    static JSONObject tile(String type, String target, String label, int icon, int color) {
        JSONObject t = new JSONObject();
        put(t, "t", type);
        if (target != null) put(t, "target", target);
        if (label != null) put(t, "label", label);
        if (icon != 0) put(t, "icon", icon);
        put(t, "color", color);
        return t;
    }

    static boolean isFolder(String type) {
        return FOLDER.equals(type) || AUTO_PLAYLISTS.equals(type) || AUTO_SCENES.equals(type) || AUTO_AUTOMATIONS.equals(type)
                || AUTO_REMOTES.equals(type) || REMOTE.equals(type);
    }

    static boolean needsTarget(String type) {
        return PLAYLIST.equals(type) || SCENE.equals(type) || AUTOMATION.equals(type) || REMOTE.equals(type);
    }

    /** Icon a type gets when the tile has none of its own. */
    static int defaultIcon(String type) {
        switch (type) {
            case PREV: return Ui.I_PREV;
            case PLAYPAUSE: return Ui.I_PLAY;
            case NEXT: return Ui.I_NEXT;
            case STOP: return Ui.I_STOP;
            case SHUFFLE: return Ui.I_SHUFFLE;
            case SCREEN: return Ui.I_DISPLAY;
            case SCREEN_ON: return Ui.I_SUN;
            case SCREEN_OFF: return I_MOON;
            case ALL_OFF: return I_POWER;
            case ALL_ON: return I_POWER;
            case VOL_UP: return Ui.I_VOL_UP;
            case VOL_DOWN: return Ui.I_VOL_DOWN;
            case MUTE: return Ui.I_VOL_MUTE;
            case PLAYLIST: return Ui.I_PLAYLIST;
            case SCENE: return I_CONTROLLER;
            case AUTOMATION: return I_LIGHTNING;
            case AUTO_PLAYLISTS: return I_COLLECTION;
            case AUTO_SCENES: return I_CONTROLLER;
            case AUTO_AUTOMATIONS: return I_LIGHTNING;
            case AUTO_REMOTES: return Ui.I_LAYERS;
            case REMOTE: return I_TV;
            case RF_POWER: return I_POWER;
            case RF_SRC: return Ui.I_PLAY;
            default: return I_FOLDER;
        }
    }

    static int defaultColor(String type) {
        switch (type) {
            case SCREEN: case SCREEN_ON: case SCREEN_OFF: case ALL_OFF: case ALL_ON: return 6;
            case PLAYLIST: case AUTO_PLAYLISTS: return 2;
            case SCENE: case AUTO_SCENES: return 3;
            case AUTOMATION: case AUTO_AUTOMATIONS: return 4;
            case FOLDER: return 1;
            case AUTO_REMOTES: case REMOTE: return 9;
            case RF_POWER: return 6;
            default: return 0;
        }
    }

    /** Type label shown in the action list and as default tile text. */
    static int typeName(String type) {
        switch (type) {
            case PREV: return R.string.deck_prev;
            case PLAYPAUSE: return R.string.deck_playpause;
            case NEXT: return R.string.deck_next;
            case STOP: return R.string.deck_stop;
            case SHUFFLE: return R.string.deck_shuffle;
            case SCREEN: return R.string.deck_screen;
            case SCREEN_ON: return R.string.deck_screen_on;
            case SCREEN_OFF: return R.string.deck_screen_off;
            case ALL_OFF: return R.string.deck_all_off;
            case ALL_ON: return R.string.deck_all_on;
            case VOL_UP: return R.string.deck_vol_up;
            case VOL_DOWN: return R.string.deck_vol_down;
            case MUTE: return R.string.deck_mute;
            case PLAYLIST: return R.string.deck_playlist;
            case SCENE: return R.string.deck_scene;
            case AUTOMATION: return R.string.deck_automation;
            case AUTO_PLAYLISTS: return R.string.deck_auto_playlists;
            case AUTO_SCENES: return R.string.deck_auto_scenes;
            case AUTO_AUTOMATIONS: return R.string.deck_auto_automations;
            case AUTO_REMOTES: return R.string.deck_remotes;
            case REMOTE: return R.string.deck_remote;
            case RF_POWER: return R.string.deck_rf_power;
            case RF_SRC: return R.string.deck_rf_src;
            default: return R.string.deck_folder;
        }
    }

    /** All actions in the order of the "Choose action" list. */
    static final String[] TYPES = {PREV, PLAYPAUSE, NEXT, STOP, SHUFFLE, SCREEN, SCREEN_ON, SCREEN_OFF, ALL_OFF, ALL_ON,
            VOL_DOWN, VOL_UP, MUTE, PLAYLIST, SCENE, AUTOMATION, REMOTE, FOLDER, AUTO_PLAYLISTS, AUTO_SCENES, AUTO_AUTOMATIONS, AUTO_REMOTES};

    /**
     * The ready-made deck (sized for a small phone in landscape, 4 x 3):
     * home = playback and screen, then Playlists / Scenes & games / Automations / More.
     */
    static JSONObject defaults(Context c, Store store) {
        JSONObject r = new JSONObject();
        JSONObject fs = new JSONObject();
        put(r, "folders", fs);
        put(r, "rfAdded", true);
        Frame last = store.lastFrame();
        if (last != null) put(r, "host", last.host);

        JSONArray home = new JSONArray();
        for (String t : new String[]{PREV, PLAYPAUSE, NEXT, STOP, SCREEN, SHUFFLE, VOL_DOWN, VOL_UP})
            home.put(tile(t, null, null, 0, defaultColor(t)));
        home.put(tile(AUTO_PLAYLISTS, null, c.getString(R.string.deck_playlists), 0, 2));
        home.put(tile(AUTO_SCENES, null, c.getString(R.string.deck_scenes), 0, 3));
        home.put(tile(AUTO_AUTOMATIONS, null, c.getString(R.string.deck_automations), 0, 4));
        home.put(tile(FOLDER, "more", c.getString(R.string.deck_more), Ui.I_DOTS, 1));
        put(fs, HOME, folderObj(c.getString(R.string.deck_home), home));

        JSONArray more = new JSONArray();
        more.put(tile(AUTO_REMOTES, null, c.getString(R.string.deck_remotes), 0, 9));
        more.put(tile(MUTE, null, null, 0, 0));
        more.put(tile(SCREEN_ON, null, null, 0, 6));
        more.put(tile(SCREEN_OFF, null, null, 0, 6));
        more.put(tile(ALL_OFF, null, null, 0, 7));
        more.put(tile(ALL_ON, null, null, 0, 5));
        // one screen button for each other saved frame (e.g. a second frame in the garden window)
        for (Frame f : store.saved()) {
            if (last != null && f.host.equals(last.host)) continue;
            JSONObject t = tile(SCREEN, null, f.name, Ui.I_DISPLAY, 6);
            put(t, "host", f.host);
            more.put(t);
        }
        more.put(tile(FOLDER, "favourites", c.getString(R.string.deck_favourites), I_STAR, 1));
        put(fs, "more", folderObj(c.getString(R.string.deck_more), more));
        put(fs, "favourites", folderObj(c.getString(R.string.deck_favourites), new JSONArray()));
        return r;
    }

    private static JSONObject folderObj(String name, JSONArray tiles) {
        JSONObject f = new JSONObject();
        put(f, "name", name);
        put(f, "tiles", tiles);
        return f;
    }

    void reset(Context c, Store store) {
        String h = host();
        root = defaults(c, store);
        if (!h.isEmpty()) setHost(h);
    }

    static void put(JSONObject o, String k, Object v) {
        try { o.put(k, v); } catch (Exception ignored) { }
    }
}
