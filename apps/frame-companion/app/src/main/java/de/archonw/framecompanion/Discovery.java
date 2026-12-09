package de.archonw.framecompanion;

import android.content.Context;
import android.net.nsd.NsdManager;
import android.net.nsd.NsdServiceInfo;
import android.net.wifi.WifiManager;
import android.os.Handler;
import android.os.Looper;

import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.Inet4Address;
import java.net.InetAddress;
import java.net.InterfaceAddress;
import java.net.NetworkInterface;
import java.net.URL;
import java.security.SecureRandom;
import java.security.cert.X509Certificate;
import java.util.ArrayDeque;
import java.util.Collections;
import java.util.Enumeration;
import java.util.HashSet;
import java.util.LinkedHashSet;
import java.util.Set;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicBoolean;

import javax.net.ssl.HostnameVerifier;
import javax.net.ssl.HttpsURLConnection;
import javax.net.ssl.SSLContext;
import javax.net.ssl.SSLSocketFactory;
import javax.net.ssl.TrustManager;
import javax.net.ssl.X509TrustManager;

/**
 * Finds DynaFrames on the local network in two ways at once:
 * 1. asks every address of the phone's own subnet for DynaFrame's /engine-proxy/sync/status
 *    (the same check the Home Assistant integration uses),
 * 2. listens to mDNS (Bonjour) announcements and checks the hosts it hears about,
 *    which also finds frames in a larger network than a /24.
 */
final class Discovery {

    interface Listener {
        void onFrame(Frame f);   // called on the main thread
        void onDone();           // called on the main thread
        void onHint(String host, String name, String id);   // another frame told us about this one
    }

    private static final String[] MDNS_TYPES = {"_device-info._tcp.", "_smb._tcp.", "_http._tcp.", "_workstation._tcp."};

    /** Ports a DynaFrame in Docker is often mapped to (checked only on hosts that answered on 80/443). */
    static final int[] EXTRA_PORTS = {8080, 8081, 8000, 8003, 8008, 8090, 8443, 8888, 9080, 5000};

    private final Context ctx;
    private final Listener listener;
    private final Handler main = new Handler(Looper.getMainLooper());
    private final Set<String> probed = Collections.synchronizedSet(new HashSet<String>());
    private final AtomicBoolean stopped = new AtomicBoolean(false);
    private ExecutorService pool;
    private NsdManager nsd;
    private final Set<NsdManager.DiscoveryListener> nsdListeners = new HashSet<>();
    private final ArrayDeque<NsdServiceInfo> resolveQueue = new ArrayDeque<>();
    private boolean resolving;
    private WifiManager.MulticastLock lock;

    Discovery(Context ctx, Listener listener) {
        this.ctx = ctx.getApplicationContext();
        this.listener = listener;
    }

    void start(java.util.Collection<String> extraHosts) {
        pool = Executors.newFixedThreadPool(64);
        startMdns();
        final Set<String> hosts = new LinkedHashSet<>(extraHosts);
        local = subnetHosts();
        // Networks of frames we already know: when the phone reaches home through a VPN
        // (e.g. Tailscale subnet router) or mobile data, its own interfaces say nothing about them.
        for (String h : extraHosts) hosts.addAll(neighbours(h));
        hosts.addAll(local);
        for (final String h : hosts) submitProbe(h);
        // Give mDNS a little longer than the subnet sweep, then report "done".
        new Thread(new Runnable() {
            @Override public void run() {
                try { Thread.sleep(local.isEmpty() ? 15000 : 9000); } catch (InterruptedException ignored) { }
                main.post(new Runnable() {
                    @Override public void run() {
                        if (!stopped.get()) listener.onDone();
                        stop();
                    }
                });
            }
        }).start();
    }

    void stop() {
        if (stopped.getAndSet(true)) return;
        if (pool != null) pool.shutdownNow();
        if (nsd != null) {
            for (NsdManager.DiscoveryListener l : nsdListeners) {
                try { nsd.stopServiceDiscovery(l); } catch (Exception ignored) { }
            }
        }
        if (lock != null && lock.isHeld()) {
            try { lock.release(); } catch (Exception ignored) { }
        }
    }

    private Set<String> local = new HashSet<>();

    /** All addresses of the /24 a known IPv4 frame lives in (its own first). */
    static Set<String> neighbours(String host) {
        Set<String> out = new LinkedHashSet<>();
        String h = host.replaceAll(":\\d+$", "");
        if (!h.matches("\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}")) return out;
        String net = h.substring(0, h.lastIndexOf('.') + 1);
        for (int i = 1; i < 255; i++) out.add(net + i);
        return out;
    }

    /** Hosts another source (e.g. a logged-in frame's own frame list) told us about. */
    void addHosts(java.util.Collection<String> hosts) {
        for (String h : hosts) submitProbe(h);
    }

