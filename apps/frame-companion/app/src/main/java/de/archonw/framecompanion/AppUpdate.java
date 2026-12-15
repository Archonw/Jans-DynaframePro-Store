package de.archonw.framecompanion;

import android.app.Activity;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageInstaller;
import android.net.Uri;
import android.os.Build;
import android.provider.Settings;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;

/**
 * The app updates itself (0.8.1): asks GitHub for the newest release "frame-companion-<version>" in the
 * public store repo (no login needed), downloads the APK and hands it to Android's package installer, which
 * asks the user once to confirm. Test versions are offered only when switched on (GitHub pre-releases).
 */
final class AppUpdate {

    static final String REPO = "Archonw/Jans-DynaframePro-Store";
    // the store repo has a release per pack version, so look through several pages
    private static final String API = "https://api.github.com/repos/" + REPO + "/releases?per_page=100&page=";
    private static final long DAY = 24L * 3600 * 1000;

    /** A version GitHub offers. */
    static final class Release {
        String version, apkUrl, notes, page;
        long size;
        boolean test;
    }

    interface Progress { void at(long done, long total); }

    private final Context c;
    private final SharedPreferences p;

    AppUpdate(Context c) {
        this.c = c.getApplicationContext();
        p = this.c.getSharedPreferences("framecompanion", Context.MODE_PRIVATE);
    }

    static String installed() { return BuildConfig.VERSION_NAME; }

    boolean auto() { return p.getBoolean("updAuto", true); }
    void setAuto(boolean on) { p.edit().putBoolean("updAuto", on).apply(); }
    boolean tests() { return p.getBoolean("updTests", false); }
    void setTests(boolean on) { p.edit().putBoolean("updTests", on).apply(); }
    long lastCheck() { return p.getLong("updLast", 0); }
    /** Newest version found at the last check ("" = none newer). */
    String known() { return p.getString("updKnown", ""); }

    boolean due() { return auto() && System.currentTimeMillis() - lastCheck() > DAY; }

    /** Newest release that is newer than the installed app, or null (background thread). */
    Release check() throws IOException {
        JSONArray a = new JSONArray();
        // newest first: stop at the first page that holds a normal (public) Frame Companion release
        for (int pg = 1; pg <= 10; pg++) {
            JSONArray part = page(pg);
            boolean stable = false;
            for (int i = 0; i < part.length(); i++) {
                a.put(part.opt(i));
                JSONObject r = part.optJSONObject(i);
                if (r != null && !r.optBoolean("prerelease") && r.optString("tag_name").matches("frame-companion-\\d+(\\.\\d+)*")) stable = true;
            }
            if (stable || part.length() < 100) break;
        }
        {
            Release best = null;
            for (int i = 0; i < a.length(); i++) {
                JSONObject r = a.optJSONObject(i);
                if (r == null || r.optBoolean("draft")) continue;
                String tag = r.optString("tag_name");
                if (!tag.matches("frame-companion-\\d+(\\.\\d+)*")) continue;   // skips "frame-companion-latest"
                boolean test = r.optBoolean("prerelease");
                if (test && !tests()) continue;
                String v = tag.substring("frame-companion-".length());
                if (best != null && !Api.newer(v, best.version)) continue;
                JSONArray as = r.optJSONArray("assets");
                String url = null;
                long size = 0;
                if (as != null) for (int k = 0; k < as.length(); k++) {
                    JSONObject x = as.optJSONObject(k);
                    if (x != null && x.optString("name").endsWith(".apk")) { url = x.optString("browser_download_url"); size = x.optLong("size"); }
                }
                if (url == null) continue;
                best = new Release();
                best.version = v;
                best.apkUrl = url;
                best.size = size;
                best.test = test;
                best.notes = r.optString("body", "");
                best.page = r.optString("html_url", "");
            }
            Release out = best != null && Api.newer(best.version, installed()) ? best : null;
            p.edit().putLong("updLast", System.currentTimeMillis()).putString("updKnown", out == null ? "" : out.version).apply();
            return out;
        }
    }

    private static JSONArray page(int n) throws IOException {
        HttpURLConnection h = (HttpURLConnection) new URL(API + n).openConnection();
        h.setConnectTimeout(10000);
        h.setReadTimeout(20000);
        h.setRequestProperty("Accept", "application/vnd.github+json");
        h.setRequestProperty("User-Agent", "FrameCompanion/" + installed());
        try {
            int code = h.getResponseCode();
            if (code != 200) throw new IOException("GitHub HTTP " + code);
            return new JSONArray(Http.readAll(h.getInputStream()));
        } catch (org.json.JSONException e) {
            throw new IOException("GitHub: " + e.getMessage());
        } finally {
            h.disconnect();
        }
    }

