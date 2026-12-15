package de.archonw.framecompanion;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.DialogInterface;
import android.content.Intent;
import android.os.Build;
import android.os.Bundle;
import android.text.InputType;
import android.view.View;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.TextView;

/** Start screen: the frames in the home network. */
public class MainActivity extends Activity {

    private Store store;
    private TextView power;
    private boolean switching;
    private FramePicker picker;
    private TextView updateHint;

    @Override
    protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        store = new Store(this);
        LinearLayout root = Ui.page(this);
        // big title, search and add as round glass buttons
        LinearLayout head = Ui.row(this);
        head.setPadding(0, Ui.dp(this, 8), 0, Ui.dp(this, 18));
        TextView ttl = Ui.title(this, getString(R.string.frames_title), 32);
        ttl.setSingleLine(true);
        ttl.setEllipsize(android.text.TextUtils.TruncateAt.END);
        head.addView(ttl, new LinearLayout.LayoutParams(0, -2, 1f));
        // gold power button: all found frames' screens on or off (can be hidden in the app settings)
        power = Ui.glassCircle(this, Ui.I_POWER, 18);
        power.setTextColor(Ui.ACCENT);
        power.setContentDescription(getString(R.string.power_all));
        power.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { powerAll(); }
        });
        TextView rescan = Ui.glassCircle(this, Ui.I_REFRESH, 17);
        rescan.setContentDescription(getString(R.string.rescan));
        rescan.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { picker.scan(); }
        });
        LinearLayout.LayoutParams cl = new LinearLayout.LayoutParams(Ui.dp(this, 40), Ui.dp(this, 40));
        cl.setMargins(Ui.dp(this, 8), 0, 0, 0);
        head.addView(power, new LinearLayout.LayoutParams(cl));
        head.addView(rescan, cl);
        TextView manual = Ui.glassCircle(this, Ui.I_PLUS, 20);
        manual.setContentDescription(getString(R.string.add_manual));
        manual.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { askAddress(); }
        });
        head.addView(manual, new LinearLayout.LayoutParams(cl));
        // Frame Deck: big Stream-Deck-like buttons (0.8.0)
        TextView deckBtn = Ui.glassCircle(this, Ui.I_GRID, 17);
        deckBtn.setContentDescription(getString(R.string.deck_open_deck));
        deckBtn.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { startActivity(new Intent(MainActivity.this, DeckActivity.class)); }
        });
        head.addView(deckBtn, new LinearLayout.LayoutParams(cl));
        TextView gearBtn = Ui.glassCircle(this, Ui.I_GEAR, 18);
        gearBtn.setContentDescription(getString(R.string.app_settings));
        gearBtn.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { appSettings(); }
        });
        head.addView(gearBtn, new LinearLayout.LayoutParams(cl));
        root.addView(head);
        // 0.8.1: newer app version found -> gold hint, tap opens the app settings to install it
        updateHint = Ui.button(this, "", 14, Ui.ACCENT, Ui.ON_ACCENT);
        updateHint.setVisibility(View.GONE);
        updateHint.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { startActivity(new Intent(MainActivity.this, AppSettingsActivity.class).putExtra("checkUpdate", true)); }
        });
        root.addView(updateHint, Ui.full(this, 12));

        picker = new FramePicker(this, store, new FramePicker.OnPick() {
            @Override public void pick(Frame f) { open(f); }
        }, new FramePicker.OnPick() {
            @Override public void pick(Frame f) { menu(f); }
        });
        picker.onRemote = new FramePicker.OnRemote() {
            @Override public void pick(Frame f, String path, String title) { openRemote(f, path, title); }
        };
        root.addView(picker.view);
        PullScroll.on(root, new Runnable() { @Override public void run() { picker.scan(); } });

        if (Build.VERSION.SDK_INT >= 33
                && checkSelfPermission("android.permission.POST_NOTIFICATIONS") != android.content.pm.PackageManager.PERMISSION_GRANTED) {
            requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"}, 1);
        }
        picker.scan();
        if (saved == null && Deck.startHere(this) && !getIntent().getBooleanExtra("noDeck", false)) {
            startActivity(new Intent(this, DeckActivity.class));
        }
    }

    @Override
    protected void onResume() {
        super.onResume();
        picker.reload();
        power.setVisibility(store.powerAll() ? View.VISIBLE : View.GONE);
        showUpdateHint();
        final AppUpdate upd = new AppUpdate(this);
        if (upd.due()) new Thread(new Runnable() {
            @Override public void run() {
                try { upd.check(); } catch (Exception ignored) { }
                runOnUiThread(new Runnable() { @Override public void run() { showUpdateHint(); } });
            }
        }).start();
    }

    private void showUpdateHint() {
        String v = new AppUpdate(this).known();
        boolean show = !v.isEmpty() && Api.newer(v, AppUpdate.installed());
        updateHint.setText(show ? getString(R.string.upd_hint, v) : "");
        updateHint.setVisibility(show ? View.VISIBLE : View.GONE);
    }

    @Override
    protected void onDestroy() {
        picker.stop();
        super.onDestroy();
    }

    private void open(final Frame f) {
        if (f.needsKey()) {
            Connect.show(this, f, new Runnable() {
                @Override public void run() { open(f); }
            });
            return;
        }
        store.save(f, true);
        startActivity(new Intent(this, FrameActivity.class).putExtra("host", f.host));
    }

    /** Show one of the frame's remote frames on the phone. */
    private void openRemote(final Frame f, final String path, final String title) {
        if (f.needsKey()) {
            Connect.show(this, f, new Runnable() {
                @Override public void run() { openRemote(f, path, title); }
            });
            return;
        }
        store.save(f, true);
        WebActivity.open(this, f, path, title);
    }

    private void menu(final Frame f) {
        new AlertDialog.Builder(this)
                .setTitle(f.name)
                .setItems(new CharSequence[]{getString(R.string.open), getString(R.string.login_settings), getString(R.string.remove)},
                        new DialogInterface.OnClickListener() {
                            @Override public void onClick(DialogInterface d, int which) {
                                if (which == 0) open(f);
                                else if (which == 1) Connect.show(MainActivity.this, f, new Runnable() {
                                    @Override public void run() { picker.reload(); }
                                });
                                else {
                                    store.forget(f);
                                    picker.frames.remove(f);
                                    picker.reload();
                                }
                            }
                        })
                .show();
    }

    private void appSettings() {
        startActivity(new Intent(this, AppSettingsActivity.class));
    }

    /** Asks every reachable frame whether its screen is on; if any is on, all go off, otherwise all go on. */
    private void powerAll() {
        if (switching) return;
        final java.util.List<Frame> targets = new java.util.ArrayList<>();
        for (Frame f : picker.frames) if (f.state == Frame.OK || f.state == Frame.LOGIN && f.hasLogin()) targets.add(f);
        if (targets.isEmpty()) { Ui.toast(this, getString(R.string.power_none)); return; }
        switching = true;
        power.setAlpha(0.5f);
        new Thread(new Runnable() {
            @Override public void run() {
                // same test as the Control page: display power "off" or the slideshow sleeping
                int known = 0;
                boolean anyOn = false;
                for (Frame f : targets) {
                    try {
                        final Api api = new Api(f);
                        Boolean off = api.with(new Api.Call<Boolean>() {
                            @Override public Boolean run() throws java.io.IOException {
                                String s = api.displayPower();
                                boolean sleeping = false;
                                try { sleeping = api.status().optBoolean("isSleeping", false); } catch (java.io.IOException ignored) { }
                                if (s.isEmpty() && !sleeping) return null;
                                return sleeping || !s.isEmpty() && !"on".equals(s);
                            }
                        });
                        if (off == null) continue;
                        known++;
                        if (!off) anyOn = true;
                    } catch (Exception ignored) { }
                }
                // nobody says: just do the opposite of the last press
                final boolean on = known == 0 ? !store.lastPowerAllOn() : !anyOn;
                store.setLastPowerAllOn(on);
                int ok = 0;
                for (Frame f : targets) {
                    try {
                        final Api api = new Api(f);
                        api.with(new Api.Call<Void>() { @Override public Void run() throws java.io.IOException { api.setDisplay(on); return null; } });
                        ok++;
                    } catch (Exception ignored) { }
                }
                final int done = ok;
                runOnUiThread(new Runnable() {
                    @Override public void run() {
                        switching = false;
                        power.setAlpha(1f);
                        Ui.toast(MainActivity.this, getString(on ? R.string.power_all_on : R.string.power_all_off, done, targets.size()));
                    }
                });
            }
        }).start();
    }

    private void askAddress() {
        final EditText in = new EditText(this);
        in.setHint(R.string.manual_hint);
        in.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_URI);
        in.setSingleLine(true);
        LinearLayout box = Ui.column(this);
        int p = Ui.dp(this, 20);
        box.setPadding(p, 0, p, 0);
        box.addView(in);
        new AlertDialog.Builder(this)
                .setTitle(R.string.manual_title)
                .setView(box)
                .setPositiveButton(R.string.ok, new DialogInterface.OnClickListener() {
                    @Override public void onClick(DialogInterface d, int w) {
                        String host = in.getText().toString().trim()
                                .replaceAll("^https?://", "").replaceAll("/.*$", "");
                        if (host.isEmpty()) return;
                        Frame f = store.find(host);
                        if (f == null) f = new Frame(host, host);
                        store.save(f, true);
                        picker.reload();
                        picker.scan();
                    }
                })
                .setNegativeButton(R.string.cancel, null)
                .show();
    }
}