    private void submitProbe(final String host) {
        if (stopped.get() || !probed.add(host)) return;
        try {
            pool.execute(new Runnable() {
                @Override public void run() {
                    final java.util.List<String[]> hints = new java.util.ArrayList<>();
                    // Outside the phone's own Wi-Fi (VPN, mobile data) answers take longer.
                    boolean near = local.contains(host);
                    final Frame f = probe(host, near ? 900 : 2500, near ? 1500 : 4000, hints);
                    for (final String[] h : hints) {
                        main.post(new Runnable() {
                            @Override public void run() { if (!stopped.get()) listener.onHint(h[0], h[1], h[2]); }
                        });
                        submitProbe(h[0]);
                    }
                    // Something answered on port 80/443 but it is not a DynaFrame (e.g. a Unraid/NAS
                    // web page): DynaFrame may run there in Docker on another port.
                    if (f == null && !host.contains(":")) for (int p : EXTRA_PORTS) submitProbe(host + ":" + p);
                    if (f != null && !stopped.get()) {
                        main.post(new Runnable() {
                            @Override public void run() { if (!stopped.get()) listener.onFrame(f); }
                        });
                    }
                }
            });
        } catch (Exception ignored) {
        }
    }

    // ---------------------------------------------------------------- subnet

    /** All addresses of the phone's private IPv4 networks (at most a /24 each, like the HA integration). */
    static Set<String> subnetHosts() {
        Set<String> out = new LinkedHashSet<>();
        try {
            Enumeration<NetworkInterface> ifs = NetworkInterface.getNetworkInterfaces();
            while (ifs != null && ifs.hasMoreElements()) {
                NetworkInterface ni = ifs.nextElement();
                if (!ni.isUp() || ni.isLoopback()) continue;
                for (InterfaceAddress ia : ni.getInterfaceAddresses()) {
                    InetAddress a = ia.getAddress();
                    if (!(a instanceof Inet4Address) || !a.isSiteLocalAddress()) continue;
                    int prefix = Math.max(ia.getNetworkPrefixLength(), 24);
                    byte[] b = a.getAddress();
                    int ip = ((b[0] & 255) << 24) | ((b[1] & 255) << 16) | ((b[2] & 255) << 8) | (b[3] & 255);
                    int mask = prefix == 0 ? 0 : -1 << (32 - prefix);
                    int net = ip & mask;
                    int count = 1 << (32 - prefix);
                    // Own neighbourhood first, so nearby frames show up quickly.
                    for (int i = 1; i < count - 1; i++) {
                        int x = net | i;
                        if (x == ip) continue;
                        out.add(((x >>> 24) & 255) + "." + ((x >>> 16) & 255) + "." + ((x >>> 8) & 255) + "." + (x & 255));
                    }
                }
            }
        } catch (Exception ignored) {
        }
        return out;
    }

    // ---------------------------------------------------------------- mDNS

    private void startMdns() {
        try {
            WifiManager wm = (WifiManager) ctx.getSystemService(Context.WIFI_SERVICE);
            if (wm != null) {
                lock = wm.createMulticastLock("framecompanion");
                lock.setReferenceCounted(false);
                lock.acquire();
            }
        } catch (Exception ignored) {
        }
        try {
            nsd = (NsdManager) ctx.getSystemService(Context.NSD_SERVICE);
        } catch (Exception e) {
            nsd = null;
        }
        if (nsd == null) return;
        for (String type : MDNS_TYPES) {
            NsdManager.DiscoveryListener l = new NsdManager.DiscoveryListener() {
                @Override public void onStartDiscoveryFailed(String t, int c) { }
                @Override public void onStopDiscoveryFailed(String t, int c) { }
                @Override public void onDiscoveryStarted(String t) { }
                @Override public void onDiscoveryStopped(String t) { }
                @Override public void onServiceLost(NsdServiceInfo s) { }
                @Override public void onServiceFound(NsdServiceInfo s) { queueResolve(s); }
            };
            try {
                nsd.discoverServices(type, NsdManager.PROTOCOL_DNS_SD, l);
                nsdListeners.add(l);
            } catch (Exception ignored) {
            }
        }
    }

    private synchronized void queueResolve(NsdServiceInfo s) {
        if (stopped.get()) return;
        resolveQueue.add(s);
        nextResolve();
    }

