package de.archonw.framecompanion;

import android.app.Activity;
import android.os.Bundle;
import android.widget.LinearLayout;
import android.widget.TextView;

/** The app's own settings (gear on the Frames page): power button for all frames, page a frame opens with. */
public class AppSettingsActivity extends Activity {

    @Override
    protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        final Store store = new Store(this);
        LinearLayout root = Ui.page(this);
        Ui.header(this, root, getString(R.string.app_settings), null);

        LinearLayout home = Ui.card(this);
        Ui.cardHead(this, home, getString(R.string.set_frames_page));
        Ui.switchRow(this, home, Ui.I_POWER, getString(R.string.show_power_all), getString(R.string.show_power_all_sub), store.powerAll(),
                new Ui.Switch.OnChange() { @Override public void changed(boolean on) { store.setPowerAll(on); } });
        root.addView(home, Ui.full(this, 14));

        LinearLayout open = Ui.card(this);
        Ui.cardHead(this, open, getString(R.string.start_page));
        final int[] tabs = {Ui.TAB_CONTROL, Ui.TAB_SEND, Ui.TAB_PLAYLISTS};
        int cur = 0;
        for (int i = 0; i < tabs.length; i++) if (tabs[i] == store.startTab()) cur = i;
        open.addView(Ui.segmented(this, new String[]{getString(R.string.tab_control), getString(R.string.tab_send), getString(R.string.tab_playlists)}, cur,
                new Ui.Segment() { @Override public void selected(int i) { store.setStartTab(tabs[i]); } }), Ui.full(this, 6));
        TextView hint = Ui.text(this, getString(R.string.start_page_sub), 13, Ui.MUTED, false);
        hint.setPadding(Ui.dp(this, 4), Ui.dp(this, 4), 0, 0);
        open.addView(hint);
        root.addView(open, Ui.full(this, 14));

        LinearLayout deckCard = Ui.card(this);
        Ui.cardHead(this, deckCard, getString(R.string.deck_title));
        TextView dsub = Ui.text(this, getString(R.string.deck_card_sub), 13, Ui.MUTED, false);
        dsub.setPadding(Ui.dp(this, 4), 0, 0, Ui.dp(this, 8));
        deckCard.addView(dsub);
        Ui.listRow(this, deckCard, Ui.I_GRID, getString(R.string.deck_open_deck), null, new android.view.View.OnClickListener() {
            @Override public void onClick(android.view.View v) { startActivity(new android.content.Intent(AppSettingsActivity.this, DeckActivity.class)); }
        });
        Ui.switchRow(this, deckCard, Ui.I_PLAY_CIRCLE, getString(R.string.deck_start_here), null, Deck.startHere(this),
                new Ui.Switch.OnChange() { @Override public void changed(boolean on) { Deck.setStartHere(AppSettingsActivity.this, on); } });
        root.addView(deckCard, Ui.full(this, 14));

        root.addView(updateCard(), Ui.full(this, 14));

