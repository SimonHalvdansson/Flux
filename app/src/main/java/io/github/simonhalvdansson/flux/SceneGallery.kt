package io.github.simonhalvdansson.flux

import io.github.simonhalvdansson.diorama.*
import android.Manifest
import android.content.pm.PackageManager
import android.widget.Toast
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.animateDpAsState
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.pager.HorizontalPager
import androidx.compose.foundation.pager.rememberPagerState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.text.BasicText
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.rememberScrollState
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ColorFilter
import androidx.compose.ui.layout.layout
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalResources
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.collapse
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.expand
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.selected
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import dev.chrisbanes.haze.hazeSource
import io.github.simonhalvdansson.diorama.AppearancePreferences.Scene
import java.text.Collator
import kotlin.math.roundToInt
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.collectLatest
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

private val groups = Scene.entries.filter { !it.isCity || it.group == SceneGroup.Cities }.groupBy { it.group }
private val collections = SceneGroup.entries.filter { it in groups }

@Composable
internal fun SceneGallery(
    initial: Int,
    light: SceneLight?,
    tilt: SceneTilt,
    night: Boolean,
    change: (Int) -> Unit,
    cancel: () -> Unit,
    preview: @Composable (Scene) -> Unit = {},
    select: (Scene, SceneFraming) -> Unit,
) {
    val start = Scene.entries.getOrNull(initial)?.takeIf { it.group in groups } ?: Scene.ALPINE
    var group by rememberSaveable { mutableStateOf(start.group) }
    // Keep a stable pager for each collection, including during a crossfade.
    val pagers = collections.associateWith { collection ->
        val items = groups.getValue(collection)
        rememberPagerState(items.indexOf(start).coerceAtLeast(0)) { items.size }
    }
    val choices = groups.getValue(group)
    val pager = pagers.getValue(group)
    val haze = LocalScene.current
    val index = pager.currentPage
    val scene = choices[index]
    val store = SceneStore.of(LocalContext.current)
    // The state of the pack arrives through the store, whatever the user answers.
    val consent = rememberLauncherForActivityResult(ActivityResultContracts.StartIntentSenderForResult()) {}
    val prefs = LocalSettings.current
    val app = LocalContext.current.applicationContext
    val centers by produceState(emptyList<CityCenter>(), app) {
        value = withContext(Dispatchers.IO) {
            app.assets.open("globe/scene-cities.csv").bufferedReader().useLines(::cityCenters)
        }
    }
    // Seed the hidden pager once. Never move it under the user's finger or
    // overwrite a restored city, even if the pack list arrives late.
    var visitedCities by rememberSaveable { mutableStateOf(start.isCity) }
    LaunchedEffect(centers, visitedCities) {
        if (!visitedCities && centers.isNotEmpty()) {
            val area = PriceRepository.getSelectedArea(prefs, PriceRepository.getSelectedCountryCode(app, prefs))
            val local = centers.firstOrNull { it.area == area } ?: return@LaunchedEffect
            pagers.getValue(SceneGroup.Cities).requestScrollToPage(groups.getValue(SceneGroup.Cities).indexOf(local.scene))
        }
    }
    val saved = remember(prefs, scene) { AppearancePreferences.framing(prefs, scene) }
    var editing by rememberSaveable { mutableStateOf(false) }
    val draft = rememberSaveable(saver = FramingDraft.saver) { FramingDraft(SceneFraming.Standard) }
    val progress by predictiveExpansion(editing, .92f) { editing = false }
    val framing = editing || progress > 0f
    val onChange by rememberUpdatedState(change)
    LaunchedEffect(pager) {
        snapshotFlow { pager.settledPage }.collect {
            onChange(choices[it].ordinal)
            store.ask(choices[it])
        }
    }
    val paper = if (night) Color(0xff111627) else Color(0xffe5e9f1)
    BoxWithConstraints(Modifier.fillMaxSize().background(paper)) {
        val layout = DashboardLayout(maxWidth, maxHeight, LocalDensity.current.fontScale)
        val wide = layout.wide
        val context = LocalContext.current.applicationContext
        val exposure = light?.nearest
        val stills = remember(context, exposure, wide) {
            exposure?.let { GalleryStills(context, it, wide) }
        }
        LaunchedEffect(stills, group) {
            for ((collection, other) in pagers) {
                if (collection != group) stills?.load(groups.getValue(collection)[other.settledPage])
            }
        }
        // A tap on a distant dot can skip past the pager's adjacent pages.
        LaunchedEffect(stills, pager) {
            if (stills != null) {
                snapshotFlow { pager.targetPage }.collectLatest { stills.load(choices[it]) }
            }
        }
        AnimatedContent(
            targetState = group,
            modifier = Modifier.fillMaxSize().hazeSource(haze),
            transitionSpec = { fadeIn(tween(240)) togetherWith fadeOut(tween(90, delayMillis = 165)) },
            label = "Scene collection",
        ) { collection ->
            val scenes = groups.getValue(collection)
            val pages = pagers.getValue(collection)
            HorizontalPager(
                pages,
                Modifier.fillMaxSize(),
                beyondViewportPageCount = 1,
                key = { scenes[it].name },
                userScrollEnabled = collection == group && !framing,
            ) { i ->
                Box(Modifier.fillMaxSize().clipToBounds().background(paper)) {
                    if (light != null) {
                        // Only the settled page owns an active EGL thread.
                        key(wide) {
                            val item = scenes[i]
                            val frame = remember(prefs, item) { AppearancePreferences.framing(prefs, item) }
                            DashboardScene(
                                item, light, layout, tilt,
                                framing = {
                                    if (framing && item == scene) frame.towards(draft.visible, progress) else frame
                                },
                                live = collection == group && pages.settledPage == i,
                                skyAlpha = progress,
                                gallery = stills,
                            )
                        }
                    }
                }
            }
        }
        if (progress < 1f) {
            GalleryControls(
                Modifier.fillMaxSize().graphicsLayer {
                    alpha = (1f - 2.3f * progress).coerceIn(0f, 1f)
                    scaleX = 1f - .055f * progress
                    scaleY = scaleX
                }.then(if (framing) Modifier.clearAndSetSemantics {} else Modifier),
                group, {
                    if (it == SceneGroup.Cities) visitedCities = true
                    group = it
                }, pager, store, centers, { store.confirm(scene, consent) }, cancel,
                frame = {
                    draft.moveTo(saved)
                    editing = true
                },
                apply = { select(scene, saved) },
            )
        }
        if (framing) {
            SceneFrameEditor(
                scene, layout, draft,
                cancel = { editing = false },
                apply = { if (editing) select(scene, draft.target) },
                progress = progress,
                dashboard = { preview(scene) },
            )
        }
    }
}