    @SuppressWarnings("deprecation")
    private synchronized void nextResolve() {
        if (resolving || stopped.get()) return;
        NsdServiceInfo s = resolveQueue.poll();
        if (s == null) return;
        resolving = true;
        try {
            nsd.resolveService(s, new NsdManager.ResolveListener() {
                @Override public void onResolveFailed(NsdServiceInfo i, int c) { done(); }
                @Override public void onServiceResolved(NsdServiceInfo i) {
                    InetAddress a = i.getHost();
                    if (a instanceof Inet4Address) submitProbe(a.getHostAddress());
                    done();
                }
                private void done() {
                    synchronized (Discovery.this) { resolving = false; }
                    nextResolve();
                }
            });
        } catch (Exception e) {
            resolving = false;
        }
    }

    // ---------------------------------------------------------------- probe

    /**
     * Checks whether host is a DynaFrame. Returns null when it is not one,
     * a Frame with state OFFLINE when it does not answer at all.
     */
    static Frame probe(String host, int connectMs, int readMs) { return probe(host, connectMs, readMs, null); }

    static Frame probe(String host, int connectMs, int readMs, java.util.List<String[]> hints) {
        boolean answered = false;
        String[] schemes = host.matches(".*:(8443|9443|4443)$") ? new String[]{"https", "http"} : new String[]{"http", "https"};
        for (String scheme : schemes) {
            HttpURLConnection c = null;
            try {
                c = open(scheme + "://" + host + "/engine-proxy/sync/status", connectMs, readMs);
                int code = c.getResponseCode();
                answered = true;
                if (code == 200) {
                    JSONObject o = new JSONObject(readAll(c.getInputStream()));
                    String id = o.optString("frameId", "");
                    if (id.isEmpty()) return null;
                    Frame f = new Frame(host, o.optString("frameName", host));
                    f.id = id;
                    if (hints != null) collectHints(o.opt("discoveredFrames"), hints);
                    f.state = Frame.OK;
                    return f;
                }
                if (code >= 300 && code < 400) {
                    String loc = String.valueOf(c.getHeaderField("Location"));
                    // DynaFrame's own login (/Connect) and the Web Login plugin (/dfr-login) are clear signs;
                    // a general login page could be any web app, so then the page must say "DynaFrame".
                    boolean ours = loc.contains("/dfr-login") || loc.contains("/Connect");
                    boolean someLogin = loc.contains("/Account/Login") || loc.contains("/Login");
                    if (ours || someLogin && (isDynaFramePage(scheme, host, connectMs, readMs)
                            || isDynaFramePage("https", host, connectMs, readMs))) {
                        Frame f = new Frame(host, host);
                        f.state = Frame.LOGIN;
                        f.https = true;
                        return f;
                    }
                    if (loc.startsWith("https://")) continue;   // frame forces https: try that
                    return null;
                }
                if (code == 401 || code == 403) {
                    // A login-protected DynaFrame answers like this for API calls without a session.
                    if (isDynaFramePage(scheme, host, connectMs, readMs)
                            || (scheme.equals("http") && isDynaFramePage("https", host, connectMs, readMs))) {
                        Frame f = new Frame(host, host);
                        f.state = Frame.LOGIN;
                        f.https = true;
                        return f;
                    }
                }
                return null;
            } catch (java.net.SocketTimeoutException e) {
                if (!answered) break;          // nobody there: do not wait for https as well
                return null;
            } catch (java.net.ConnectException e) {
                // port closed: maybe the frame only speaks https
            } catch (Exception e) {
                if (answered) return null;
                break;                         // no route, TLS trouble, ...: not a frame we can show
            } finally {
                if (c != null) c.disconnect();
            }
        }
        if (!answered) {
            Frame f = new Frame(host, host);
            f.state = Frame.OFFLINE;
            return f;
        }
        return null;
    }

    private static final java.util.regex.Pattern IPV4 =
            java.util.regex.Pattern.compile("\\b(\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}\\.\\d{1,3})\\b");

    /**
     * sync/status lists the other frames a frame knows: take every LAN address it has for them
     * (ipAddress and endpoints), plus name and id. A frame in Docker with host networking often
     * reports the Docker bridge (172.17.0.1) first, so bridge gateways are skipped and the other
     * endpoints are used. Their port is the engine (8001); the app needs the web UI, so it probes
     * the plain address, which then tries the usual Docker ports (8003 etc.) as well.
     */
    static void collectHints(Object list, java.util.List<String[]> out) {
        if (!(list instanceof org.json.JSONArray)) return;
        org.json.JSONArray a = (org.json.JSONArray) list;
        for (int i = 0; i < a.length(); i++) {
            JSONObject o = a.optJSONObject(i);
            if (o == null) continue;
            String name = null, id = null;
            int port = 0;
            Set<String> ips = new LinkedHashSet<>();
            java.util.Iterator<String> keys = o.keys();
            while (keys.hasNext()) {
                String k = keys.next();
                Object v = o.opt(k);
                String lk = k.toLowerCase();
                if (port == 0 && (lk.equals("webport") || lk.equals("httpport") || lk.equals("webuiport"))) {
                    int pv = v instanceof Number ? ((Number) v).intValue() : 0;
                    if (v instanceof String) try { pv = Integer.parseInt(((String) v).trim()); } catch (NumberFormatException ignored) { }
                    if (pv > 0 && pv < 65536) port = pv;
                }
                if (v instanceof String) {
                    String sv = (String) v;
                    if (name == null && (lk.equals("framename") || lk.equals("name") || lk.equals("displayname"))) name = sv;
                    if (id == null && (lk.equals("frameid") || lk.equals("id"))) id = sv;
                }
                addIps(v, ips, 0);
            }
            for (String ip : ips) out.add(new String[]{port > 0 && port != 80 && port != 443 ? ip + ":" + port : ip, name, id});
        }
    }

