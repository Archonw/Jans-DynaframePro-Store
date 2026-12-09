package de.archonw.framecompanion;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.DialogInterface;
import android.content.Intent;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.text.InputType;
import android.view.View;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.TextView;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.io.IOException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * "Remote": the frame's remote frames (other screens showing its pictures via /RemoteFrame/&lt;id&gt;).
 * Same settings as the web page Settings → Remote Frames: on/off, source (mirror, active playlist,
 * playlist, folder, Dynamic), transition, display time, overlay, sound, image size, name; add and delete.
 * DynaFrame has no next/pause per remote frame: a remote frame follows its source on its own.
 */
public class RemoteFramesActivity extends Activity {

    private static final String E = "/engine-proxy";
    private static final String[][] TRANSITIONS = {
            {"auto", null}, {"random", null}, {"none", null}, {"crossfade", "Crossfade"}, {"swirl", "Swirl"},
            {"gridflip", "Grid flip"}, {"filmburn", "Film burn"}, {"circleopen", "Circle open"}, {"ripple", "Ripple"},
            {"crosswarp", "Cross warp"}, {"simplezoom", "Simple zoom"}, {"verticalwipe", "Vertical wipe"},
            {"horizontalwipe", "Horizontal wipe"}, {"blinds", "Blinds"}, {"randomsquares", "Random squares"},
            {"glitchdisplace", "Glitch displace"}, {"rotatescalefade", "Rotate scale fade"}, {"instant", "Instant"},
            {"hologram", "Hologram"}, {"plasmadissolve", "Plasma dissolve"}, {"celldissolve", "Cell dissolve"},
            {"ringwipe", "Ring wipe"}, {"snapshot", "Snapshot"}, {"gallery", "Gallery"}, {"cardswipe", "Card swipe"},
            {"bokehdissolve", "Bokeh dissolve"}, {"ascii", "ASCII"}, {"filmstrip", "Film strip"},
    };
    private static final int[] DURATIONS = {0, 5, 10, 15, 20, 30, 60, 120, 300, 600, 900, 1800, 3600};
    private static final double[] FADE = {0.3, 0.5, 0.9, 1.2, 1.5, 2, 3, 5};
    private static final int[] SIZES = {1024, 1600, 2048, 2560};

    private Frame f;
    private Api api;
    private final Handler main = new Handler(Looper.getMainLooper());
    private LinearLayout root, body;
    private JSONObject settings;
    private final Map<Integer, TextView> nowViews = new HashMap<>();
    private final Map<Integer, String> playlistNames = new HashMap<>();
    private final List<String[]> dynamics = new ArrayList<>();   // sceneId, title
    private final List<String[]> overlays = new ArrayList<>();   // designId, name
    private final List<String[]> folders = new ArrayList<>();    // path, label
    private boolean visible;

