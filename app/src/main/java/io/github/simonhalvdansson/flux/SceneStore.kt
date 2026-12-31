package io.github.simonhalvdansson.flux

import android.content.Context
import android.net.ConnectivityManager
import android.util.Log
import androidx.activity.result.ActivityResultLauncher
import androidx.activity.result.IntentSenderRequest
import androidx.compose.runtime.MutableState
import androidx.compose.runtime.mutableStateOf
import androidx.core.content.edit
import com.google.android.gms.tasks.Task
import com.google.android.play.core.assetpacks.AssetPackException
import com.google.android.play.core.assetpacks.AssetPackManager
import com.google.android.play.core.assetpacks.AssetPackManagerFactory
import com.google.android.play.core.assetpacks.AssetPackState
import com.google.android.play.core.assetpacks.AssetPackStates
import com.google.android.play.core.assetpacks.model.AssetPackErrorCode
import com.google.android.play.core.assetpacks.model.AssetPackStatus
import io.github.simonhalvdansson.flux.AppearancePreferences.Scene
import java.io.File
import java.io.IOException
import java.io.InputStream
import java.util.concurrent.ConcurrentHashMap

/** Where a scene is right now. */
internal sealed interface Delivery {
    /** The size of the download, zero while it isn't known. */
    val bytes: Long get() = 0

    /** On the phone, as part of the app or in a downloaded pack. */
    data object Here : Delivery

    /** Google Play has it. [problem] is what stopped the last attempt. */
    data class Offered(override val bytes: Long = 0, val problem: Int? = null) : Delivery

    /** On its way. [held] means that Play waits for Wi-Fi or for the user's consent. */
    data class Coming(val done: Long, override val bytes: Long, val held: Boolean = false) : Delivery {
        val share get() = if (bytes > 0) (done.toFloat() / bytes).coerceIn(0f, 1f) else 0f
    }
}

/** The packs of assets/scene_packs.txt with the folders of their scenes. */
internal fun scenePacks(lines: Sequence<String>): Map<String, List<String>> =
    lines.map { it.trim() }.filter { it.isNotEmpty() && !it.startsWith('#') }
        .map { it.split(Regex("\\s+")) }
        .associate { it.first() to it.drop(1) }

/** Play's code for a phone without the official Play Store. The library uses it, but gives it no public name. */
internal const val NO_PLAY_STORE = -11

/** The message for a code of [AssetPackErrorCode]. */
internal fun deliveryProblem(code: Int) = when (code) {
    AssetPackErrorCode.NETWORK_ERROR -> R.string.scene_problem_network
    AssetPackErrorCode.INSUFFICIENT_STORAGE -> R.string.scene_problem_space
    AssetPackErrorCode.APP_UNAVAILABLE, AssetPackErrorCode.PACK_UNAVAILABLE, AssetPackErrorCode.INVALID_REQUEST,
    AssetPackErrorCode.API_NOT_AVAILABLE, AssetPackErrorCode.APP_NOT_OWNED,
    AssetPackErrorCode.UNRECOGNIZED_INSTALLATION, NO_PLAY_STORE -> R.string.scene_problem_store
    else -> R.string.scene_problem_other
}

/**
 * Finds a scene's files in the app or in a pack from Google Play, and fetches packs on request.
 *
 * The renderer threads read files through the same instance that the gallery watches, so a pack that has
 * just arrived or been removed is seen by both at once.
 */
internal class SceneStore private constructor(private val context: Context) {
    private val packs = context.assets.open("scene_packs.txt").bufferedReader().useLines(::scenePacks)
    private val packOf = packs.flatMap { (pack, scenes) -> scenes.map { it to pack } }.toMap()
    private val scenes = Scene.entries.associateBy { it.folder }
    private val folders = ConcurrentHashMap<String, File>()
    private val cells = ConcurrentHashMap<String, MutableState<Delivery>>()
    private val prefs get() = PriceRepository.getPreferences(context)
    private val play: AssetPackManager by lazy {
        AssetPackManagerFactory.getInstance(context).also { it.registerListener(::update) }
    }

    fun open(path: String): InputStream {
        val pack = packOf[path.removePrefix("hillside/").substringBefore('/')]
        val folder = pack?.let(::folder) ?: return context.assets.open(path)
        return File(folder, path).inputStream().buffered()
    }

    // Play may move a pack when it updates the app, so a path is only remembered within one process.
    private fun folder(pack: String): File? = folders[pack]
        ?: play.getPackLocation(pack)?.assetsPath()?.let(::File)?.also { folders[pack] = it }

    // A debug APK can carry packs itself, see app/build.gradle.
    private fun inApp(pack: String) = try {
        context.assets.open("hillside/${packs.getValue(pack).first()}/villa.mesh").close()
        true
    } catch (_: IOException) {
        false
    }

    private fun cell(pack: String) = cells.getOrPut(pack) {
        mutableStateOf(if (inApp(pack) || folder(pack) != null) Delivery.Here else Delivery.Offered())
    }

    /** Observable in a composition. */
    fun delivery(scene: Scene): Delivery = packOf[scene.folder]?.let { cell(it).value } ?: Delivery.Here

    fun has(scene: Scene) = delivery(scene) == Delivery.Here

    /** The other scenes that arrive and leave together with this one. */
    fun companions(scene: Scene): List<Scene> =
        packs[packOf[scene.folder]].orEmpty().mapNotNull(scenes::get).filter { it != scene }

    /** Downloaded, and none of the pack's scenes is on the dashboard. */
    fun removable(scene: Scene): Boolean {
        val pack = packOf[scene.folder] ?: return false
        return cell(pack).value == Delivery.Here && folders.containsKey(pack) &&
            AppearancePreferences.scene(prefs).folder !in packs.getValue(pack)
    }