    /** All usable IPv4 addresses in a value (strings, arrays, nested objects such as endpoints). */
    private static void addIps(Object v, Set<String> ips, int depth) {
        if (depth > 3 || v == null) return;
        if (v instanceof String) {
            java.util.regex.Matcher m = IPV4.matcher((String) v);
            while (m.find()) if (usable(m.group(1))) ips.add(m.group(1));
        } else if (v instanceof org.json.JSONArray) {
            org.json.JSONArray a = (org.json.JSONArray) v;
            for (int i = 0; i < a.length(); i++) addIps(a.opt(i), ips, depth + 1);
        } else if (v instanceof JSONObject) {
            JSONObject o = (JSONObject) v;
            java.util.Iterator<String> it = o.keys();
            while (it.hasNext()) addIps(o.opt(it.next()), ips, depth + 1);
        }
    }

    /** Not loopback, link-local or a Docker/VM bridge gateway (172.16-31.x.1). */
    static boolean usable(String ip) {
        if (ip.startsWith("127.") || ip.startsWith("169.254.") || ip.startsWith("0.")) return false;
        String[] p = ip.split("\\.");
        if (p.length != 4) return false;
        try {
            int a = Integer.parseInt(p[0]), b = Integer.parseInt(p[1]), d = Integer.parseInt(p[3]);
            if (a > 255 || b > 255 || d > 255) return false;
            if (a == 172 && b >= 16 && b <= 31 && d == 1) return false;
        } catch (NumberFormatException e) { return false; }
        return true;
    }

    private static boolean isDynaFramePage(String scheme, String host, int connectMs, int readMs) {
        HttpURLConnection c = null;
        try {
            c = open(scheme + "://" + host + "/RemoteFrame", connectMs, readMs);
            c.setInstanceFollowRedirects(true);
            int code = c.getResponseCode();
            InputStream in = code >= 400 ? c.getErrorStream() : c.getInputStream();
            String body = in == null ? "" : readAll(in);
            String l = body.toLowerCase();
            return l.contains("dynaframe");
        } catch (Exception e) {
            return false;
        } finally {
            if (c != null) c.disconnect();
        }
    }

    private static HttpURLConnection open(String url, int connectMs, int readMs) throws Exception {
        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
        c.setConnectTimeout(connectMs);
        c.setReadTimeout(readMs);
        c.setInstanceFollowRedirects(false);
        c.setRequestProperty("Accept", "application/json");
        c.setRequestProperty("User-Agent", "FrameCompanion");
        if (c instanceof HttpsURLConnection) {
            // Frames on the LAN use self-signed certificates; we only read the public status here.
            ((HttpsURLConnection) c).setSSLSocketFactory(trustAll());
            ((HttpsURLConnection) c).setHostnameVerifier(new HostnameVerifier() {
                @Override public boolean verify(String h, javax.net.ssl.SSLSession s) { return true; }
            });
        }
        return c;
    }

    private static SSLSocketFactory trustAllFactory;

    private static synchronized SSLSocketFactory trustAll() throws Exception {
        if (trustAllFactory == null) {
            SSLContext sc = SSLContext.getInstance("TLS");
            sc.init(null, new TrustManager[]{new X509TrustManager() {
                @Override public void checkClientTrusted(X509Certificate[] c, String a) { }
                @Override public void checkServerTrusted(X509Certificate[] c, String a) { }
                @Override public X509Certificate[] getAcceptedIssuers() { return new X509Certificate[0]; }
            }}, new SecureRandom());
            trustAllFactory = sc.getSocketFactory();
        }
        return trustAllFactory;
    }

    static String readAll(InputStream in) throws Exception {
        ByteArrayOutputStream bo = new ByteArrayOutputStream();
        byte[] buf = new byte[8192];
        int n;
        int total = 0;
        while ((n = in.read(buf)) > 0 && total < 512 * 1024) {
            bo.write(buf, 0, n);
            total += n;
        }
        in.close();
        return bo.toString("UTF-8");
    }

}