    @Override
    protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        f = new Store(this).find(getIntent().getStringExtra("host"));
        if (f == null) { finish(); return; }
        api = new Api(f);
        root = Ui.page(this, f, Ui.TAB_REMOTE);
        root.addView(Ui.title(this, getString(R.string.remote_frames), 34));
        TextView sub = Ui.text(this, f.name, 14, Ui.MUTED, false);
        sub.setPadding(0, Ui.dp(this, 2), 0, Ui.dp(this, 14));
        root.addView(sub);
        body = Ui.column(this);
        root.addView(body);
        body.addView(Ui.text(this, getString(R.string.connecting), 15, Ui.MUTED, false));
        PullScroll.on(root, new Runnable() { @Override public void run() { load(); } });
        load();
    }

    @Override protected void onResume() {
        super.onResume();
        visible = true;
        main.postDelayed(poll, 5000);
    }

    @Override protected void onPause() {
        super.onPause();
        visible = false;
        main.removeCallbacks(poll);
    }

    // ------------------------------------------------------------------ loading

    private void load() {
        new Thread(new Runnable() {
            @Override public void run() {
                try {
                    final JSONObject s = api.with(new Api.Call<JSONObject>() {
                        @Override public JSONObject run() throws IOException { return api.http.obj("GET", E + "/remote-frame/settings", null); }
                    });
                    loadChoices();
                    main.post(new Runnable() { @Override public void run() { settings = s; render(); } });
                    pollStates();
                } catch (final IOException e) {
                    main.post(new Runnable() {
                        @Override public void run() {
                            body.removeAllViews();
                            body.addView(Ui.text(RemoteFramesActivity.this, getString(R.string.not_reachable_detail, e.getMessage()), 15, Ui.BAD, false));
                        }
                    });
                }
            }
        }).start();
    }

    /** Names for playlists, Dynamics, overlays and folders, like the web page lists them. */
    private void loadChoices() {
        try {
            Map<Integer, String> pl = new HashMap<>();
            for (JSONObject o : api.playlists()) pl.put(o.optInt("id"), o.optString("name", "#" + o.optInt("id")));
            synchronized (playlistNames) { playlistNames.clear(); playlistNames.putAll(pl); }
        } catch (IOException ignored) { }
        try {
            List<String[]> out = new ArrayList<>();
            for (JSONObject o : api.folderSources()) {
                String p = o.optString("path", o.optString("Path"));
                out.add(new String[]{p, o.optString("label", p)});
            }
            synchronized (folders) { folders.clear(); folders.addAll(out); }
        } catch (IOException ignored) { }
        try {
            JSONArray a = list(api.http.call("GET", E + "/dynamic-packages", null), "packages");
            List<String[]> out = new ArrayList<>();
            for (int i = 0; i < a.length(); i++) {
                JSONObject o = a.optJSONObject(i);
                if (o == null || !o.optBoolean("isManaged", true) || !o.optBoolean("isEnabled", true) || o.optBoolean("isTransient")) continue;
                String id = o.optString("sceneId");
                if (!id.isEmpty()) out.add(new String[]{id, o.optString("title", id)});
            }
            synchronized (dynamics) { dynamics.clear(); dynamics.addAll(out); }
        } catch (IOException ignored) { }
        try {
            JSONArray a = list(api.http.call("GET", E + "/overlay/catalog", null), "designs");
            List<String[]> out = new ArrayList<>();
            for (int i = 0; i < a.length(); i++) {
                JSONObject o = a.optJSONObject(i);
                if (o == null || !o.optBoolean("isAvailable", true) || o.optBoolean("isHidden")) continue;
                String id = o.optString("designId");
                if (!id.isEmpty()) out.add(new String[]{id, o.optString("name", id)});
            }
            synchronized (overlays) { overlays.clear(); overlays.addAll(out); }
        } catch (IOException ignored) { }
    }

    private static JSONArray list(Object o, String key) {
        if (o instanceof JSONArray) return (JSONArray) o;
        if (o instanceof JSONObject) {
            JSONObject j = (JSONObject) o;
            if (j.optJSONArray(key) != null) return j.optJSONArray(key);
            java.util.Iterator<String> it = j.keys();
            while (it.hasNext()) {
                JSONArray a = j.optJSONArray(it.next());
                if (a != null) return a;
            }
        }
        return new JSONArray();
    }

    private final Runnable poll = new Runnable() {
        @Override public void run() {
            if (!visible) return;
            new Thread(new Runnable() { @Override public void run() { pollStates(); } }).start();
            main.postDelayed(this, 5000);
        }
    };

    /** "Now showing" per remote frame. */
    private void pollStates() {
        JSONObject s = settings;
        JSONArray fr = s == null ? null : s.optJSONArray("frames");
        if (fr == null) return;
        for (int i = 0; i < fr.length(); i++) {
            JSONObject o = fr.optJSONObject(i);
            if (o == null) continue;
            final int id = o.optInt("id");
            String line;
            try {
                JSONObject st = api.with(new Api.Call<JSONObject>() {
                    @Override public JSONObject run() throws IOException {
                        return api.http.obj("GET", E + "/remote-frame/frames/" + id + "/state?viewer=frame-companion", null);
                    }
                });
                JSONObject item = st.optJSONObject("item");
                String title = item == null ? "" : item.optString("title", "");
                if (!st.optBoolean("enabled", true)) line = getString(R.string.remote_off);
                else if (!title.isEmpty()) line = title;
                else line = st.optString("message", "–");
            } catch (IOException e) {
                line = "–";
            }
            final String l = line;
            main.post(new Runnable() {
                @Override public void run() {
                    TextView v = nowViews.get(id);
                    if (v != null) v.setText(l);
                }
            });
        }
    }

    // ------------------------------------------------------------------ page

    private void render() {
        body.removeAllViews();
        nowViews.clear();
        if (settings == null) return;

        LinearLayout g = Ui.card(this);
        g.setPadding(Ui.dp(this, 16), Ui.dp(this, 10), Ui.dp(this, 14), Ui.dp(this, 4));
        Ui.switchRow(this, g, Ui.I_LAYERS, getString(R.string.rf_enabled), getString(R.string.rf_intro),
                settings.optBoolean("enabled"), new Ui.Switch.OnChange() {
                    @Override public void changed(boolean on) { putGlobal("enabled", on); }
                });
        Ui.listRow(this, g, Ui.I_STOPWATCH, getString(R.string.rf_default_fade),
                secs(settings.optDouble("defaultTransitionDurationSeconds", 0.9)), new View.OnClickListener() {
                    @Override public void onClick(View v) { chooseDefaultFade(); }
                });
        body.addView(g, Ui.full(this, 14));

        JSONArray fr = settings.optJSONArray("frames");
        if (fr == null || fr.length() == 0) {
            TextView t = Ui.text(this, getString(R.string.rf_none), 15, Ui.MUTED, false);
            t.setPadding(Ui.dp(this, 6), 0, 0, Ui.dp(this, 12));
            body.addView(t);
        } else {
            for (int i = 0; i < fr.length(); i++) {
                JSONObject o = fr.optJSONObject(i);
                if (o != null) frameCard(o);
            }
        }
        TextView add = Ui.primary(this, Ui.withIcon(this, Ui.I_PLUS, getString(R.string.rf_add)));
        add.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { addFrame(); }
        });
        body.addView(add, Ui.full(this, 14));
        TextView hint = Ui.text(this, getString(R.string.rf_hint), 13, Ui.MUTED, false);
        hint.setPadding(Ui.dp(this, 6), 0, Ui.dp(this, 6), 0);
        body.addView(hint);
    }

    private String title(JSONObject o) {
        String n = o.optString("name", "").trim();
        return n.isEmpty() ? getString(R.string.remote_name, o.optInt("id")) : n;
    }

    private void frameCard(final JSONObject o) {
        final int id = o.optInt("id");
        LinearLayout c = Ui.card(this);
        c.setPadding(Ui.dp(this, 16), Ui.dp(this, 14), Ui.dp(this, 14), Ui.dp(this, 4));
        Ui.cardHead(this, c, title(o));
        Ui.switchRow(this, c, Ui.I_POWER, getString(R.string.rf_on), null, o.optBoolean("enabled", true), new Ui.Switch.OnChange() {
            @Override public void changed(boolean on) { put(o, "enabled", on); }
        });
        LinearLayout now = Ui.listRow(this, c, Ui.I_IMAGE, getString(R.string.rf_now), "…", new View.OnClickListener() {
            @Override public void onClick(View v) { WebActivity.open(RemoteFramesActivity.this, f, "/RemoteFrame/" + id, title(o)); }
        });
        nowViews.put(id, (TextView) now.findViewWithTag("value"));
        Ui.listRow(this, c, Ui.I_PLAYLIST, getString(R.string.rf_source), sourceLabel(o), new View.OnClickListener() {
            @Override public void onClick(View v) { chooseSource(o); }
        });
        Ui.listRow(this, c, Ui.I_MAGIC, getString(R.string.rf_transition), transitionLabel(o.optString("transitionMode", "auto")), new View.OnClickListener() {
            @Override public void onClick(View v) { chooseTransition(o); }
        });
        Ui.listRow(this, c, Ui.I_STOPWATCH, getString(R.string.rf_duration), durationLabel(o), new View.OnClickListener() {
            @Override public void onClick(View v) { chooseDuration(o); }
        });
        Ui.switchRow(this, c, Ui.I_LAYERS, getString(R.string.rf_overlay), overlayOn(o) ? overlayName(o.optString("overlayDesignId")) : null,
                o.optBoolean("overlayEnabled"), new Ui.Switch.OnChange() {
                    @Override public void changed(boolean on) {
                        if (on) chooseOverlay(o); else put(o, "overlayEnabled", false);
                    }
                });
        Ui.switchRow(this, c, Ui.I_VOL_UP, getString(R.string.rf_audio), null, o.optBoolean("audioEnabled"), new Ui.Switch.OnChange() {
            @Override public void changed(boolean on) { put(o, "audioEnabled", on); }
        });
        Ui.listRow(this, c, Ui.I_DISPLAY, getString(R.string.rf_size), o.optInt("imageMaxDimension", 1600) + " px", new View.OnClickListener() {
            @Override public void onClick(View v) { chooseSize(o); }
        });
        Ui.listRow(this, c, Ui.I_SLIDERS, getString(R.string.rf_name), o.optString("name", ""), new View.OnClickListener() {
            @Override public void onClick(View v) { rename(o); }
        });
        Ui.listRow(this, c, Ui.I_LINK, getString(R.string.rf_share), "", new View.OnClickListener() {
            @Override public void onClick(View v) { share(o); }
        });
        LinearLayout del = Ui.listRow(this, c, Ui.I_STOP, getString(R.string.rf_delete), "", new View.OnClickListener() {
            @Override public void onClick(View v) { delete(o); }
        });
        ((TextView) del.getChildAt(1)).setTextColor(Ui.BAD);
        if (!o.optBoolean("enabled", true)) c.setAlpha(0.75f);
        body.addView(c, Ui.full(this, 14));
    }

    private boolean overlayOn(JSONObject o) { return o.optBoolean("overlayEnabled") && !o.optString("overlayDesignId", "").isEmpty(); }

    private String sourceLabel(JSONObject o) {
        String m = o.optString("sourceMode", "active-playlist");
        switch (m) {
            case "mirror": return getString(R.string.rf_src_mirror);
            case "playlist": {
                String n;
                synchronized (playlistNames) { n = playlistNames.get(o.optInt("playlistId")); }
                return n != null ? n : getString(R.string.rf_src_playlist);
            }
            case "folder": {
                String p = o.optString("folderPath", "");
                synchronized (folders) { for (String[] x : folders) if (x[0].equals(p)) return x[1]; }
                String s = p.replaceAll("/+$", "");
                return s.isEmpty() ? getString(R.string.rf_src_folder) : s.substring(s.lastIndexOf('/') + 1);
            }
            case "dynamic": {
                String id = o.optString("dynamicSceneId", "");
                synchronized (dynamics) { for (String[] x : dynamics) if (x[0].equals(id)) return x[1]; }
                return id.isEmpty() ? getString(R.string.rf_src_dynamic) : id;
            }
            default: return getString(R.string.rf_src_active);
        }
    }

    private String transitionLabel(String mode) {
        if ("auto".equals(mode)) return getString(R.string.rf_tr_auto);
        if ("random".equals(mode)) return getString(R.string.rf_tr_random);
        if ("none".equals(mode)) return getString(R.string.rf_tr_none);
        for (String[] t : TRANSITIONS) if (t[0].equals(mode)) return t[1];
        return mode;
    }

    private String durationLabel(JSONObject o) {
        if (!"fixed".equals(o.optString("durationMode"))) return getString(R.string.rf_follow);
        return time(o.optInt("displayDurationSeconds", 10));
    }

    private String time(int s) {
        if (s >= 3600 && s % 3600 == 0) return getString(R.string.rf_hours, s / 3600);
        if (s >= 60 && s % 60 == 0) return getString(R.string.rf_minutes, s / 60);
        return getString(R.string.rf_seconds, s);
    }

    private static String secs(double d) {
        String s = d == Math.floor(d) ? String.valueOf((int) d) : String.valueOf(d);
        return s + " s";
    }

    private String overlayName(String id) {
        synchronized (overlays) { for (String[] x : overlays) if (x[0].equals(id)) return x[1]; }
        return id;
    }

    // ------------------------------------------------------------------ choosing

    private interface Pick { void picked(int which); }

    private void pick(String title, String[] items, int checked, final Pick p) {
        if (items.length == 0) { Ui.toast(this, getString(R.string.rf_empty)); return; }
        new AlertDialog.Builder(this).setTitle(title)
                .setSingleChoiceItems(items, checked, new DialogInterface.OnClickListener() {
                    @Override public void onClick(DialogInterface d, int w) { d.dismiss(); p.picked(w); }
                })
                .setNegativeButton(R.string.cancel, null).show();
    }

    private void chooseSource(final JSONObject o) {
        final String[] modes = {"mirror", "active-playlist", "playlist", "folder", "dynamic"};
        String[] labels = {getString(R.string.rf_src_mirror), getString(R.string.rf_src_active),
                getString(R.string.rf_src_playlist) + " …", getString(R.string.rf_src_folder) + " …", getString(R.string.rf_src_dynamic) + " …"};
        int cur = java.util.Arrays.asList(modes).indexOf(o.optString("sourceMode", "active-playlist"));
        pick(getString(R.string.rf_source), labels, cur, new Pick() {
            @Override public void picked(int w) {
                final String m = modes[w];
                if (w < 2) { put(o, "sourceMode", m); return; }
                final List<String[]> opts = new ArrayList<>();
                String key, current;
                if ("playlist".equals(m)) {
                    synchronized (playlistNames) { for (Map.Entry<Integer, String> e : playlistNames.entrySet()) opts.add(new String[]{String.valueOf(e.getKey()), e.getValue()}); }
                    java.util.Collections.sort(opts, new java.util.Comparator<String[]>() {
                        @Override public int compare(String[] a, String[] b) { return a[1].compareToIgnoreCase(b[1]); }
                    });
                    key = "playlistId"; current = String.valueOf(o.optInt("playlistId"));
                } else if ("folder".equals(m)) {
                    synchronized (folders) { opts.addAll(folders); }
                    key = "folderPath"; current = o.optString("folderPath");
                } else {
                    synchronized (dynamics) { opts.addAll(dynamics); }
                    key = "dynamicSceneId"; current = o.optString("dynamicSceneId");
                }
                String[] names = new String[opts.size()];
                int sel = -1;
                for (int i = 0; i < opts.size(); i++) {
                    names[i] = opts.get(i)[1];
                    if (m.equals(o.optString("sourceMode")) && opts.get(i)[0].equals(current)) sel = i;
                }
                final String k = key;
                pick(labels[w].replace(" …", ""), names, sel, new Pick() {
                    @Override public void picked(int i) {
                        try {
                            JSONObject n = new JSONObject(o.toString());
                            n.put("sourceMode", m);
                            if ("playlistId".equals(k)) n.put(k, Integer.parseInt(opts.get(i)[0])); else n.put(k, opts.get(i)[0]);
                            save(n);
                        } catch (JSONException ignored) { }
                    }
                });
            }
        });
    }

    private void chooseTransition(final JSONObject o) {
        String[] labels = new String[TRANSITIONS.length];
        int cur = -1;
        for (int i = 0; i < TRANSITIONS.length; i++) {
            labels[i] = transitionLabel(TRANSITIONS[i][0]);
            if (TRANSITIONS[i][0].equals(o.optString("transitionMode", "auto"))) cur = i;
        }
        pick(getString(R.string.rf_transition), labels, cur, new Pick() {
            @Override public void picked(int w) { put(o, "transitionMode", TRANSITIONS[w][0]); }
        });
    }

    private void chooseDuration(final JSONObject o) {
        String[] labels = new String[DURATIONS.length];
        int cur = 0;
        boolean fixed = "fixed".equals(o.optString("durationMode"));
        for (int i = 0; i < DURATIONS.length; i++) {
            labels[i] = DURATIONS[i] == 0 ? getString(R.string.rf_follow) : time(DURATIONS[i]);
            if (fixed && DURATIONS[i] == o.optInt("displayDurationSeconds")) cur = i;
        }
        if (fixed && cur == 0) cur = -1;
        pick(getString(R.string.rf_duration), labels, cur, new Pick() {
            @Override public void picked(int w) {
                try {
                    JSONObject n = new JSONObject(o.toString());
                    if (DURATIONS[w] == 0) n.put("durationMode", "follow-slideshow");
                    else { n.put("durationMode", "fixed"); n.put("displayDurationSeconds", DURATIONS[w]); }
                    save(n);
                } catch (JSONException ignored) { }
            }
        });
    }

    private void chooseOverlay(final JSONObject o) {
        final List<String[]> opts;
        synchronized (overlays) { opts = new ArrayList<>(overlays); }
        String[] names = new String[opts.size()];
        int cur = -1;
        for (int i = 0; i < opts.size(); i++) {
            names[i] = opts.get(i)[1];
            if (opts.get(i)[0].equals(o.optString("overlayDesignId"))) cur = i;
        }
        if (names.length == 0) { Ui.toast(this, getString(R.string.rf_empty)); render(); return; }
        new AlertDialog.Builder(this).setTitle(R.string.rf_overlay)
                .setSingleChoiceItems(names, cur, new DialogInterface.OnClickListener() {
                    @Override public void onClick(DialogInterface d, int w) {
                        d.dismiss();
                        try {
                            JSONObject n = new JSONObject(o.toString());
                            n.put("overlayEnabled", true);
                            n.put("overlayDesignId", opts.get(w)[0]);
                            save(n);
                        } catch (JSONException ignored) { }
                    }
                })
                .setNegativeButton(R.string.cancel, new DialogInterface.OnClickListener() {
                    @Override public void onClick(DialogInterface d, int w) { render(); }
                })
                .setOnCancelListener(new DialogInterface.OnCancelListener() {
                    @Override public void onCancel(DialogInterface d) { render(); }
                }).show();
    }

    private void chooseSize(final JSONObject o) {
        String[] labels = new String[SIZES.length];
        int cur = -1;
        for (int i = 0; i < SIZES.length; i++) {
            labels[i] = SIZES[i] + " px";
            if (SIZES[i] == o.optInt("imageMaxDimension")) cur = i;
        }
        pick(getString(R.string.rf_size), labels, cur, new Pick() {
            @Override public void picked(int w) { put(o, "imageMaxDimension", SIZES[w]); }
        });
    }

    private void chooseDefaultFade() {
        String[] labels = new String[FADE.length];
        int cur = -1;
        for (int i = 0; i < FADE.length; i++) {
            labels[i] = secs(FADE[i]);
            if (Math.abs(FADE[i] - settings.optDouble("defaultTransitionDurationSeconds", 0.9)) < 0.01) cur = i;
        }
        pick(getString(R.string.rf_default_fade), labels, cur, new Pick() {
            @Override public void picked(int w) { putGlobal("defaultTransitionDurationSeconds", FADE[w]); }
        });
    }

    private void rename(final JSONObject o) {
        final EditText in = new EditText(this);
        in.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_CAP_SENTENCES);
        in.setSingleLine(true);
        in.setText(o.optString("name", ""));
        in.setSelection(in.getText().length());
        LinearLayout wrap = Ui.column(this);
        int p = Ui.dp(this, 20);
        wrap.setPadding(p, Ui.dp(this, 8), p, 0);
        wrap.addView(in);
        new AlertDialog.Builder(this).setTitle(R.string.rf_name).setView(wrap)
                .setPositiveButton(R.string.ok, new DialogInterface.OnClickListener() {
                    @Override public void onClick(DialogInterface d, int w) { put(o, "name", in.getText().toString().trim()); }
                })
                .setNegativeButton(R.string.cancel, null).show();
    }

    private String viewerUrl(JSONObject o) {
        return (f.https ? "https://" : "http://") + f.host + "/RemoteFrame/" + o.optInt("id");
    }

    private void share(JSONObject o) {
        Intent i = new Intent(Intent.ACTION_SEND).setType("text/plain")
                .putExtra(Intent.EXTRA_SUBJECT, title(o))
                .putExtra(Intent.EXTRA_TEXT, viewerUrl(o));
        startActivity(Intent.createChooser(i, getString(R.string.rf_share)));
    }

    private void delete(final JSONObject o) {
        new AlertDialog.Builder(this).setTitle(R.string.rf_delete).setMessage(getString(R.string.rf_delete_q, title(o)))
                .setPositiveButton(R.string.rf_delete, new DialogInterface.OnClickListener() {
                    @Override public void onClick(DialogInterface d, int w) {
                        send("DELETE", E + "/remote-frame/frames/" + o.optInt("id"), null);
                    }
                })
                .setNegativeButton(R.string.cancel, null).show();
    }

    private void addFrame() { send("POST", E + "/remote-frame/frames", null); }

    // ------------------------------------------------------------------ saving

    private void put(JSONObject o, String key, Object value) {
        try {
            JSONObject n = new JSONObject(o.toString());
            n.put(key, value);
            save(n);
        } catch (JSONException ignored) { }
    }

    /** The engine wants the whole remote frame on PUT. */
    private void save(JSONObject n) {
        send("PUT", E + "/remote-frame/frames/" + n.optInt("id"), n);
    }

    private void putGlobal(String key, Object value) {
        try {
            JSONObject b = new JSONObject();
            b.put("enabled", settings.optBoolean("enabled"));
            b.put("monitoringEnabled", settings.optBoolean("monitoringEnabled"));
            b.put("defaultTransitionDurationSeconds", settings.optDouble("defaultTransitionDurationSeconds", 0.9));
            b.put(key, value);
            send("POST", E + "/remote-frame/settings", b);
        } catch (JSONException ignored) { }
    }

    private void send(final String method, final String path, final JSONObject b) {
        new Thread(new Runnable() {
            @Override public void run() {
                try {
                    api.with(new Api.Call<Object>() {
                        @Override public Object run() throws IOException { return api.http.call(method, path, b); }
                    });
                    final JSONObject s = api.with(new Api.Call<JSONObject>() {
                        @Override public JSONObject run() throws IOException { return api.http.obj("GET", E + "/remote-frame/settings", null); }
                    });
                    main.post(new Runnable() {
                        @Override public void run() { settings = s; render(); Ui.toast(RemoteFramesActivity.this, getString(R.string.rf_saved)); }
                    });
                    pollStates();
                } catch (final IOException e) {
                    main.post(new Runnable() {
                        @Override public void run() {
                            render();
                            Ui.toast(RemoteFramesActivity.this, getString(R.string.rf_failed, e.getMessage()));
                        }
                    });
                }
            }
        }).start();
    }
}