        TextView ver = Ui.text(this, getString(R.string.app_name) + " " + BuildConfig.VERSION_NAME, 12, Ui.MUTED, false);
        ver.setPadding(Ui.dp(this, 6), Ui.dp(this, 4), 0, 0);
        root.addView(ver);
    }

    // ------------------------------------------------------------------ app update (0.8.1)

    private AppUpdate upd;
    private AppUpdate.Release found;
    private TextView updState, updNotes, updBtn;
    private boolean updBusy;

    private LinearLayout updateCard() {
        upd = new AppUpdate(this);
        LinearLayout card = Ui.card(this);
        Ui.cardHead(this, card, getString(R.string.upd_title));
        updState = Ui.text(this, "", 14, Ui.TEXT, false);
        updState.setPadding(Ui.dp(this, 4), 0, 0, Ui.dp(this, 10));
        card.addView(updState);
        updBtn = Ui.primary(this, getString(R.string.upd_check));
        updBtn.setOnClickListener(new android.view.View.OnClickListener() {
            @Override public void onClick(android.view.View v) { if (found != null) install(); else check(); }
        });
        card.addView(updBtn, Ui.full(this, 8));
        updNotes = Ui.text(this, "", 13, Ui.MUTED, false);
        updNotes.setPadding(Ui.dp(this, 4), 0, 0, Ui.dp(this, 6));
        updNotes.setVisibility(android.view.View.GONE);
        card.addView(updNotes);
        Ui.switchRow(this, card, Ui.I_RECENT, getString(R.string.upd_auto), getString(R.string.upd_auto_sub), upd.auto(),
                new Ui.Switch.OnChange() { @Override public void changed(boolean on) { upd.setAuto(on); } });
        Ui.switchRow(this, card, Ui.I_MAGIC, getString(R.string.upd_tests), getString(R.string.upd_tests_sub), upd.tests(),
                new Ui.Switch.OnChange() { @Override public void changed(boolean on) { upd.setTests(on); found = null; check(); } });
        showState(null);
        if (getIntent().getBooleanExtra("checkUpdate", false) || upd.due()) check();
        return card;
    }

    private void showState(String error) {
        if (found != null) {
            updState.setText(getString(found.test ? R.string.upd_found_test : R.string.upd_found, found.version, AppUpdate.installed()));
            updBtn.setText(getString(R.string.upd_install, found.version));
            String n = found.notes == null ? "" : found.notes.trim();
            updNotes.setText(n.length() > 1200 ? n.substring(0, 1200) + "…" : n);
            updNotes.setVisibility(n.isEmpty() ? android.view.View.GONE : android.view.View.VISIBLE);
            return;
        }
        updNotes.setVisibility(android.view.View.GONE);
        updBtn.setText(R.string.upd_check);
        String last = upd.lastCheck() == 0 ? getString(R.string.upd_never)
                : android.text.format.DateUtils.getRelativeTimeSpanString(upd.lastCheck(), System.currentTimeMillis(), 60000).toString();
        String s = getString(R.string.upd_current, AppUpdate.installed(), last);
        if (error != null) s += "\n" + getString(R.string.upd_check_failed, error);
        updState.setText(s);
    }

    private void check() {
        if (updBusy) return;
        updBusy = true;
        updBtn.setAlpha(0.5f);
        updState.setText(R.string.upd_checking);
        new Thread(new Runnable() {
            @Override public void run() {
                AppUpdate.Release r = null;
                String err = null;
                try { r = upd.check(); } catch (java.io.IOException e) { err = String.valueOf(e.getMessage()); }
                final AppUpdate.Release rr = r;
                final String error = err;
                runOnUiThread(new Runnable() {
                    @Override public void run() {
                        updBusy = false;
                        updBtn.setAlpha(1f);
                        found = rr;
                        showState(error);
                        if (rr == null && error == null) Ui.toast(AppSettingsActivity.this, getString(R.string.upd_none));
                    }
                });
            }
        }).start();
    }

    private void install() {
        if (updBusy || found == null) return;
        if (!upd.allowed()) {
            new android.app.AlertDialog.Builder(this)
                    .setTitle(R.string.upd_allow_title)
                    .setMessage(R.string.upd_allow_text)
                    .setPositiveButton(R.string.upd_allow_open, new android.content.DialogInterface.OnClickListener() {
                        @Override public void onClick(android.content.DialogInterface d, int w) { AppUpdate.askAllowed(AppSettingsActivity.this); }
                    })
                    .setNegativeButton(R.string.cancel, null).show();
            return;
        }
        updBusy = true;
        updBtn.setAlpha(0.5f);
        final AppUpdate.Release r = found;
        updState.setText(getString(R.string.upd_downloading, 0));
        new Thread(new Runnable() {
            @Override public void run() {
                String err = null;
                try {
                    upd.install(r, new AppUpdate.Progress() {
                        @Override public void at(final long done, final long total) {
                            runOnUiThread(new Runnable() {
                                @Override public void run() {
                                    int pc = total > 0 ? (int) (done * 100 / total) : 0;
                                    updState.setText(getString(R.string.upd_downloading, pc));
                                }
                            });
                        }
                    });
                } catch (Exception e) { err = String.valueOf(e.getMessage()); }
                final String error = err;
                runOnUiThread(new Runnable() {
                    @Override public void run() {
                        updBusy = false;
                        updBtn.setAlpha(1f);
                        if (error != null) { showState(error); Ui.toast(AppSettingsActivity.this, getString(R.string.upd_failed, error)); }
                        else updState.setText(R.string.upd_confirm);
                    }
                });
            }
        }).start();
    }
}
