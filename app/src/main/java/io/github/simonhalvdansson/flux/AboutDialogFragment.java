package io.github.simonhalvdansson.flux;

import android.os.Bundle;

import androidx.fragment.app.Fragment;

/** Handles a dashboard restored from a version that displayed About in a dialog. */
public class AboutDialogFragment extends Fragment {
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        startActivity(SettingsActivity.aboutIntent(requireContext()));
        getParentFragmentManager().beginTransaction().remove(this).commit();
    }
}
