package io.github.simonhalvdansson.flux;

import android.content.Context;
import android.animation.ValueAnimator;
import android.content.res.ColorStateList;
import android.graphics.Color;
import android.graphics.Outline;
import android.graphics.Rect;
import android.graphics.Typeface;
import android.graphics.drawable.ColorDrawable;
import android.graphics.drawable.Drawable;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.RippleDrawable;
import android.graphics.drawable.StateListDrawable;
import android.text.Layout;
import android.transition.Fade;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.view.ViewOutlineProvider;
import android.view.animation.PathInterpolator;
import android.widget.AbsListView;
import android.widget.BaseAdapter;
import android.widget.CheckedTextView;
import android.widget.FrameLayout;
import android.widget.ListView;
import android.widget.PopupWindow;

import androidx.core.graphics.ColorUtils;
import androidx.appcompat.content.res.AppCompatResources;

import com.google.android.material.color.MaterialColors;

import java.util.List;
import java.util.function.Consumer;
import java.util.function.IntConsumer;

/** One anchored, keyboard-navigable menu for market fields and preference rows. */
final class ChoiceMenu {
    private ChoiceMenu() {}

    record Options(String[] items, int selected, IntConsumer save, int sidePaddingDp) {
        Options(String[] items, int selected, IntConsumer save) {
            this(items, selected, save, 12);
        }

        void show(View anchor) {
            ChoiceMenu.show(anchor, items, selected, save, sidePaddingDp);
        }
    }

    static Options countries(RegionConfig.Country current, Consumer<RegionConfig.Country> choose) {
        List<RegionConfig.Country> countries = RegionConfig.getCountries();
        String[] names = countries.stream().map(RegionConfig.Country::getDisplayName).toArray(String[]::new);
        return new Options(names, countries.indexOf(current), index -> {
            RegionConfig.Country selected = countries.get(index);
            if (selected != current) choose.accept(selected);
        }, 16);
    }

    static Options areas(RegionConfig.Country country, String current, Consumer<String> choose) {
        List<RegionConfig.Area> areas = country.getAreas();
        String[] labels = areas.stream().map(RegionConfig.Area::getLabel).toArray(String[]::new);
        int selected = 0;
        for (int i = 0; i < areas.size(); i++) {
            if (areas.get(i).getCode().equals(current)) selected = i;
        }
        return new Options(labels, selected, index -> {
            String code = areas.get(index).getCode();
            if (!code.equals(current)) choose.accept(code);
        });
    }