    /** Bytes of a downloaded pack on the phone. */
    fun size(scene: Scene): Long {
        val pack = packOf[scene.folder] ?: return 0
        return folders[pack]?.walk()?.filter { it.isFile }?.sumOf { it.length() } ?: 0
    }

    private fun update(pack: AssetPackState) {
        if (pack.name() !in packs) return
        val cell = cell(pack.name())
        // Play leaves the size out of some answers, for instance after an error.
        val bytes = pack.totalBytesToDownload().takeIf { it > 0 } ?: cell.value.bytes
        cell.value = when (pack.status()) {
            AssetPackStatus.PENDING, AssetPackStatus.DOWNLOADING -> Delivery.Coming(pack.bytesDownloaded(), bytes)
            AssetPackStatus.TRANSFERRING -> Delivery.Coming(bytes, bytes)
            AssetPackStatus.WAITING_FOR_WIFI, AssetPackStatus.REQUIRES_USER_CONFIRMATION ->
                Delivery.Coming(pack.bytesDownloaded(), bytes, held = true)
            AssetPackStatus.FAILED -> Delivery.Offered(bytes, pack.errorCode())
            AssetPackStatus.COMPLETED -> {
                folders.remove(pack.name())
                if (folder(pack.name()) != null) Delivery.Here
                else Delivery.Offered(bytes, AssetPackErrorCode.INTERNAL_ERROR)
            }
            else -> if (inApp(pack.name())) Delivery.Here else Delivery.Offered(bytes)
        }
    }

    private fun Task<AssetPackStates>.follow(pack: String, current: () -> Boolean = { true }) {
        addOnSuccessListener { if (current()) it.packStates().values.forEach(::update) }
        addOnFailureListener { failure ->
            val code = (failure as? AssetPackException)?.errorCode ?: AssetPackErrorCode.INTERNAL_ERROR
            Log.w("SceneStore", "$pack: error $code")
            val cell = cell(pack)
            if (current() && cell.value != Delivery.Here) cell.value = Delivery.Offered(cell.value.bytes, code)
        }
    }

    /** Ask Play for the size, or for the progress of a download that began before this process did. */
    fun ask(scene: Scene) {
        val pack = packOf[scene.folder] ?: return
        val cell = cell(pack)
        val known = cell.value
        if (known == Delivery.Here) return
        // Clear an earlier error, so that a second attempt shows that something is happening.
        if (known is Delivery.Offered && known.problem != null) cell.value = Delivery.Offered(known.bytes)
        // The user may start the download before the answer is here. Then the answer is out of date.
        play.getPackStates(listOf(pack)).follow(pack) { known is Delivery.Coming || cell.value !is Delivery.Coming }
    }

    fun fetch(scene: Scene) {
        val pack = packOf[scene.folder] ?: return
        val known = (cell(pack).value as? Delivery.Offered) ?: return
        cell(pack).value = Delivery.Coming(0, known.bytes)
        remember(pack, true)
        play.fetch(listOf(pack)).follow(pack)
    }

    fun cancel(scene: Scene) {
        val pack = packOf[scene.folder] ?: return
        val running = cell(pack).value as? Delivery.Coming ?: return
        remember(pack, false)
        cell(pack).value = Delivery.Offered(running.bytes)
        play.cancel(listOf(pack))
    }

    /** Close the pictures first. The renderer lets go of the scene as soon as it is no longer here. */
    fun remove(scene: Scene) {
        val pack = packOf[scene.folder] ?: return
        if (!removable(scene)) return
        remember(pack, false)
        cell(pack).value = Delivery.Offered()
        folders.remove(pack)
        play.removePack(pack).addOnCompleteListener { ask(scene) }
    }

    /** Play's own question about mobile data, or about an app it doesn't know. */
    fun confirm(scene: Scene, launcher: ActivityResultLauncher<IntentSenderRequest>) {
        val pack = packOf[scene.folder] ?: return
        val shown = try {
            play.showConfirmationDialog(launcher)
        } catch (failure: RuntimeException) {
            Log.w("SceneStore", "No confirmation to show", failure)
            return
        }
        // The library only knows a question that Play asked while this process was running. After a restart
        // the download has to begin again, so that Play asks once more.
        if (!shown) {
            play.cancel(listOf(pack))
            play.fetch(listOf(pack)).follow(pack)
        }
    }

    /**
     * Packs become invalid with an update of the app until Play has brought them up to date, and a restored
     * backup names a scene that a new phone doesn't have. Fetch what the user had chosen before, without
     * asking again, but never over a metered network. Call it at every start, since the phone may have been
     * on mobile data or offline the last time.
     */
    fun restore(scene: Scene) {
        val pack = packOf[scene.folder] ?: return
        if (cell(pack).value == Delivery.Here || pack !in prefs.getStringSet(CHOSEN, null).orEmpty()) return
        val metered = context.getSystemService(ConnectivityManager::class.java)?.isActiveNetworkMetered != false
        if (metered) ask(scene) else fetch(scene)
    }

    private fun remember(pack: String, chosen: Boolean) {
        val now = prefs.getStringSet(CHOSEN, null).orEmpty()
        prefs.edit { putStringSet(CHOSEN, if (chosen) now + pack else now - pack) }
    }

    companion object {
        private const val CHOSEN = "scene_packs"
        @Volatile private var instance: SceneStore? = null

        fun of(context: Context): SceneStore =
            instance ?: synchronized(this) {
                instance ?: SceneStore(context.applicationContext).also { instance = it }
            }
    }
}

/** A file of a scene, wherever the scene lives. */
internal fun Context.openScene(path: String): InputStream = SceneStore.of(this).open(path)
