package io.github.simonhalvdansson.flux;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.util.Log;
import android.view.LayoutInflater;
import android.view.View;
import android.widget.LinearLayout;

import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.CompletableFuture;
import java.util.function.Consumer;

import io.github.simonhalvdansson.flux.databinding.SettingsLicenseNoticeBinding;
import io.github.simonhalvdansson.flux.databinding.SettingsLicenseRowBinding;
import io.github.simonhalvdansson.flux.databinding.SettingsLicensesBinding;

final class LicensesPage {
    private static final String APACHE = "Apache License 2.0";
    private static final String APACHE_FILE = "apache_2.txt";

    private record Entry(String name, String creator, String terms, String file, String url, int logo) {
        Entry(String name, String creator, String url, int logo) {
            this(name, creator, APACHE, APACHE_FILE, url, logo);
        }
    }

    // Group artifacts from the same AndroidX family; individual projects retain their own rows.
    private static final Entry[] ENTRIES = {
            new Entry("AndroidX", "Google", "https://developer.android.com/jetpack/androidx", R.drawable.library_logo_androidx),
            new Entry("Error Prone annotations", "Google", "https://errorprone.info/", 0),
            new Entry("Google Sans Flex", "Google Sans Flex Authors", "SIL Open Font License 1.1",
                    "google_sans_flex_ofl.txt", "https://github.com/googlefonts/googlesans-flex", 0),
            new Entry("Guava ListenableFuture", "Google", "https://github.com/google/guava", 0),
            new Entry("Haze", "Chris Banes", "https://github.com/chrisbanes/haze/", 0),
            new Entry("JetBrains annotations", "JetBrains", "https://github.com/JetBrains/java-annotations", 0),
            new Entry("JSpecify", "JSpecify", "https://jspecify.dev/", 0),
            new Entry("Kotlin standard library", "JetBrains", "https://kotlinlang.org/", R.drawable.library_logo_kotlin),
            new Entry("kotlinx.coroutines", "JetBrains", "https://github.com/Kotlin/kotlinx.coroutines", R.drawable.library_logo_coroutines),
            new Entry("kotlinx.serialization", "JetBrains", "https://github.com/Kotlin/kotlinx.serialization", R.drawable.library_logo_kotlin),
            new Entry("Material Components for Android", "Google", "https://github.com/material-components/material-components-android",
                    R.drawable.library_logo_material_components),
            new Entry("Natural Earth", "Natural Earth contributors", "Public domain", null,
                    "https://www.naturalearthdata.com/about/terms-of-use/", 0),
            new Entry("OkHttp", "Square", "https://square.github.io/okhttp/", 0),
            new Entry("Okio", "Square", "https://square.github.io/okio/", 0),
            new Entry("Product Sans", "Google", "Proprietary", null, "https://fonts.google.com/license/productsans", 0),
            new Entry("Public Suffix List", "PSL contributors", "Mozilla Public License 2.0", "mpl_2.txt",
                    "https://publicsuffix.org/", 0)
    };

    static void show(Activity activity, LinearLayout content, String selected, Consumer<String> open) {
        LayoutInflater inflater = LayoutInflater.from(content.getContext());
        for (Entry entry : ENTRIES) {
            if (entry.name.equals(selected)) {
                showNotice(activity, content, inflater, entry);
                return;
            }
        }
        SettingsLicensesBinding card = SettingsLicensesBinding.inflate(inflater, content, false);
        content.addView(card.getRoot());
        for (Entry entry : ENTRIES) {
            SettingsLicenseRowBinding row = SettingsLicenseRowBinding.inflate(inflater, card.getRoot(), false);
            row.licenseName.setText(entry.name);
            row.licenseType.setText(entry.terms);
            row.licenseCreator.setText(entry.creator);
            if (entry.logo == 0) {
                row.licenseInitial.setText(entry.name.substring(0, 1).toUpperCase(java.util.Locale.ROOT));
            } else {
                row.licenseImage.setImageResource(entry.logo);
                row.licenseInitial.setVisibility(View.GONE);
            }
            row.getRoot().setContentDescription(activity.getString(R.string.license_row_description,
                    entry.name, entry.terms, entry.creator));
            row.getRoot().setOnClickListener(v -> open.accept(entry.name));
            card.getRoot().addView(row.getRoot());
        }
    }

    private static void showNotice(Activity activity, LinearLayout content, LayoutInflater inflater, Entry entry) {
        SettingsLicenseNoticeBinding notice = SettingsLicenseNoticeBinding.inflate(inflater, content, false);
        content.addView(notice.getRoot());
        activity.setTitle(entry.name);
        ((com.google.android.material.appbar.MaterialToolbar) activity.findViewById(R.id.detail_toolbar)).setTitle(entry.name);
        notice.licenseTitle.setText(entry.terms);
        notice.licenseAuthor.setText(entry.creator);
        notice.licenseProject.setOnClickListener(v ->
                activity.startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(entry.url))));
        if (entry.file == null) {
            notice.licenseText.setText(entry.terms.equals("Public domain")
                    ? R.string.license_earth_notice : R.string.license_product_sans_notice);
            return;
        }
        CompletableFuture.supplyAsync(() -> {
            try (InputStream stream = activity.getAssets().open("licenses/" + entry.file)) {
                // Preserve paragraphs while letting the device set the line width.
                String source = new String(stream.readAllBytes(), StandardCharsets.UTF_8).trim();
                String[] paragraphs = source.split("(?:\\R[ \\t]*){2,}");
                for (int i = 0; i < paragraphs.length; i++) {
                    paragraphs[i] = paragraphs[i].trim().replaceAll("[ \\t]*\\R[ \\t]*", " ");
                }
                return String.join("\n\n", paragraphs);
            } catch (IOException e) {
                Log.e("FluxLicenses", "Missing notice " + entry.file, e);
                return activity.getString(R.string.license_notice_unavailable);
            }
        }).thenAcceptAsync(text -> {
            if (!activity.isDestroyed()) notice.licenseText.setText(text);
        }, activity.getMainExecutor());
    }
}