    private static void show(View anchor, String[] labels, int selected, IntConsumer choose, int sidePaddingDp) {
        Context context = anchor.getContext();
        float density = context.getResources().getDisplayMetrics().density;
        int inset = Math.round(8 * density);
        int sidePadding = Math.round(sidePaddingDp * density);
        int gap = Math.round(4 * density);
        int shadow = Math.round(12 * density);
        Rect safe = new Rect();
        anchor.getWindowVisibleDisplayFrame(safe);
        int[] origin = new int[2];
        anchor.getLocationOnScreen(origin);
        int above = origin[1] - safe.top - gap - shadow;
        int below = safe.bottom - origin[1] - anchor.getHeight() - gap - shadow;
        boolean dark = (context.getResources().getConfiguration().uiMode
                & android.content.res.Configuration.UI_MODE_NIGHT_MASK) == android.content.res.Configuration.UI_MODE_NIGHT_YES;
        int surface = MaterialColors.getColor(anchor, dark ? com.google.android.material.R.attr.colorSurfaceContainerHighest
                : com.google.android.material.R.attr.colorSurfaceContainerLow);
        int ink = MaterialColors.getColor(anchor, com.google.android.material.R.attr.colorOnSurface);
        int primary = MaterialColors.getColor(anchor, androidx.appcompat.R.attr.colorPrimary);
        int highlight = MaterialColors.layer(surface, primary, dark ? .17f : .10f);
        Typeface font = context.getResources().getFont(R.font.google_sans_flex_rounded);

        ListView list = new ListView(context);
        list.setDivider(null);
        list.setChoiceMode(ListView.CHOICE_MODE_SINGLE);
        list.setVerticalScrollBarEnabled(false);
        list.setSelector(new ColorDrawable(Color.TRANSPARENT));
        list.setPadding(inset, inset, inset, inset);
        list.setClipToPadding(false);
        BaseAdapter items = new BaseAdapter() {
            @Override public int getCount() { return labels.length; }
            @Override public String getItem(int position) { return labels[position]; }
            @Override public long getItemId(int position) { return position; }

            @Override public View getView(int position, View recycled, ViewGroup parent) {
                CheckedTextView item = (CheckedTextView) recycled;
                if (item == null) {
                    item = new CheckedTextView(context);
                    item.setLayoutParams(new AbsListView.LayoutParams(
                            ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
                    item.setGravity(Gravity.CENTER_VERTICAL | Gravity.START);
                    item.setPaddingRelative(sidePadding, inset, sidePadding, inset);
                    item.setMinHeight(Math.round(48 * density));
                    item.setTextSize(16);
                    item.setTextColor(ink);
                    item.setTypeface(font);
                    item.setCompoundDrawablePadding(inset);
                    item.setCheckMarkDrawable(null);
                    float radius = 12 * density;
                    StateListDrawable fill = new StateListDrawable();
                    fill.addState(new int[]{android.R.attr.state_selected}, round(MaterialColors.layer(surface, ink, .12f), radius));
                    fill.addState(new int[]{android.R.attr.state_checked}, round(highlight, radius));
                    fill.addState(new int[0], new ColorDrawable(Color.TRANSPARENT));
                    item.setBackground(new RippleDrawable(ColorStateList.valueOf(ColorUtils.setAlphaComponent(ink, 31)),
                            fill, round(Color.WHITE, radius)));
                }
                boolean current = position == selected;
                item.setText(getItem(position));
                Drawable check = current ? AppCompatResources.getDrawable(context, R.drawable.ic_settings_check).mutate() : null;
                if (check != null) {
                    check.setTint(ink);
                    int size = Math.round(24 * density);
                    check.setBounds(0, 0, size, size);
                }
                item.setCompoundDrawablesRelative(check, null, null, null);
                item.setChecked(current);
                return item;
            }
        };
        list.setAdapter(items);
        list.setItemChecked(selected, true);
        int free = View.MeasureSpec.makeMeasureSpec(0, View.MeasureSpec.UNSPECIFIED);
        CheckedTextView sample = (CheckedTextView) items.getView(selected, null, list);
        // Budget for the check mark on every label, including after a selection change.
        int widest = 0;
        for (String label : labels) {
            widest = Math.max(widest, (int) Math.ceil(Layout.getDesiredWidth(label, sample.getPaint())));
        }
        widest += sample.getCompoundPaddingLeft() + sample.getCompoundPaddingRight();
        int maxWidth = Math.min(safe.width() - 2 * shadow, Math.round(320 * density));
        int width = Math.max(1, Math.min(maxWidth, Math.max(Math.round(112 * density), widest + 2 * inset)));
        int contents = 2 * inset;
        int available = Math.max(above, below);
        // Keep long country lists bounded, but give small menus room for wrapped labels.
        int cap = labels.length <= 7 ? available : Math.min(Math.round(352 * density), available);
        int rowWidth = View.MeasureSpec.makeMeasureSpec(Math.max(1, width - 2 * inset), View.MeasureSpec.EXACTLY);
        for (int i = 0; i < labels.length && contents <= cap; i++) {
            View row = items.getView(i, sample, list);
            row.forceLayout();
            row.measure(rowWidth, free);
            contents += row.getMeasuredHeight();
        }
        int height = Math.max(1, Math.min(contents, cap));
        boolean opensBelow = height <= below;
        FrameLayout card = new FrameLayout(context);
        card.setBackground(round(surface, 16 * density));
        card.setElevation(4 * density);
        card.setClipToOutline(true);
        card.addView(list);
        // The window includes space around the surface for its shadow, even mid-reveal.
        FrameLayout frame = new FrameLayout(context);
        frame.setPadding(shadow, shadow, shadow, shadow);
        frame.setClipToPadding(false);
        frame.setClipChildren(false);
        frame.addView(card);
        int windowWidth = width + 2 * shadow;
        PopupWindow popup = new PopupWindow(frame, windowWidth, height + 2 * shadow, true);
        popup.setBackgroundDrawable(new ColorDrawable(Color.TRANSPARENT));
        popup.setElevation(0);
        popup.setAnimationStyle(0);
        popup.setEnterTransition(null);
        popup.setExitTransition(new Fade(Fade.OUT).setDuration(120));
        popup.setOutsideTouchable(true);
        popup.setInputMethodMode(PopupWindow.INPUT_METHOD_NOT_NEEDED);
        popup.setOverlapAnchor(false);
        list.setOnItemClickListener((parent, item, index, id) -> {
            popup.dismiss();
            choose.accept(index);
        });
        frame.setOnClickListener(v -> popup.dismiss());
        frame.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
        boolean rtl = anchor.getLayoutDirection() == View.LAYOUT_DIRECTION_RTL;
        int start = rtl ? origin[0] + anchor.getWidth() - width : origin[0];
        int left = Math.max(safe.left, Math.min(start - shadow, safe.right - windowWidth));
        int alignedLeft = rtl ? origin[0] + anchor.getWidth() - windowWidth : origin[0];
        int offset = (opensBelow ? gap : -anchor.getHeight() - gap - height) - shadow;
        anchor.setPressed(false);
        anchor.jumpDrawablesToCurrentState();
        popup.showAsDropDown(anchor, left - alignedLeft, offset, Gravity.START);
        if (contents > height) {
            list.setSelectionFromTop(selected, Math.max(0, (height - Math.round(48 * density)) / 2 - inset));
        } else {
            list.setOverScrollMode(View.OVER_SCROLL_NEVER);
        }
        if (ValueAnimator.areAnimatorsEnabled()) reveal(card, list, opensBelow, density);
    }

    private static void reveal(FrameLayout card, ListView items, boolean down, float density) {
        ValueAnimator opening = ValueAnimator.ofFloat(0f, 1f);
        opening.setDuration(220);
        opening.setInterpolator(new android.view.animation.LinearInterpolator());
        PathInterpolator easing = new PathInterpolator(.05f, .7f, .1f, 1f);
        card.setOutlineProvider(new ViewOutlineProvider() {
            @Override public void getOutline(View v, Outline outline) {
                float progress = easing.getInterpolation(opening.getAnimatedFraction());
                int from = Math.min(v.getHeight(), Math.round(24 * density));
                int visible = Math.round(from + (v.getHeight() - from) * progress);
                int top = down ? 0 : v.getHeight() - visible;
                outline.setRoundRect(0, top, v.getWidth(), top + visible, 16 * density);
            }
        });
        opening.addUpdateListener(step -> {
            float ms = step.getAnimatedFraction() * 220;
            card.setAlpha(Math.min(1f, ms / 105));
            items.setAlpha(Math.max(0f, Math.min(1f, (ms - 60) / 130)));
            card.invalidateOutline();
        });
        opening.start();
    }

    private static GradientDrawable round(int color, float radius) {
        GradientDrawable shape = new GradientDrawable();
        shape.setColor(color);
        shape.setCornerRadius(radius);
        return shape;
    }
}
