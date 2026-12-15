package de.archonw.framecompanion;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.content.pm.ActivityInfo;
import android.content.res.Configuration;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.LinearGradient;
import android.graphics.Paint;
import android.graphics.RectF;
import android.graphics.Shader;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.text.InputType;
import android.text.Layout;
import android.text.StaticLayout;
import android.text.TextPaint;
import android.text.TextUtils;
import android.view.Gravity;
import android.view.HapticFeedbackConstants;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.IOException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * Frame Deck (0.8.0): the phone becomes a Stream-Deck-like control pad for a DynaFrame. Full screen grid of
 * big buttons, levels like folders (Back is always the first button inside a level), live folders for all
 * playlists / scenes / automations, long-press a button to change it. Made for an old phone that stays on
 * (keeps the screen on, dims when nobody touches it, shifts a little against burn-in).
 */
public class DeckActivity extends Activity {

    private static final long POLL_MS = 4000, POLL_DIMMED_MS = 15000, SHIFT_MS = 180000;

    private Store store;
    private Deck deck;
    private Frame frame;
    private final Handler main = new Handler(Looper.getMainLooper());

    /** Open levels: folder id, or "auto:<type>" for the live folders. Home is always first. */
    private final List<String> stack = new ArrayList<>();
    private final Map<String, String> levelNames = new HashMap<>();
    private int page;
    private boolean edit, visible, dimmed, polling;

    // frame state (deck frame)
    private boolean running, paused, reachable;
    private Boolean screenOn, shuffle, muted;
    private Set<String> active = new HashSet<>();
    private String currentScene = "";
    private String nowPlaying = "";

    // live folders
    private final Map<String, List<JSONObject>> auto = new HashMap<>();
    private final Set<String> loading = new HashSet<>();
    private final Map<String, String> autoError = new HashMap<>();

    private FrameLayout root;
    private LinearLayout content, grid;
    private TextView back, title, now, frameLabel, gear, done;
    private View dim;
    private final List<TileView> tileViews = new ArrayList<>();