    /** May this app install APKs? (Android 8+: "Install unknown apps" for Frame Companion.) */
    boolean allowed() {
        return Build.VERSION.SDK_INT < 26 || c.getPackageManager().canRequestPackageInstalls();
    }

    static void askAllowed(Activity a) {
        if (Build.VERSION.SDK_INT >= 26) {
            a.startActivity(new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.parse("package:" + a.getPackageName())));
        }
    }

    /**
     * Downloads the APK straight into an installer session and commits it (background thread). Android then
     * shows its own "Update this app?" question; InstallResult reports the outcome.
     */
    void install(Release r, Progress progress) throws IOException {
        PackageInstaller pi = c.getPackageManager().getPackageInstaller();
        PackageInstaller.SessionParams sp = new PackageInstaller.SessionParams(PackageInstaller.SessionParams.MODE_FULL_INSTALL);
        sp.setAppPackageName(c.getPackageName());
        if (r.size > 0) sp.setSize(r.size);
        int id = pi.createSession(sp);
        PackageInstaller.Session s = pi.openSession(id);
        boolean ok = false;
        try {
            HttpURLConnection h = open(r.apkUrl, 0);
            long total = h.getContentLengthLong() > 0 ? h.getContentLengthLong() : r.size;
            InputStream in = h.getInputStream();
            OutputStream out = s.openWrite("FrameCompanion.apk", 0, total > 0 ? total : -1);
            byte[] buf = new byte[65536];
            long done = 0;
            int n;
            long lastReport = 0;
            while ((n = in.read(buf)) > 0) {
                out.write(buf, 0, n);
                done += n;
                if (progress != null && done - lastReport > 256 * 1024) { lastReport = done; progress.at(done, total); }
            }
            s.fsync(out);
            out.close();
            in.close();
            h.disconnect();
            if (total > 0 && done != total) throw new IOException("download incomplete (" + done + " of " + total + " bytes)");
            if (progress != null) progress.at(done, total);
            Intent i = new Intent(c, InstallResult.class);
            int flags = PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= 31 ? PendingIntent.FLAG_MUTABLE : 0);
            s.commit(PendingIntent.getBroadcast(c, id, i, flags).getIntentSender());
            ok = true;
        } finally {
            if (!ok) s.abandon();
            s.close();
        }
    }

    /** Follows GitHub's redirect to its download server (also https -> https on another host). */
    private static HttpURLConnection open(String url, int depth) throws IOException {
        HttpURLConnection h = (HttpURLConnection) new URL(url).openConnection();
        h.setInstanceFollowRedirects(false);
        h.setConnectTimeout(15000);
        h.setReadTimeout(30000);
        h.setRequestProperty("User-Agent", "FrameCompanion/" + installed());
        int code = h.getResponseCode();
        if (code >= 300 && code < 400 && depth < 5) {
            String loc = h.getHeaderField("Location");
            h.disconnect();
            if (loc == null) throw new IOException("HTTP " + code);
            return open(new URL(new URL(url), loc).toString(), depth + 1);
        }
        if (code != 200) { h.disconnect(); throw new IOException("HTTP " + code); }
        return h;
    }

    /** Gets the installer's answer: asks the user to confirm, or reports success / failure. */
    public static class InstallResult extends BroadcastReceiver {
        @Override
        public void onReceive(Context c, Intent i) {
            int st = i.getIntExtra(PackageInstaller.EXTRA_STATUS, PackageInstaller.STATUS_FAILURE);
            if (st == PackageInstaller.STATUS_PENDING_USER_ACTION) {
                Intent confirm = i.getParcelableExtra(Intent.EXTRA_INTENT);
                if (confirm != null) {
                    confirm.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                    c.startActivity(confirm);
                }
            } else if (st != PackageInstaller.STATUS_SUCCESS) {
                String m = i.getStringExtra(PackageInstaller.EXTRA_STATUS_MESSAGE);
                android.widget.Toast.makeText(c, c.getString(R.string.upd_failed, m == null ? String.valueOf(st) : m), android.widget.Toast.LENGTH_LONG).show();
            }
        }
    }
}
