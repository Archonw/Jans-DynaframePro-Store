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

        TextView ver = Ui.text(this, getString(R.string.app_name) + " " + BuildConfig.VERSION_NAME, 12, Ui.MUTED, false);
        ver.setPadding(Ui.dp(this, 6), Ui.dp(this, 4), 0, 0);
        root.addView(ver);
    }
}