    @Override
    protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        store = new Store(this);
        deck = new Deck(this);
        if (deck.isNew()) deck.save();
        stack.add(Deck.HOME);
        pickFrame();
        build();
        applyWindow();
    }

    private void pickFrame() {
        frame = store.find(deck.host());
        if (frame == null) frame = store.lastFrame();
        if (frame == null && !store.saved().isEmpty()) frame = store.saved().get(0);
        if (frame != null && !frame.host.equals(deck.host())) { deck.setHost(frame.host); deck.save(); }
    }

    // ------------------------------------------------------------------ window: full screen, awake, orientation

    private void applyWindow() {
        String o = deck.orientation();
        setRequestedOrientation("portrait".equals(o) ? ActivityInfo.SCREEN_ORIENTATION_SENSOR_PORTRAIT
                : "auto".equals(o) ? ActivityInfo.SCREEN_ORIENTATION_FULL_USER : ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE);
        if (deck.keepOn()) getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        else getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        if (Build.VERSION.SDK_INT >= 27) setShowWhenLocked(deck.keepOn());
        getWindow().setStatusBarColor(Color.BLACK);
        getWindow().setNavigationBarColor(Color.BLACK);
        immersive();
    }

    private void immersive() {
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN
                | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus) immersive();
    }

    @Override
    public void onConfigurationChanged(Configuration c) {
        super.onConfigurationChanged(c);
        page = 0;
        render();
    }

    @Override
    protected void onResume() {
        super.onResume();
        visible = true;
        Frame fresh = frame == null ? null : store.find(frame.host);
        if (fresh != null) frame = fresh;
        if (frame == null) { pickFrame(); build(); }
        wake();
        startPolling();
        main.postDelayed(shift, SHIFT_MS);
    }

    @Override
    protected void onPause() {
        visible = false;
        main.removeCallbacks(poll);
        main.removeCallbacks(dimLater);
        main.removeCallbacks(shift);
        polling = false;
        super.onPause();
    }

    @Override
    public void onBackPressed() {
        if (stack.size() > 1) { up(); return; }
        if (edit) { setEdit(false); return; }
        if (isTaskRoot()) { startActivity(new Intent(this, MainActivity.class).putExtra("noDeck", true)); finish(); return; }
        super.onBackPressed();
    }

    // ------------------------------------------------------------------ dim when idle, burn-in shift

    private final Runnable dimLater = new Runnable() {
        @Override public void run() {
            if (!visible || deck.dimMinutes() <= 0 || edit) return;
            dimmed = true;
            WindowManager.LayoutParams lp = getWindow().getAttributes();
            lp.screenBrightness = 0.01f;
            getWindow().setAttributes(lp);
            dim.setVisibility(View.VISIBLE);
            dim.animate().alpha(0.82f).setDuration(1200).start();
        }
    };

    private void wake() {
        main.removeCallbacks(dimLater);
        if (dimmed) {
            dimmed = false;
            WindowManager.LayoutParams lp = getWindow().getAttributes();
            lp.screenBrightness = WindowManager.LayoutParams.BRIGHTNESS_OVERRIDE_NONE;
            getWindow().setAttributes(lp);
            dim.animate().cancel();
            dim.setAlpha(0f);
            dim.setVisibility(View.GONE);
            main.removeCallbacks(poll);
            main.post(poll);
        }
        if (deck.dimMinutes() > 0) main.postDelayed(dimLater, deck.dimMinutes() * 60000L);
    }

    private boolean swallow;

    @Override
    public boolean dispatchTouchEvent(MotionEvent ev) {
        if (ev.getActionMasked() == MotionEvent.ACTION_DOWN) {
            // the first touch on a dimmed deck only wakes it, it does not press a button
            swallow = dimmed;
            wake();
        }
        if (swallow) {
            if (ev.getActionMasked() == MotionEvent.ACTION_UP || ev.getActionMasked() == MotionEvent.ACTION_CANCEL) swallow = false;
            return true;
        }
        return super.dispatchTouchEvent(ev);
    }

    private final Runnable shift = new Runnable() {
        @Override public void run() {
            if (!visible) return;
            int r = Ui.dp(DeckActivity.this, 3);
            content.setTranslationX((float) (Math.random() * 2 - 1) * r);
            content.setTranslationY((float) (Math.random() * 2 - 1) * r);
            main.postDelayed(this, SHIFT_MS);
        }
    };

    // ------------------------------------------------------------------ layout

    private void build() {
        root = new FrameLayout(this);
        root.setBackgroundColor(Color.BLACK);
        content = Ui.column(this);
        int pad = Ui.dp(this, 8);
        content.setPadding(pad, pad, pad, pad);
        root.addView(content, new FrameLayout.LayoutParams(-1, -1));

        if (frame == null) {
            LinearLayout box = Ui.column(this);
            box.setGravity(Gravity.CENTER);
            TextView t = Ui.title(this, getString(R.string.deck_no_frame), 22);
            t.setGravity(Gravity.CENTER);
            box.addView(t);
            TextView s = Ui.text(this, getString(R.string.deck_no_frame_sub), 15, Ui.MUTED, false);
            s.setGravity(Gravity.CENTER);
            s.setPadding(0, Ui.dp(this, 8), 0, Ui.dp(this, 18));
            box.addView(s);
            TextView b = Ui.primary(this, getString(R.string.deck_find_frames));
            b.setOnClickListener(v -> { startActivity(new Intent(this, MainActivity.class).putExtra("noDeck", true)); finish(); });
            box.addView(b, new LinearLayout.LayoutParams(-2, -2));
            content.setGravity(Gravity.CENTER);
            content.addView(box);
            dim = new View(this);
            dim.setVisibility(View.GONE);
            setContentView(root);
            return;
        }

        // top bar: back · level name · now playing · frame · edit done · settings
        LinearLayout bar = Ui.row(this);
        bar.setGravity(Gravity.CENTER_VERTICAL);
        bar.setPadding(Ui.dp(this, 2), 0, Ui.dp(this, 2), Ui.dp(this, 6));
        back = Ui.glassCircle(this, Ui.I_BACK, 16);
        back.setOnClickListener(v -> up());
        LinearLayout.LayoutParams cl = new LinearLayout.LayoutParams(Ui.dp(this, 36), Ui.dp(this, 36));
        cl.setMargins(0, 0, Ui.dp(this, 8), 0);
        bar.addView(back, cl);
        title = Ui.text(this, "", 17, Ui.TEXT, true);
        title.setSingleLine(true);
        title.setEllipsize(TextUtils.TruncateAt.END);
        title.setMaxWidth(Ui.dp(this, 220));
        bar.addView(title);
        now = Ui.text(this, "", 13, Ui.MUTED, false);
        now.setSingleLine(true);
        now.setEllipsize(TextUtils.TruncateAt.END);
        now.setPadding(Ui.dp(this, 12), 0, Ui.dp(this, 8), 0);
        bar.addView(now, new LinearLayout.LayoutParams(0, -2, 1f));
        frameLabel = Ui.text(this, "", 13, Ui.MUTED, true);
        frameLabel.setSingleLine(true);
        frameLabel.setMaxWidth(Ui.dp(this, 160));
        frameLabel.setEllipsize(TextUtils.TruncateAt.END);
        frameLabel.setPadding(Ui.dp(this, 8), Ui.dp(this, 6), Ui.dp(this, 8), Ui.dp(this, 6));
        frameLabel.setOnClickListener(v -> {
            if (frame != null && frame.needsKey()) login(); else chooseFrame();
        });
        bar.addView(frameLabel);
        done = Ui.button(this, getString(R.string.deck_done), 14, Ui.ACCENT, Ui.ON_ACCENT);
        done.setOnClickListener(v -> setEdit(false));
        LinearLayout.LayoutParams dl = new LinearLayout.LayoutParams(-2, Ui.dp(this, 34));
        dl.setMargins(Ui.dp(this, 6), 0, Ui.dp(this, 6), 0);
        bar.addView(done, dl);
        gear = Ui.glassCircle(this, Ui.I_GEAR, 16);
        gear.setContentDescription(getString(R.string.deck_settings));
        gear.setOnClickListener(v -> settings());
        bar.addView(gear, new LinearLayout.LayoutParams(Ui.dp(this, 36), Ui.dp(this, 36)));
        content.addView(bar, new LinearLayout.LayoutParams(-1, -2));

        grid = Ui.column(this);
        content.addView(grid, new LinearLayout.LayoutParams(-1, 0, 1f));

        dim = new View(this);
        dim.setBackgroundColor(Color.BLACK);
        dim.setAlpha(0f);
        dim.setVisibility(View.GONE);
        root.addView(dim, new FrameLayout.LayoutParams(-1, -1));
        setContentView(root);
        render();
    }

    private int[] gridSize() {
        boolean land = getResources().getConfiguration().orientation == Configuration.ORIENTATION_LANDSCAPE;
        int c = deck.cols(), r = deck.rows();
        if (c <= 0 || r <= 0) { c = land ? 4 : 3; r = land ? 3 : 4; }
        else if (!land && c > r) { int t = c; c = r; r = t; }    // same buttons, turned for portrait
        return new int[]{c, r};
    }

    /** One place in the grid. */
    private static final class Cell {
        static final int TILE = 0, BACK = 1, MORE = 2, ADD = 3, INFO = 4;
        final int kind;
        final JSONObject tile;
        final int index;          // position in the level's own tiles, -1 for live folders
        String text;
        Cell(int kind, JSONObject tile, int index) { this.kind = kind; this.tile = tile; this.index = index; }
    }

    private String level() { return stack.get(stack.size() - 1); }

    private boolean isAutoLevel() { return level().startsWith("auto:"); }

    private List<Cell> items() {
        List<Cell> out = new ArrayList<>();
        String lv = level();
        if (lv.startsWith("auto:")) {
            String type = lv.substring(5);
            List<JSONObject> list = auto.get(type);
            if (list == null) {
                Cell c = new Cell(Cell.INFO, null, -1);
                c.text = autoError.containsKey(type) ? autoError.get(type) : getString(R.string.deck_loading);
                out.add(c);
                return out;
            }
            for (JSONObject t : list) out.add(new Cell(Cell.TILE, t, -1));
            if (list.isEmpty()) {
                Cell c = new Cell(Cell.INFO, null, -1);
                c.text = getString(R.string.deck_empty_auto);
                out.add(c);
            }
            return out;
        }
        JSONArray t = deck.tiles(lv);
        for (int i = 0; i < t.length(); i++) if (t.optJSONObject(i) != null) out.add(new Cell(Cell.TILE, t.optJSONObject(i), i));
        if (edit || t.length() == 0) out.add(new Cell(Cell.ADD, null, -1));
        return out;
    }

    private void render() {
        if (grid == null) return;
        grid.removeAllViews();
        tileViews.clear();
        boolean home = stack.size() == 1;
        back.setVisibility(home ? View.GONE : View.VISIBLE);
        title.setText(levelName(level()));
        done.setVisibility(edit ? View.VISIBLE : View.GONE);
        updateBar();

        int[] cr = gridSize();
        int cols = cr[0], rows = cr[1], cap = cols * rows;
        List<Cell> list = items();
        int reserved = home ? 0 : 1;
        int avail = cap - reserved;
        int pages = 1;
        if (list.size() > avail) { avail = Math.max(1, cap - reserved - 1); pages = (list.size() + avail - 1) / avail; }
        if (page >= pages) page = 0;
        List<Cell> cells = new ArrayList<>();
        if (!home) cells.add(new Cell(Cell.BACK, null, -1));
        for (int i = page * avail; i < Math.min(list.size(), (page + 1) * avail); i++) cells.add(list.get(i));
        if (pages > 1) {
            while (cells.size() < cap - 1) cells.add(null);
            Cell m = new Cell(Cell.MORE, null, -1);
            m.text = (page + 1) + " / " + pages;
            cells.add(m);
        }

        int gap = Ui.dp(this, 6);
        for (int r = 0; r < rows; r++) {
            LinearLayout row = Ui.row(this);
            for (int c = 0; c < cols; c++) {
                int k = r * cols + c;
                Cell cell = k < cells.size() ? cells.get(k) : null;
                View v;
                if (cell == null) v = new View(this);
                else if (cell.kind == Cell.INFO) {
                    TextView tv = Ui.text(this, cell.text, 15, Ui.MUTED, false);
                    tv.setGravity(Gravity.CENTER);
                    v = tv;
                } else v = tileView(cell);
                LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(0, -1, 1f);
                lp.setMargins(gap / 2, gap / 2, gap / 2, gap / 2);
                row.addView(v, lp);
            }
            grid.addView(row, new LinearLayout.LayoutParams(-1, 0, 1f));
        }
    }

    private String levelName(String lv) {
        if (lv.startsWith("auto:")) {
            String n = levelNames.get(lv);
            return n != null ? n : getString(Deck.typeName(lv.startsWith("auto:rf:") ? Deck.REMOTE : lv.substring(5)));
        }
        if (Deck.HOME.equals(lv)) return getString(R.string.deck_title);
        return deck.folder(lv).optString("name", "");
    }

    private TileView tileView(final Cell cell) {
        final TileView v = new TileView(this);
        v.showLabel = deck.labels();
        v.edit = edit && cell.kind == Cell.TILE && cell.index >= 0;
        switch (cell.kind) {
            case Cell.BACK:
                v.set(Ui.I_BACK, getString(R.string.deck_back), Deck.COLORS[0]);
                v.setOnClickListener(x -> { tap(v); up(); });
                break;
            case Cell.MORE:
                v.set(Ui.I_RIGHT, cell.text, Deck.COLORS[0]);
                v.setOnClickListener(x -> { tap(v); page++; render(); });
                break;
            case Cell.ADD:
                v.set(Ui.I_PLUS, getString(R.string.deck_add), 0x14FFFFFF);
                v.dashed = true;
                v.setOnClickListener(x -> chooseAction(t -> {
                    deck.tiles(level()).put(t);
                    deck.save();
                    render();
                }));
                break;
            default:
                final JSONObject t = cell.tile;
                String type = t.optString("t");
                String label = t.optString("label", "");
                if (label.isEmpty()) label = getString(Deck.typeName(type));
                int icon = t.optInt("icon", 0);
                if (icon == 0) icon = Deck.defaultIcon(type);
                int ci = t.optInt("color", Deck.defaultColor(type));
                v.set(icon, label, Deck.COLORS[Math.max(0, Math.min(Deck.COLORS.length - 1, ci))]);
                v.folder = Deck.isFolder(type);
                v.tile = t;
                state(v);
                v.setOnClickListener(x -> {
                    if (edit && cell.index >= 0) { editTile(cell); return; }
                    tap(v);
                    press(v, t);
                });
                v.setOnLongClickListener(x -> {
                    x.performHapticFeedback(HapticFeedbackConstants.LONG_PRESS);
                    if (cell.index >= 0) editTile(cell); else pinMenu(t);
                    return true;
                });
                tileViews.add(v);
        }
        return v;
    }

    private void tap(View v) {
        v.performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY, HapticFeedbackConstants.FLAG_IGNORE_GLOBAL_SETTING);
    }

    /** Shows the frame's state on a tile (play/pause icon, screen on, playlist running, ...). */
    private void state(TileView v) {
        JSONObject t = v.tile;
        if (t == null) return;
        String type = t.optString("t");
        String host = t.optString("host", "");
        boolean mine = host.isEmpty() || frame != null && host.equals(frame.host);
        boolean was = v.active;
        int icon = v.icon;
        v.active = false;
        if (mine) switch (type) {
            case Deck.PLAYPAUSE:
                if (t.optInt("icon", 0) == 0) icon = running && !paused ? Ui.I_PAUSE : Ui.I_PLAY;
                break;
            case Deck.SCREEN:
                v.active = Boolean.TRUE.equals(screenOn);
                if (t.optInt("icon", 0) == 0) icon = Boolean.FALSE.equals(screenOn) ? Deck.I_MOON : Ui.I_DISPLAY;
                break;
            case Deck.SHUFFLE: v.active = Boolean.TRUE.equals(shuffle); break;
            case Deck.MUTE: v.active = Boolean.TRUE.equals(muted); break;
            case Deck.PLAYLIST: v.active = active.contains("pl:" + t.optString("target")); break;
            case Deck.SCENE: v.active = !currentScene.isEmpty() && currentScene.equals(t.optString("target")); break;
            case Deck.REMOTE: case Deck.RF_POWER: case Deck.RF_SRC: v.active = t.optBoolean("on", false); break;
            default: break;
        }
        if (was != v.active || icon != v.icon) { v.icon = icon; v.invalidate(); }
    }

    private void updateBar() {
        if (frameLabel == null || frame == null) return;
        boolean login = frame.needsKey();
        String dot = login ? "● " : reachable ? "● " : "○ ";
        frameLabel.setText(dot + (login ? getString(R.string.login_needed) : frame.name));
        frameLabel.setTextColor(login ? Ui.BAD : reachable ? Ui.GOOD : Ui.MUTED);
        now.setText(edit ? getString(R.string.deck_edit_hint) : nowPlaying);
    }

    // ------------------------------------------------------------------ navigation

    private void open(JSONObject t) {
        String type = t.optString("t");
        String key = Deck.REMOTE.equals(type) ? "rf:" + t.optString("target") : type;
        String lv = Deck.FOLDER.equals(type) ? t.optString("target") : "auto:" + key;
        if (lv.startsWith("auto:")) {
            String label = t.optString("label", "");
            if (!label.isEmpty()) levelNames.put(lv, label);
            loadAuto(key, hostOf(t));
        }
        stack.add(lv);
        page = 0;
        render();
    }

    private void up() {
        if (stack.size() > 1) stack.remove(stack.size() - 1);
        page = 0;
        render();
    }

    private void home() {
        while (stack.size() > 1) stack.remove(stack.size() - 1);
        page = 0;
        render();
    }

    private void setEdit(boolean on) {
        edit = on;
        if (on && isAutoLevel()) home();
        render();
        wake();
    }

    // ------------------------------------------------------------------ live folders

    private void loadAuto(final String type, final Frame f) {
        if (f == null || loading.contains(type)) return;
        loading.add(type);
        autoError.remove(type);
        new Thread(() -> {
            List<JSONObject> out = new ArrayList<>();
            String err = null;
            try {
                final Api api = new Api(f);
                if (type.startsWith("rf:")) {
                    out.addAll(api.with(() -> remoteLevel(api, Integer.parseInt(type.substring(3)))));
                } else {
                    List<JSONObject> rows = api.with(() -> {
                        switch (type) {
                            case Deck.AUTO_PLAYLISTS: return api.playlists();
                            case Deck.AUTO_SCENES: return api.scenes();
                            case Deck.AUTO_REMOTES: return api.remoteFrames();
                            default: return api.automations();
                        }
                    });
                    for (JSONObject o : rows) out.add(fromFrame(type, o));
                }
                if (api.pinIfNew()) store.save(f, false);
            } catch (IOException e) {
                err = getString(R.string.deck_load_failed, msg(e));
            }
            final String error = err;
            main.post(() -> {
                loading.remove(type);
                if (error != null) { autoError.put(type, error); auto.remove(type); }
                else auto.put(type, out);
                if (level().equals("auto:" + type)) render();
            });
        }).start();
    }

    /** A tile for one playlist / scene / automation the frame listed. */
    private static JSONObject fromFrame(String type, JSONObject o) {
        switch (type) {
            case Deck.AUTO_PLAYLISTS:
            case Deck.PLAYLIST:
                return Deck.tile(Deck.PLAYLIST, String.valueOf(o.optInt("id")), o.optString("name"), 0, 2);
            case Deck.AUTO_SCENES:
            case Deck.SCENE:
                return Deck.tile(Deck.SCENE, o.optString("sceneId", o.optString("packageId")), o.optString("title", o.optString("sceneId")), 0, 3);
            case Deck.AUTO_REMOTES:
            case Deck.REMOTE: {
                JSONObject t = Deck.tile(Deck.REMOTE, String.valueOf(o.optInt("id")), rfName(o), 0, 9);
                Deck.put(t, "on", o.optBoolean("enabled", true));
                return t;
            }
            default:
                return Deck.tile(Deck.AUTOMATION, o.optString("id"), o.optString("name", o.optString("id")), 0, 4);
        }
    }

    static String rfName(JSONObject o) {
        String n = o.optString("name", "").trim();
        return n.isEmpty() || "null".equals(n) ? "Remote Frame " + o.optInt("id") : n;
    }

    /**
     * The buttons inside one remote frame: on/off, show the main frame (mirror), same playlist as the frame,
     * then every playlist and every scene/game of the frame. A gold ring marks what it shows now.
     */
    private List<JSONObject> remoteLevel(Api api, int id) throws IOException {
        JSONObject rf = api.remoteFrame(id);
        String mode = rf.optString("sourceMode", "active-playlist");
        boolean on = rf.optBoolean("enabled", true);
        List<JSONObject> out = new ArrayList<>();
        JSONObject t = Deck.tile(Deck.RF_POWER, null, getString(on ? R.string.deck_rf_is_on : R.string.deck_rf_is_off), on ? Deck.I_POWER : Deck.I_MOON, 6);
        Deck.put(t, "rf", id);
        Deck.put(t, "on", on);
        out.add(t);
        out.add(rfSrc(id, "mirror", getString(R.string.rf_src_mirror), Ui.I_DISPLAY, 0, "mirror".equals(mode)));
        out.add(rfSrc(id, "active-playlist", getString(R.string.rf_src_active), Deck.I_COLLECTION, 0, "active-playlist".equals(mode)));
        for (JSONObject p : api.playlists()) {
            boolean cur = "playlist".equals(mode) && rf.optInt("playlistId") == p.optInt("id");
            out.add(rfSrc(id, "playlist:" + p.optInt("id"), p.optString("name"), Ui.I_PLAYLIST, 2, cur));
        }
        for (JSONObject sc : api.scenes()) {
            String sid = sc.optString("sceneId", sc.optString("packageId"));
            boolean cur = "dynamic".equals(mode) && sid.equals(rf.optString("dynamicSceneId"));
            out.add(rfSrc(id, "dynamic:" + sid, sc.optString("title", sid), Deck.I_CONTROLLER, 3, cur));
        }
        return out;
    }

    private static JSONObject rfSrc(int id, String target, String label, int icon, int color, boolean on) {
        JSONObject t = Deck.tile(Deck.RF_SRC, target, label, icon, color);
        Deck.put(t, "rf", id);
        Deck.put(t, "on", on);
        return t;
    }

    // ------------------------------------------------------------------ pressing a button

    private Frame hostOf(JSONObject t) {
        String h = t.optString("host", "");
        if (h.isEmpty() || "*".equals(h)) return frame;
        Frame f = store.find(h);
        return f != null ? f : frame;
    }

    private List<Frame> targets(JSONObject t) {
        String type = t.optString("t");
        List<Frame> out = new ArrayList<>();
        if (Deck.ALL_OFF.equals(type) || Deck.ALL_ON.equals(type) || "*".equals(t.optString("host"))) out.addAll(store.saved());
        else if (hostOf(t) != null) out.add(hostOf(t));
        return out;
    }

    private void press(final TileView v, final JSONObject t) {
        final String type = t.optString("t");
        if (Deck.isFolder(type)) { open(t); return; }
        final List<Frame> fs = targets(t);
        if (fs.isEmpty()) { v.flash(false); return; }
        v.busy = true;
        v.invalidate();
        final boolean mine = fs.size() == 1 && frame != null && fs.get(0).host.equals(frame.host);
        new Thread(() -> {
            int ok = 0;
            String err = null;
            for (Frame f : fs) {
                try {
                    final Api api = new Api(f);
                    api.with(() -> { act(api, f, type, t, mine); return null; });
                    if (api.pinIfNew()) store.save(f, false);
                    ok++;
                } catch (final Http.CertChangedException e) {
                    main.post(() -> Connect.certChanged(this, f, e.fingerprint, this::reloadFrame));
                    err = msg(e);
                } catch (IOException e) {
                    err = (fs.size() > 1 ? f.name + ": " : "") + msg(e);
                }
            }
            final boolean success = ok > 0;
            final String error = err;
            final int n = ok;
            main.post(() -> {
                v.busy = false;
                v.flash(success);
                if (!success && error != null) Ui.toast(this, error);
                else if (fs.size() > 1) Ui.toast(this, getString(R.string.deck_done_n, n, fs.size()));
                if (success && (Deck.PLAYLIST.equals(type) || Deck.SCENE.equals(type)) && deck.root.optBoolean("returnHome", true)
                        && stack.size() > 1) main.postDelayed(this::home, 700);
                if (success && (Deck.RF_POWER.equals(type) || Deck.RF_SRC.equals(type))) {
                    if (level().startsWith("auto:")) loadAuto(level().substring(5), frame);
                    auto.remove(Deck.AUTO_REMOTES);
                }
                main.removeCallbacks(poll);
                main.postDelayed(poll, 800);
            });
        }).start();
    }

    /** Does what the tile says on one frame (background thread). */
    private void act(Api api, Frame f, String type, JSONObject t, boolean mine) throws IOException {
        try { act2(api, f, type, t, mine); } catch (org.json.JSONException e) { throw new IOException(e.getMessage()); }
    }

    private void act2(Api api, Frame f, String type, JSONObject t, boolean mine) throws IOException, org.json.JSONException {
        switch (type) {
            case Deck.PREV: api.transport("previous"); break;
            case Deck.NEXT: api.transport("next"); break;
            case Deck.STOP: api.stopAll(); break;
            case Deck.PLAYPAUSE: {
                boolean run = running, pause = paused;
                if (!mine) { JSONObject st = api.status(); run = st.optBoolean("isRunning"); pause = st.optBoolean("isPaused"); }
                api.transport(run && !pause ? "pause" : "resume");
                break;
            }
            case Deck.SHUFFLE: {
                boolean on = api.slideshowSettings().optBoolean("randomizeOrder", false);
                api.setSlideshow("randomizeOrder", !on);
                break;
            }
            case Deck.SCREEN: {
                Boolean on = mine ? screenOn : null;
                if (on == null) on = isOn(api);
                api.setDisplay(on == null || !on);
                break;
            }
            case Deck.SCREEN_ON: case Deck.ALL_ON: api.setDisplay(true); break;
            case Deck.SCREEN_OFF: case Deck.ALL_OFF: api.setDisplay(false); break;
            case Deck.VOL_UP: case Deck.VOL_DOWN: {
                int vol = api.volume();
                if (vol < 0) vol = 50;
                api.setVolume(Math.max(0, Math.min(100, vol + (Deck.VOL_UP.equals(type) ? 10 : -10))));
                break;
            }
            case Deck.MUTE: {
                Boolean m = api.muted();
                api.setMute(m == null || !m);
                break;
            }
            case Deck.PLAYLIST: {
                int id = Integer.parseInt(t.optString("target", "0"));
                api.startPlaylist(id, t.optString("label", ""));
                store.addRecent(f.host, id);
                break;
            }
            case Deck.SCENE: api.startScene(t.optString("target"), t.optString("label", "")); break;
            case Deck.AUTOMATION: api.triggerAutomation(t.optString("target")); break;
            case Deck.RF_POWER: {
                JSONObject rf = api.remoteFrame(t.optInt("rf"));
                rf.put("enabled", !rf.optBoolean("enabled", true));
                api.saveRemoteFrame(rf);
                break;
            }
            case Deck.RF_SRC: {
                JSONObject rf = api.remoteFrame(t.optInt("rf"));
                String tg = t.optString("target");
                int c = tg.indexOf(':');
                String mode = c < 0 ? tg : tg.substring(0, c), val = c < 0 ? "" : tg.substring(c + 1);
                rf.put("sourceMode", mode);
                if ("playlist".equals(mode)) rf.put("playlistId", Integer.parseInt(val));
                else if ("dynamic".equals(mode)) rf.put("dynamicSceneId", val);
                else if ("folder".equals(mode)) rf.put("folderPath", val);
                rf.put("enabled", true);
                api.saveRemoteFrame(rf);
                break;
            }
            default: break;
        }
    }

    /** Screen on? Same test as the Control page: display power "on" and the slideshow not sleeping. Null = unknown. */
    private static Boolean isOn(Api api) {
        String s = api.displayPower();
        boolean sleeping = false;
        try { sleeping = api.status().optBoolean("isSleeping", false); } catch (IOException ignored) { }
        if (s.isEmpty() && !sleeping) return null;
        return !sleeping && "on".equals(s);
    }

    private String msg(IOException e) {
        if (e instanceof Http.AuthException) return getString(R.string.login_needed);
        if (e instanceof Http.HttpException) {
            String m = ((Http.HttpException) e).message();
            if (m != null && !m.isEmpty()) return m;
        }
        return String.valueOf(e.getMessage());
    }

    // ------------------------------------------------------------------ frame state

    private void startPolling() {
        if (polling || frame == null) return;
        polling = true;
        main.removeCallbacks(poll);
        main.post(poll);
    }

    private final Runnable poll = new Runnable() {
        @Override public void run() {
            if (!visible || frame == null) { polling = false; return; }
            final Frame f = frame;
            new Thread(() -> {
                Object[] r = null;
                IOException err = null;
                try {
                    final Api api = new Api(f);
                    r = api.with(() -> {
                        JSONObject st = api.status();
                        Boolean sh = null;
                        try { sh = api.slideshowSettings().optBoolean("randomizeOrder", false); } catch (IOException ignored) { }
                        return new Object[]{st, api.displayPower(), api.activeSources(), sh, api.muted()};
                    });
                    if (api.pinIfNew()) store.save(f, false);
                } catch (IOException e) {
                    err = e;
                }
                final Object[] res = r;
                final IOException error = err;
                main.post(() -> {
                    if (f != frame) return;
                    if (res != null) applyStatus(res);
                    else {
                        reachable = false;
                        if (error instanceof Http.AuthException) { frame.state = Frame.LOGIN; if (!frame.hasLogin()) frame.https = true; }
                        nowPlaying = getString(R.string.deck_offline);
                        if (error instanceof Http.CertChangedException)
                            Connect.certChanged(DeckActivity.this, frame, ((Http.CertChangedException) error).fingerprint, DeckActivity.this::reloadFrame);
                    }
                    updateBar();
                    for (TileView v : tileViews) state(v);
                    if (visible) main.postDelayed(poll, dimmed ? POLL_DIMMED_MS : POLL_MS);
                    else polling = false;
                });
            }).start();
        }
    };

    @SuppressWarnings("unchecked")
    private void applyStatus(Object[] r) {
        reachable = true;
        if (frame.state != Frame.OK) frame.state = Frame.OK;
        JSONObject st = (JSONObject) r[0];
        String power = (String) r[1];
        active = (Set<String>) r[2];
        shuffle = (Boolean) r[3];
        muted = (Boolean) r[4];
        running = st.optBoolean("isRunning", false);
        paused = st.optBoolean("isPaused", false);
        boolean sleeping = st.optBoolean("isSleeping", false);
        screenOn = sleeping || "off".equals(power) ? Boolean.FALSE : "on".equals(power) ? Boolean.TRUE : (power.isEmpty() ? null : Boolean.FALSE);
        JSONObject item = st.optJSONObject("currentItem");
        currentScene = "";
        String what = "";
        if (item != null) {
            for (String k : new String[]{"sceneId", "packageId"}) {
                String s = item.isNull(k) ? "" : item.optString(k, "");
                if (!s.isEmpty() && currentScene.isEmpty()) currentScene = s;
            }
            for (String k : new String[]{"title", "sceneTitle", "fileName", "name"}) {
                String s = item.isNull(k) ? "" : item.optString(k, "");
                if (!s.isEmpty() && what.isEmpty()) what = s;
            }
        }
        String state = getString(!running ? R.string.state_stopped : paused ? R.string.state_paused : R.string.state_playing);
        if (Boolean.FALSE.equals(screenOn)) state = getString(R.string.deck_screen_is_off);
        nowPlaying = what.isEmpty() || !running ? state : state + " · " + what;
    }

    private void reloadFrame() {
        Frame fresh = store.find(frame.host);
        if (fresh != null) frame = fresh;
        auto.clear();
        startPolling();
        render();
    }

    private void login() {
        Connect.show(this, frame, this::reloadFrame);
    }

    // ------------------------------------------------------------------ settings

    private void settings() {
        final List<Runnable> acts = new ArrayList<>();
        final List<String> labels = new ArrayList<>();
        labels.add(getString(edit ? R.string.deck_edit_stop : R.string.deck_edit));
        acts.add(() -> setEdit(!edit));
        labels.add(getString(R.string.deck_frame_is, frame.name));
        acts.add(this::chooseFrame);
        int[] cr = new int[]{deck.cols(), deck.rows()};
        labels.add(getString(R.string.deck_grid_is, cr[0] <= 0 ? getString(R.string.deck_auto) : cr[0] + " × " + cr[1]));
        acts.add(this::chooseGrid);
        String o = deck.orientation();
        labels.add(getString(R.string.deck_orientation_is, getString("portrait".equals(o) ? R.string.deck_portrait : "auto".equals(o) ? R.string.deck_auto : R.string.deck_landscape)));
        acts.add(this::chooseOrientation);
        labels.add(getString(R.string.deck_dim_is, deck.dimMinutes() <= 0 ? getString(R.string.deck_never) : getString(R.string.deck_minutes, deck.dimMinutes())));
        acts.add(this::chooseDim);
        labels.add(check(deck.labels()) + getString(R.string.deck_show_labels));
        acts.add(() -> { deck.setLabels(!deck.labels()); deck.save(); render(); });
        labels.add(check(deck.root.optBoolean("returnHome", true)) + getString(R.string.deck_return_home));
        acts.add(() -> { Deck.put(deck.root, "returnHome", !deck.root.optBoolean("returnHome", true)); deck.save(); });
        labels.add(check(deck.keepOn()) + getString(R.string.deck_keep_on));
        acts.add(() -> { deck.setKeepOn(!deck.keepOn()); deck.save(); applyWindow(); });
        labels.add(check(Deck.startHere(this)) + getString(R.string.deck_start_here));
        acts.add(() -> Deck.setStartHere(this, !Deck.startHere(this)));
        labels.add(getString(R.string.deck_reset));
        acts.add(() -> new AlertDialog.Builder(this)
                .setTitle(R.string.deck_reset)
                .setMessage(R.string.deck_reset_sub)
                .setPositiveButton(R.string.ok, (d, w) -> { deck.reset(this, store); deck.save(); home(); })
                .setNegativeButton(R.string.cancel, null).show());
        labels.add(getString(R.string.deck_open_app));
        acts.add(() -> startActivity(new Intent(this, FrameActivity.class).putExtra("host", frame.host)));
        labels.add(getString(R.string.deck_close));
        acts.add(() -> { if (isTaskRoot()) startActivity(new Intent(this, MainActivity.class).putExtra("noDeck", true)); finish(); });
        new AlertDialog.Builder(this)
                .setTitle(R.string.deck_settings)
                .setItems(labels.toArray(new CharSequence[0]), (d, w) -> acts.get(w).run())
                .show();
    }

    private static String check(boolean on) { return on ? "☑  " : "☐  "; }

    private void chooseFrame() {
        final List<Frame> fs = store.saved();
        if (fs.isEmpty()) return;
        CharSequence[] names = new CharSequence[fs.size() + 1];
        for (int i = 0; i < fs.size(); i++) names[i] = fs.get(i).name + "  (" + fs.get(i).host + ")";
        names[fs.size()] = getString(R.string.deck_find_frames);
        new AlertDialog.Builder(this)
                .setTitle(R.string.deck_choose_frame)
                .setItems(names, (d, w) -> {
                    if (w == fs.size()) { startActivity(new Intent(this, MainActivity.class).putExtra("noDeck", true)); return; }
                    frame = fs.get(w);
                    deck.setHost(frame.host);
                    deck.save();
                    reachable = false;
                    nowPlaying = "";
                    auto.clear();
                    home();
                    polling = false;
                    startPolling();
                    if (frame.needsKey()) login();
                }).show();
    }

    private static final int[][] GRIDS = {{0, 0}, {3, 2}, {4, 2}, {4, 3}, {5, 3}, {6, 3}, {5, 4}, {6, 4}};

    private void chooseGrid() {
        CharSequence[] n = new CharSequence[GRIDS.length];
        for (int i = 0; i < GRIDS.length; i++)
            n[i] = GRIDS[i][0] == 0 ? getString(R.string.deck_auto_grid) : GRIDS[i][0] + " × " + GRIDS[i][1] + "  (" + GRIDS[i][0] * GRIDS[i][1] + ")";
        new AlertDialog.Builder(this).setTitle(R.string.deck_grid)
                .setItems(n, (d, w) -> { deck.setGrid(GRIDS[w][0], GRIDS[w][1]); deck.save(); page = 0; render(); }).show();
    }

    private void chooseOrientation() {
        final String[] v = {"landscape", "portrait", "auto"};
        new AlertDialog.Builder(this).setTitle(R.string.deck_orientation)
                .setItems(new CharSequence[]{getString(R.string.deck_landscape), getString(R.string.deck_portrait), getString(R.string.deck_auto)},
                        (d, w) -> { deck.setOrientation(v[w]); deck.save(); applyWindow(); }).show();
    }

    private void chooseDim() {
        final int[] m = {0, 1, 2, 5, 10, 30};
        CharSequence[] n = new CharSequence[m.length];
        for (int i = 0; i < m.length; i++) n[i] = m[i] == 0 ? getString(R.string.deck_never) : getString(R.string.deck_minutes, m[i]);
        new AlertDialog.Builder(this).setTitle(R.string.deck_dim)
                .setItems(n, (d, w) -> { deck.setDimMinutes(m[w]); deck.save(); wake(); }).show();
    }

    // ------------------------------------------------------------------ editing buttons

    interface OnTile { void tile(JSONObject t); }

    /** "Choose action": every kind of button; playlists, scenes and automations are then picked from the frame. */
    private void chooseAction(final OnTile done) {
        CharSequence[] n = new CharSequence[Deck.TYPES.length];
        for (int i = 0; i < n.length; i++) n[i] = Ui.withIcon(this, Deck.defaultIcon(Deck.TYPES[i]), "  " + getString(Deck.typeName(Deck.TYPES[i])));
        new AlertDialog.Builder(this).setTitle(R.string.deck_choose_action)
                .setItems(n, (d, w) -> {
                    final String type = Deck.TYPES[w];
                    if (Deck.needsTarget(type)) pickTarget(type, done);
                    else if (Deck.FOLDER.equals(type)) askText(getString(R.string.deck_folder_name), "", name -> {
                        String nm = name.isEmpty() ? getString(R.string.deck_folder) : name;
                        done.tile(Deck.tile(Deck.FOLDER, deck.newFolder(nm), nm, 0, 1));
                    });
                    else done.tile(Deck.tile(type, null, Deck.isFolder(type) ? getString(Deck.typeName(type)) : null, 0, Deck.defaultColor(type)));
                }).show();
    }

    private void pickTarget(final String type, final OnTile done) {
        final AlertDialog wait = new AlertDialog.Builder(this).setMessage(R.string.deck_loading).setCancelable(true).show();
        final Frame f = frame;
        new Thread(() -> {
            List<JSONObject> rows = null;
            String err = null;
            try {
                final Api api = new Api(f);
                rows = api.with(() -> Deck.PLAYLIST.equals(type) ? api.playlists() : Deck.SCENE.equals(type) ? api.scenes()
                        : Deck.REMOTE.equals(type) ? api.remoteFrames() : api.automations());
            } catch (IOException e) {
                err = msg(e);
            }
            final List<JSONObject> list = rows;
            final String error = err;
            main.post(() -> {
                if (!wait.isShowing()) return;
                wait.dismiss();
                if (list == null || list.isEmpty()) {
                    Ui.toast(this, error != null ? getString(R.string.deck_load_failed, error) : getString(R.string.deck_empty_auto));
                    return;
                }
                final List<JSONObject> tiles = new ArrayList<>();
                CharSequence[] n = new CharSequence[list.size()];
                for (int i = 0; i < list.size(); i++) { tiles.add(fromFrame(type, list.get(i))); n[i] = tiles.get(i).optString("label"); }
                new AlertDialog.Builder(this).setTitle(Deck.typeName(type))
                        .setItems(n, (d, w) -> done.tile(tiles.get(w))).show();
            });
        }).start();
    }

    /** Long-press on a button of a live folder: copy it to Home or Favourites. */
    private void pinMenu(final JSONObject t) {
        final String[] to = {Deck.HOME, "favourites"};
        new AlertDialog.Builder(this).setTitle(t.optString("label"))
                .setItems(new CharSequence[]{getString(R.string.deck_pin_home), getString(R.string.deck_pin_favourites)}, (d, w) -> {
                    try {
                        JSONObject copy = new JSONObject(t.toString());
                        copy.remove("on");
                        if (frame != null && !frame.host.equals(deck.host())) Deck.put(copy, "host", frame.host);
                        if ("favourites".equals(to[w]) && deck.root.optJSONObject("folders").optJSONObject("favourites") == null) {
                            deck.folder("favourites");
                            Deck.put(deck.folder("favourites"), "name", getString(R.string.deck_favourites));
                            // a folder needs a button pointing to it, else tidy() drops it
                            deck.tiles(Deck.HOME).put(Deck.tile(Deck.FOLDER, "favourites", getString(R.string.deck_favourites), Deck.I_STAR, 1));
                        }
                        deck.tiles(to[w]).put(copy);
                        deck.save();
                        Ui.toast(this, getString(R.string.deck_pinned));
                    } catch (Exception ignored) { }
                }).show();
    }

    private void editTile(final Cell cell) {
        final String lv = level();
        final JSONArray arr = deck.tiles(lv);
        final JSONObject t = cell.tile;
        final String type = t.optString("t");
        final List<Runnable> acts = new ArrayList<>();
        final List<CharSequence> labels = new ArrayList<>();
        labels.add(getString(R.string.deck_change_action));
        acts.add(() -> chooseAction(nt -> { replace(arr, cell.index, nt); }));
        labels.add(getString(R.string.deck_rename));
        acts.add(() -> askText(getString(R.string.deck_rename), t.optString("label", ""), s -> {
            if (s.isEmpty()) t.remove("label"); else Deck.put(t, "label", s);
            if (Deck.FOLDER.equals(type) && !s.isEmpty()) Deck.put(deck.folder(t.optString("target")), "name", s);
            deck.save(); render();
        }));
        labels.add(getString(R.string.deck_icon));
        acts.add(() -> chooseIcon(t));
        labels.add(getString(R.string.deck_color));
        acts.add(() -> chooseColor(t));
        if (!Deck.FOLDER.equals(type) && !Deck.ALL_OFF.equals(type) && !Deck.ALL_ON.equals(type)) {
            labels.add(getString(R.string.deck_which_frame));
            acts.add(() -> chooseTileFrame(t));
        }
        if (cell.index > 0) { labels.add(getString(R.string.deck_move_earlier)); acts.add(() -> move(arr, cell.index, -1)); }
        if (cell.index < arr.length() - 1) { labels.add(getString(R.string.deck_move_later)); acts.add(() -> move(arr, cell.index, 1)); }
        labels.add(getString(R.string.deck_remove));
        acts.add(() -> { arr.remove(cell.index); deck.tidy(); deck.save(); render(); });
        String name = t.optString("label", "");
        new AlertDialog.Builder(this).setTitle(name.isEmpty() ? getString(Deck.typeName(type)) : name)
                .setItems(labels.toArray(new CharSequence[0]), (d, w) -> acts.get(w).run()).show();
    }

    private void replace(JSONArray arr, int i, JSONObject t) {
        try { arr.put(i, t); } catch (Exception ignored) { }
        deck.tidy();
        deck.save();
        render();
    }

    private void move(JSONArray arr, int i, int by) {
        try {
            Object a = arr.get(i), b = arr.get(i + by);
            arr.put(i, b);
            arr.put(i + by, a);
        } catch (Exception ignored) { }
        deck.save();
        render();
    }

    interface OnText { void text(String s); }

    private void askText(String title, String value, final OnText done) {
        final EditText in = new EditText(this);
        in.setSingleLine(true);
        in.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_CAP_SENTENCES);
        in.setText(value);
        in.setSelection(in.getText().length());
        LinearLayout box = Ui.column(this);
        int p = Ui.dp(this, 20);
        box.setPadding(p, 0, p, 0);
        box.addView(in);
        new AlertDialog.Builder(this).setTitle(title).setView(box)
                .setPositiveButton(R.string.ok, (d, w) -> done.text(in.getText().toString().trim()))
                .setNegativeButton(R.string.cancel, null).show();
    }

    private void chooseIcon(final JSONObject t) {
        final AlertDialog[] dlg = new AlertDialog[1];
        LinearLayout box = Ui.column(this);
        int p = Ui.dp(this, 14);
        box.setPadding(p, p, p, p);
        int per = 8;
        LinearLayout row = null;
        for (int i = 0; i < Deck.ICONS.length + 1; i++) {
            if (i % per == 0) { row = Ui.row(this); box.addView(row); }
            final int code = i == 0 ? 0 : Deck.ICONS[i - 1];
            TextView ic = i == 0 ? Ui.text(this, "A", 18, Ui.MUTED, true) : Ui.icon(this, code, 24, Ui.TEXT);
            if (i == 0) ic.setText("↺");
            ic.setGravity(Gravity.CENTER);
            ic.setOnClickListener(v -> {
                if (code == 0) t.remove("icon"); else Deck.put(t, "icon", code);
                deck.save();
                render();
                dlg[0].dismiss();
            });
            row.addView(ic, new LinearLayout.LayoutParams(0, Ui.dp(this, 46), 1f));
        }
        while (row.getChildCount() < per) row.addView(new View(this), new LinearLayout.LayoutParams(0, 1, 1f));
        ScrollView sv = new ScrollView(this);
        sv.addView(box);
        dlg[0] = new AlertDialog.Builder(this).setTitle(R.string.deck_icon).setView(sv).setNegativeButton(R.string.cancel, null).show();
    }

    private void chooseColor(final JSONObject t) {
        final AlertDialog[] dlg = new AlertDialog[1];
        LinearLayout box = Ui.column(this);
        int p = Ui.dp(this, 14);
        box.setPadding(p, p, p, p);
        LinearLayout row = null;
        for (int i = 0; i < Deck.COLORS.length; i++) {
            if (i % 5 == 0) { row = Ui.row(this); box.addView(row); }
            final int k = i;
            View sw = new View(this);
            android.graphics.drawable.GradientDrawable g = new android.graphics.drawable.GradientDrawable();
            g.setColor(Deck.COLORS[i]);
            g.setCornerRadius(Ui.dp(this, 12));
            g.setStroke(Ui.dp(this, 1), Ui.BORDER);
            sw.setBackground(g);
            sw.setOnClickListener(v -> { Deck.put(t, "color", k); deck.save(); render(); dlg[0].dismiss(); });
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(0, Ui.dp(this, 48), 1f);
            lp.setMargins(Ui.dp(this, 5), Ui.dp(this, 5), Ui.dp(this, 5), Ui.dp(this, 5));
            row.addView(sw, lp);
        }
        dlg[0] = new AlertDialog.Builder(this).setTitle(R.string.deck_color).setView(box).setNegativeButton(R.string.cancel, null).show();
    }

    private void chooseTileFrame(final JSONObject t) {
        final List<Frame> fs = store.saved();
        final boolean content = Deck.needsTarget(t.optString("t")) || Deck.isFolder(t.optString("t"));
        List<CharSequence> n = new ArrayList<>();
        n.add(getString(R.string.deck_frame_default));
        for (Frame f : fs) n.add(f.name);
        if (!content) n.add(getString(R.string.deck_frame_all));
        new AlertDialog.Builder(this).setTitle(R.string.deck_which_frame)
                .setItems(n.toArray(new CharSequence[0]), (d, w) -> {
                    if (w == 0) t.remove("host");
                    else if (w <= fs.size()) Deck.put(t, "host", fs.get(w - 1).host);
                    else Deck.put(t, "host", "*");
                    deck.save();
                    render();
                }).show();
    }

    // ------------------------------------------------------------------ one big button

    static final class TileView extends View {
        int icon;
        String label = "";
        int color;
        boolean active, busy, folder, edit, dashed, showLabel = true;
        JSONObject tile;
        private int flash;           // 0 none, 1 ok, 2 failed
        private final Paint fill = new Paint(Paint.ANTI_ALIAS_FLAG), stroke = new Paint(Paint.ANTI_ALIAS_FLAG),
                iconPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final TextPaint text = new TextPaint(Paint.ANTI_ALIAS_FLAG);
        private final RectF r = new RectF();
        private StaticLayout layout;
        private int layoutW;
        private float layoutSize;

        TileView(android.content.Context c) {
            super(c);
            iconPaint.setTypeface(Ui.icons(c));
            iconPaint.setTextAlign(Paint.Align.CENTER);
            text.setTypeface(Ui.font(c, 1));
            text.setColor(Ui.TEXT);
            stroke.setStyle(Paint.Style.STROKE);
            setClickable(true);
        }

        void set(int icon, String label, int color) {
            this.icon = icon;
            this.label = label == null ? "" : label;
            this.color = color;
            setContentDescription(this.label);
            layout = null;
            invalidate();
        }

        void flash(boolean ok) {
            flash = ok ? 1 : 2;
            invalidate();
            postDelayed(() -> { flash = 0; invalidate(); }, ok ? 700 : 1600);
        }

        @Override
        public void setPressed(boolean pressed) {
            super.setPressed(pressed);
            animate().scaleX(pressed ? 0.94f : 1f).scaleY(pressed ? 0.94f : 1f).setDuration(pressed ? 60 : 140).start();
        }

        @Override
        protected void onDraw(Canvas c) {
            float w = getWidth(), h = getHeight(), d = getResources().getDisplayMetrics().density;
            float rad = Math.min(w, h) * 0.16f;
            r.set(0, 0, w, h);
            int a = Color.alpha(color);
            boolean glass = a < 0xF0;
            // body: coloured buttons get a soft top light, neutral ones are glass
            if (glass) {
                fill.setShader(null);
                fill.setColor(isPressed() ? 0x55FFFFFF : color);
            } else {
                int top = blend(color, Color.WHITE, isPressed() ? 0.30f : 0.16f), bottom = blend(color, Color.BLACK, 0.28f);
                fill.setShader(new LinearGradient(0, 0, 0, h, top, bottom, Shader.TileMode.CLAMP));
            }
            c.drawRoundRect(r, rad, rad, fill);
            fill.setShader(null);
            if (flash != 0) {
                fill.setColor(flash == 1 ? 0x5530C060 : 0x77E04050);
                c.drawRoundRect(r, rad, rad, fill);
            }
            // outline: gold ring when the frame is doing what this button does
            if (dashed) {
                stroke.setPathEffect(new android.graphics.DashPathEffect(new float[]{8 * d, 6 * d}, 0));
                stroke.setStrokeWidth(1.5f * d);
                stroke.setColor(0x66FFFFFF);
            } else {
                stroke.setPathEffect(null);
                stroke.setStrokeWidth(active ? 3 * d : 1 * d);
                stroke.setColor(active ? (color == 0xFFD8A13B ? Color.WHITE : Ui.ACCENT) : 0x30FFFFFF);
            }
            float in = stroke.getStrokeWidth() / 2;
            r.inset(in, in);
            c.drawRoundRect(r, rad, rad, stroke);

            boolean lbl = showLabel && !label.isEmpty();
            float labelSize = Math.max(11 * d, Math.min(h * 0.12f, 17 * d));
            float iconSize = Math.min(w, h) * (lbl ? 0.36f : 0.5f);
            iconPaint.setTextSize(iconSize);
            iconPaint.setColor(busy ? 0x88FFFFFF : Ui.TEXT);
            int lines = 0;
            if (lbl) {
                int lw = (int) (w - 12 * d);
                if (layout == null || layoutW != lw || layoutSize != labelSize) {
                    text.setTextSize(labelSize);
                    layout = StaticLayout.Builder.obtain(label, 0, label.length(), text, Math.max(1, lw))
                            .setAlignment(Layout.Alignment.ALIGN_CENTER).setMaxLines(h < 90 * d ? 1 : 2)
                            .setEllipsize(TextUtils.TruncateAt.END).setIncludePad(false).build();
                    layoutW = lw;
                    layoutSize = labelSize;
                }
                lines = layout.getLineCount();
            }
            float textH = lbl ? layout.getHeight() : 0;
            float gap = lbl ? 6 * d : 0;
            float block = iconSize + gap + textH;
            float top = (h - block) / 2;
            Paint.FontMetrics fm = iconPaint.getFontMetrics();
            float base = top + iconSize / 2 - (fm.ascent + fm.descent) / 2;
            c.drawText(Ui.ic(icon), w / 2, base, iconPaint);
            if (lbl) {
                c.save();
                c.translate(6 * d, top + iconSize + gap);
                layout.draw(c);
                c.restore();
            }
            // small marks: folder corner, edit pencil, result
            float m = Math.min(w, h) * 0.14f;
            if (folder) {
                iconPaint.setTextSize(m);
                iconPaint.setColor(0xAAFFFFFF);
                c.drawText(Ui.ic(Ui.I_RIGHT), w - m * 0.9f, m * 1.3f, iconPaint);
            }
            if (edit) {
                iconPaint.setTextSize(m);
                iconPaint.setColor(Ui.ACCENT);
                c.drawText(Ui.ic(0xf4c9), m * 0.95f, m * 1.3f, iconPaint);   // pencil
            }
            if (flash != 0) {
                iconPaint.setTextSize(m * 1.3f);
                iconPaint.setColor(flash == 1 ? Ui.GOOD : Ui.BAD);
                c.drawText(Ui.ic(flash == 1 ? Ui.I_CHECK : 0xf622), w - m * 1.1f, h - m * 0.5f, iconPaint);
            }
        }

        private static int blend(int a, int b, float t) {
            return Color.rgb((int) (Color.red(a) + (Color.red(b) - Color.red(a)) * t),
                    (int) (Color.green(a) + (Color.green(b) - Color.green(a)) * t),
                    (int) (Color.blue(a) + (Color.blue(b) - Color.blue(a)) * t));
        }
    }
}