@Composable
private fun GalleryControls(
    modifier: Modifier,
    group: SceneGroup,
    choose: (SceneGroup) -> Unit,
    pager: androidx.compose.foundation.pager.PagerState,
    store: SceneStore,
    centers: List<CityCenter>,
    allow: () -> Unit,
    cancel: () -> Unit,
    frame: () -> Unit,
    apply: () -> Unit,
) {
    val choices = groups.getValue(group)
    val index = pager.currentPage
    val scope = rememberCoroutineScope()
    var browsing by rememberSaveable { mutableStateOf(false) }
    val expansion by predictiveExpansion(browsing, .93f) { browsing = false }
    val reveal = expansion.coerceIn(0f, 1f)
    val scene = choices[index]
    // The panel belongs to the scene it was opened for. Hold that one while it leaves.
    var errand by rememberSaveable(scene) { mutableStateOf<Errand?>(null) }
    val asking = errand != null
    val subject = remember { arrayOf(scene) }
    if (asking) subject[0] = scene
    val offer by predictiveExpansion(asking, .93f) { errand = null }
    // The download panel takes the place of the title and the buttons.
    val yielding = Modifier.graphicsLayer { alpha = (1f - 1.8f * offer).coerceIn(0f, 1f) }
        .then(if (asking) Modifier.clearAndSetSemantics {} else Modifier)
    val haze = LocalScene.current
    val tint = Color(0x9b0d172b)
    val font = remember { FontFamily(Font(R.font.google_sans_flex_rounded)) }
    Box(modifier) {
        @Composable
        fun action(icon: Int, text: Int, run: () -> Unit) {
            Box(Modifier.size(48.dp), contentAlignment = Alignment.Center) {
                GlassPane(haze, tint, Modifier.matchParentSize(), 24.dp, 7.dp)
                Image(
                    painterResource(icon),
                    stringResource(text),
                    Modifier.fillMaxSize()
                        .clip(CircleShape)
                        .clickable(role = Role.Button, onClick = run)
                        .padding(12.dp),
                    colorFilter = ColorFilter.tint(Color.White),
                )
            }
        }
        Spacer(
            Modifier.fillMaxWidth()
                .background(Brush.verticalGradient(listOf(Color(0x9909162c), Color.Transparent)))
                .statusBarsPadding().height(128.dp)
        )
        val controls = Modifier.fillMaxSize().windowInsetsPadding(WindowInsets.safeDrawing).padding(16.dp)
        val selectorWidth = 280.dp
        fun BoxWithConstraintsScope.sideBySide() = maxHeight < 458.dp && maxWidth >= selectorWidth + 208.dp
        BoxWithConstraints(controls) {
            // A side navigation bar can take a full button's width in landscape.
            val scale = LocalDensity.current.fontScale.coerceAtLeast(1f)
            val sideBySide = sideBySide()
            val actionSpace = if (sideBySide) maxWidth - selectorWidth - 12.dp else maxWidth
            val iconOnly = actionSpace < 160.dp + 130.dp * scale || scale > 1.25f
            val checkOnly = actionSpace < 140.dp + 80.dp * scale
            FlowRow(
                // Out of reach for a screen reader as well while the download panel is open.
                Modifier.align(Alignment.TopStart).fillMaxWidth()
                    .then(if (asking) Modifier.clearAndSetSemantics {} else Modifier),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(12.dp),
                ) {
                    action(R.drawable.ic_settings_back, R.string.settings_back, cancel)
                    Ink(stringResource(R.string.scene_title), 22, 740, color = Color.White)
                }
                Box(Modifier.width(240.dp * scale)) {
                    GlassPane(haze, tint, Modifier.matchParentSize(), 24.dp, 7.dp, smoothEdge = true)
                    Row(Modifier.fillMaxWidth().padding(horizontal = 4.dp)
                        .then(if (collections.size > 3) Modifier.horizontalScroll(rememberScrollState()) else Modifier)) {
                        collections.forEach { collection ->
                            val active = group == collection
                            val fill by animateColorAsState(
                                if (active) Color(0xffd5f6ff) else Color.Transparent, tween(180)
                            )
                            val ink by animateColorAsState(
                                if (active) Color(0xff12344a) else Color.White, tween(180)
                            )
                            Box(
                                (if (collections.size > 3) Modifier.widthIn(min = 72.dp) else Modifier.weight(1f))
                                    .heightIn(min = 48.dp).pressTab(active) { choose(collection) }
                                    .padding(vertical = 5.dp)
                                    .background(fill, CircleShape)
                                    .padding(horizontal = 4.dp, vertical = 8.dp),
                                contentAlignment = Alignment.Center,
                            ) {
                                Ink(stringResource(collection.title), 14, 710, color = ink)
                            }
                        }
                    }
                }
            }
            CompositionLocalProvider(
                androidx.compose.material3.LocalContentColor provides Color.White,
            ) {
                AnimatedContent(
                    store.delivery(scene),
                    Modifier.align(if (sideBySide) Alignment.BottomEnd else Alignment.BottomCenter)
                        .widthIn(max = actionSpace).then(yielding),
                    contentAlignment = Alignment.Center,
                    contentKey = { it == Delivery.Here },
                    transitionSpec = { fadeIn(tween(170, 60)) togetherWith fadeOut(tween(110)) },
                    label = "Scene actions",
                ) { delivery -> Row(
                    horizontalArrangement = Arrangement.spacedBy(10.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    if (delivery != Delivery.Here) return@Row
                    if (store.removable(scene)) {
                        Lens(
                            Modifier.testTag("remove-scene"),
                            radius = 26.dp, tint = tint, small = true,
                            click = { if (!pager.isScrollInProgress) errand = Errand.Removal },
                        ) {
                            Box(Modifier.size(52.dp), contentAlignment = Alignment.Center) {
                                Glyph(R.drawable.ic_delete, R.string.scene_remove, 20)
                            }
                        }
                    }
                    Lens(
                        Modifier.testTag("frame-scene"),
                        radius = 26.dp, tint = tint, small = true,
                        click = {
                            if (!pager.isScrollInProgress) frame()
                        },
                    ) {
                        Row(
                            Modifier.height(52.dp).padding(horizontal = 17.dp),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(8.dp),
                        ) {
                            Glyph(R.drawable.ic_scene_frame, if (iconOnly) R.string.scene_frame else null, 20)
                            if (!iconOnly) Ink(stringResource(R.string.scene_frame), 16, 710)
                        }
                    }
                    Lens(
                        Modifier.testTag("use-scene"),
                        radius = 26.dp, tint = tint, small = true,
                        click = { if (!pager.isScrollInProgress) apply() },
                    ) {
                        Row(
                            Modifier.height(52.dp).padding(horizontal = 22.dp),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(8.dp),
                        ) {
                            Glyph(R.drawable.ic_settings_check, if (checkOnly) R.string.scene_select else null, 20)
                            if (!checkOnly) Ink(stringResource(R.string.scene_select), 16, 710, lines = 1)
                        }
                    }
                } }
            }
        }
        if (browsing || reveal > 0f) {
            Spacer(
                Modifier.matchParentSize().background(Color.Black.copy(.18f * reveal))
                    .clearAndSetSemantics {}
                    .clickable(interactionSource = null, indication = null) { browsing = false }
            )
        }
        BoxWithConstraints(controls) {
            val sideBySide = sideBySide()
            val bottom = if (sideBySide) 0.dp else 62.dp
            val indexHeight = (maxHeight - bottom - 128.dp).coerceIn(56.dp, 364.dp)
            Box(
                Modifier.align(if (sideBySide) Alignment.BottomStart else Alignment.BottomCenter)
                    .padding(bottom = bottom)
                    .widthIn(max = selectorWidth).then(yielding).testTag("scene-pages")
            ) {
                GlassPane(
                    haze, tint.copy(alpha = tint.alpha + .18f * reveal), Modifier.matchParentSize(),
                    radius = 36.dp - 6.dp * reveal, blur = 14.dp + 18.dp * reveal,
                )
                Column(
                    Modifier.padding(horizontal = 12.dp, vertical = 10.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                ) {
                    if (browsing || reveal > 0f) {
                        CityIndex(
                            choices, store, centers, index, reveal, indexHeight, browsing,
                        ) { page ->
                            browsing = false
                            scope.launch { pager.animateScrollToPage(page) }
                        }
                    }
                    val showIndex = group == SceneGroup.Cities
                    val heading = if (showIndex) {
                        Modifier.fillMaxWidth().heightIn(min = 48.dp).testTag("browse-cities")
                            .clip(CircleShape)
                            .semantics {
                                if (browsing) collapse { browsing = false; true }
                                else expand { browsing = true; true }
                            }
                            .clickable(role = Role.Button) { browsing = !browsing }
                            .padding(horizontal = 6.dp)
                    } else Modifier.heightIn(min = 48.dp)
                    Row(
                        heading,
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(10.dp, Alignment.CenterHorizontally),
                    ) {
                        val name = @Composable { modifier: Modifier ->
                            BasicText(
                                stringResource(choices[index].title), modifier,
                                style = TextStyle(color = Color.White, fontFamily = font,
                                    fontSize = 19.sp, fontWeight = FontWeight.Bold, textAlign = TextAlign.Center),
                            )
                        }
                        val count = @Composable {
                            BasicText(
                                stringResource(R.string.scene_index, index + 1, choices.size),
                                style = TextStyle(color = Color(0xffe0ecff), fontFamily = font, fontSize = 14.sp),
                            )
                        }
                        // At large font sizes the name needs the full width.
                        if (LocalDensity.current.fontScale > 1.25f) {
                            Column(Modifier.weight(1f, fill = false), horizontalAlignment = Alignment.CenterHorizontally) {
                                name(Modifier)
                                count()
                            }
                        } else {
                            name(Modifier.weight(1f, fill = false))
                            count()
                        }
                        if (showIndex) {
                            Image(
                                painterResource(R.drawable.ic_chevron_down_24), null,
                                Modifier.size(20.dp).graphicsLayer { rotationZ = 180f * (1f - reveal) },
                                colorFilter = ColorFilter.tint(Color.White),
                            )
                        }
                    }
                    PageDots(choices, index) { i ->
                        browsing = false
                        scope.launch { pager.animateScrollToPage(i) }
                    }
                }
            }
        }
        if (asking || offer > 0f) {
            Spacer(
                Modifier.matchParentSize().background(Color.Black.copy(.26f * offer.coerceIn(0f, 1f)))
                    .clearAndSetSemantics {}
                    .clickable(interactionSource = null, indication = null) { errand = null }
            )
        }
        // The collapsed label and the open panel share the same composition,
        // including the last frame of a predictive-back cancellation.
        val modal = asking || offer > 0f
        if (modal || (reveal < 1f && !store.has(scene))) {
            BoxWithConstraints(controls) {
                val split = sideBySide()
                val room = if (split) maxWidth - selectorWidth - 12.dp else maxWidth
                val scale = LocalDensity.current.fontScale.coerceAtLeast(1f)
                val compact = room < 140.dp + 80.dp * scale
                DeliveryPanel(
                    if (modal) subject[0] else scene, store, errand, offer, allow, { errand = null },
                    room, compact, {
                        if (!pager.isScrollInProgress && !browsing) errand = Errand.Download
                    },
                    Modifier.align(if (split) Alignment.BottomEnd else Alignment.BottomCenter)
                        .widthIn(max = 372.dp)
                        .graphicsLayer { alpha = 1f - reveal }
                        .then(if (browsing) Modifier.clearAndSetSemantics {} else Modifier),
                )
            }
        }
    }
}

// The city strip follows the pager. Only the visible neighbourhood consumes
// space, so adding a city never shrinks the other tap targets.
@Composable
private fun PageDots(choices: List<Scene>, index: Int, select: (Int) -> Unit) {
    BoxWithConstraints(Modifier.fillMaxWidth()) {
        val visible = if (choices.first().isCity) minOf(7, choices.size) else choices.size
        val first = (index - visible / 2).coerceIn(0, choices.size - visible)
        val dots = rememberLazyListState(first)
        LaunchedEffect(choices, first) { dots.animateScrollToItem(first) }
        val slot = maxWidth / visible
        LazyRow(Modifier.fillMaxWidth(), state = dots, userScrollEnabled = choices.size > visible) {
            items(choices.size, key = { choices[it] }) { i ->
                val active = i == index
                val label = stringResource(choices[i].title)
                val width by animateDpAsState(if (active) 19.dp else 6.dp)
                Spacer(
                    Modifier.width(slot).height(32.dp).clip(CircleShape)
                        .semantics {
                            contentDescription = label
                            selected = active
                        }
                        .clickable(role = Role.Tab) { select(i) }
                        .drawBehind {
                            val w = width.toPx().coerceIn(0f, (size.width - 2.dp.toPx()).coerceAtLeast(0f))
                            val h = 6.dp.toPx()
                            drawRoundRect(
                                if (active) Color.White else Color.White.copy(.44f),
                                Offset((size.width - w) / 2, (size.height - h) / 2),
                                Size(w, h),
                                CornerRadius(h / 2),
                            )
                        }
                )
            }
        }
    }
}

private class IndexRow(val pages: List<Int>, val title: Int? = null)

@Composable
private fun CityIndex(
    choices: List<Scene>,
    store: SceneStore,
    centers: List<CityCenter>,
    current: Int,
    reveal: Float,
    available: Dp,
    open: Boolean,
    select: (Int) -> Unit,
) {
    val context = LocalContext.current
    var locating by remember { mutableStateOf(false) }
    val permission = Manifest.permission.ACCESS_COARSE_LOCATION
    val request = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        if (granted) locating = true
        else Toast.makeText(context, R.string.scene_location_denied, Toast.LENGTH_SHORT).show()
    }
    val choose by rememberUpdatedState(select)
    LaunchedEffect(open, locating, centers) {
        if (open && locating && centers.isNotEmpty()) {
            val nearby = context.nearbyScene(centers)
            locating = false
            if (nearby == null) Toast.makeText(context, R.string.scene_location_missing, Toast.LENGTH_SHORT).show()
            else choose(choices.indexOf(nearby))
        }
    }
    val locate = @Composable {
        Box(
            Modifier.fillMaxWidth().heightIn(min = 48.dp).testTag("nearby-city")
                .clip(CircleShape).background(Color.White.copy(.12f))
                .clickable(enabled = open && !locating, role = Role.Button) {
                    if (context.checkSelfPermission(permission) == PackageManager.PERMISSION_GRANTED) locating = true
                    else request.launch(permission)
                }.padding(8.dp),
            contentAlignment = Alignment.Center,
        ) {
            Ink(stringResource(if (locating) R.string.scene_locating else R.string.scene_nearby),
                15, 680, color = Color.White, align = TextAlign.Center)
        }
    }
    val locale = LocalConfiguration.current.locales[0]
    val resources = LocalResources.current
    val columns = if (LocalDensity.current.fontScale > 1.15f) 1 else 2
    val here = choices.map(store::has)
    // The cities on the phone come first. Everything else needs a download.
    val rows = remember(choices, locale, resources, columns, here) {
        val order = Collator.getInstance(locale)
        val (mine, others) = choices.indices.sortedWith { a, b ->
            order.compare(resources.getString(choices[a].title), resources.getString(choices[b].title))
        }.partition { here[it] }
        fun section(title: Int, pages: List<Int>) =
            if (pages.isEmpty()) emptyList()
            else listOf(IndexRow(emptyList(), title)) + pages.chunked(columns).map { IndexRow(it) }
        if (others.isEmpty()) mine.chunked(columns).map { IndexRow(it) }
        else section(R.string.scene_index_here, mine) +
            section(if (store.direct) R.string.scene_index_github else R.string.scene_index_play, others)
    }
    val selectedRow = rows.indexOfFirst { current in it.pages }
    val compact = available < 150.dp || LocalDensity.current.fontScale > 1.6f
    val list = rememberLazyListState((selectedRow - if (compact) 0 else 1).coerceAtLeast(0))
    // Measure the list at its open height throughout the gesture. Reveal it
    // upwards from the title so the rows never reflow under the finger.
    Column(
        Modifier.fillMaxWidth()
            .clipToBounds()
            .layout { measurable, constraints ->
                val content = measurable.measure(constraints)
                val visible = (content.height * reveal).roundToInt()
                layout(content.width, visible) { content.place(0, visible - content.height) }
            }
            .heightIn(max = available)
            .graphicsLayer { alpha = ((reveal - .28f) / .72f).coerceIn(0f, 1f) },
    ) {
        if (!compact) locate()
        LazyColumn(
            Modifier.fillMaxWidth().testTag("city-index").fadeListEdges(list),
            state = list, contentPadding = PaddingValues(vertical = 8.dp),
        ) {
            if (compact) item("nearby", contentType = "action") { locate() }
            items(rows.size, key = { rows[it].title ?: choices[rows[it].pages.first()].folder },
                contentType = { if (rows[it].title == null) "cities" else "section" }) { i ->
                rows[i].title?.let {
                    Ink(
                        stringResource(it), 13, 680,
                        Modifier.padding(start = 8.dp, top = if (i == 0) 2.dp else 12.dp, bottom = 4.dp).semantics { heading() },
                        Color(0xffb9cdec),
                    )
                    return@items
                }
                val pages = rows[i].pages
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                    pages.forEach { page ->
                        val scene = choices[page]
                        val active = page == current
                        Box(
                            Modifier.weight(1f).heightIn(min = 48.dp)
                                .testTag("browse-" + scene.folder)
                                .pressTab(active) { select(page) }
                                .padding(vertical = 3.dp)
                                .background(if (active) Color(0xffd5f6ff) else Color.Transparent, CircleShape)
                                .padding(horizontal = 6.dp, vertical = 9.dp),
                            contentAlignment = Alignment.Center,
                        ) {
                            val name = stringResource(scene.title)
                            // A word that doesn't fit half the width would break in the middle.
                            val long = columns > 1 && name.split(' ').maxOf { it.length } > 13
                            Ink(name, if (long) 13 else 15, if (active) 730 else 580,
                                color = if (active) Color(0xff12344a) else Color.White, align = TextAlign.Center)
                        }
                    }
                    if (pages.size < columns) Spacer(Modifier.weight(1f))
                }
            }
        }
    }
}
