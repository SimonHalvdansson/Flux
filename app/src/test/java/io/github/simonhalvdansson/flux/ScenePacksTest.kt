package io.github.simonhalvdansson.flux

import com.google.android.play.core.assetpacks.model.AssetPackErrorCode
import io.github.simonhalvdansson.flux.AppearancePreferences.Scene
import java.io.File
import java.nio.ByteBuffer
import org.junit.Assert.*
import org.junit.Test

/** The scenes that Google Play delivers on request. scenes/README.md describes the table and the folders. */
class ScenePacksTest {
    private val packs = SceneFiles.packs
    private val optional = packs.values.flatten()
    private val previews = SceneFiles.app.resolve("previews")

    private fun File.bytes() = walk().filter { it.isFile }.sumOf { it.length() }

    @Test
    fun tableIsReadWithCommentsAndUnevenSpaces() {
        val lines = sequenceOf("# a comment", "", "  no_bergen bergen   stavanger ", "gb_edinburgh edinburgh")
        assertEquals(
            mapOf("no_bergen" to listOf("bergen", "stavanger"), "gb_edinburgh" to listOf("edinburgh")),
            scenePacks(lines),
        )
    }

    @Test
    fun everyOptionalSceneBelongsToOnePack() {
        assertEquals("Listed twice", emptyList<String>(), optional.groupBy { it }.filterValues { it.size > 1 }.keys.toList())
        assertEquals("Unknown scenes", emptyList<String>(), optional - Scene.entries.map { it.folder }.toSet())
        assertTrue("Empty pack", packs.values.all { it.isNotEmpty() })
        // A new installation starts with this one.
        assertFalse(Scene.ALPINE.folder in optional)
    }

    @Test
    fun packsStayWithinTheLimitsOfGooglePlay() {
        assertTrue("${packs.size} packs, Google Play takes 100", packs.size <= 100)
        // The name is also the name of a Gradle module.
        for (name in packs.keys) assertTrue(name, Regex("[a-z][a-z0-9_]*").matches(name))
        // Play allows 1.5 GB for a pack, but nobody wants to wait that long for a city.
        for (name in packs.keys) {
            val size = SceneFiles.pack(name).bytes()
            assertTrue("$name has ${size / 1_000_000} MB", size < 60_000_000)
        }
        val app = SceneFiles.app.bytes()
        assertTrue("${app / 1_000_000} MB in the app itself, Google Play takes 500 MB with the code", app < 450_000_000)
    }

    @Test
    fun everySceneLiesWhereTheTableSays() {
        val expected = Scene.entries.filter { it.folder.isNotEmpty() }
            .associate { scene -> scene.folder to (packs.entries.firstOrNull { scene.folder in it.value }?.key ?: "app") }
        val roots = packs.keys.associateWith(SceneFiles::pack) + ("app" to SceneFiles.app)
        val found = roots.flatMap { (name, root) ->
            root.resolve("hillside").listFiles().orEmpty()
                .filter { it.isDirectory && it.name !in setOf("live", "wide") }.map { it.name to name }
        }
        assertEquals("In two places", found.size, found.toMap().size)
        assertEquals(expected.toSortedMap(), found.toMap().toSortedMap())
    }

    @Test
    fun scenesThatNeedADownloadCanBeSeenBefore() {
        val expected = optional.flatMap { listOf("$it.avif", "$it-night.avif") }.toSortedSet()
        assertEquals(expected, previews.list().orEmpty().toSortedSet())
        for (name in expected) {
            val file = previews.resolve(name)
            val header = file.inputStream().use { it.readNBytes(1024) }
            assertEquals(name, "ftypavif", header.decodeToString(4, 12))
            val meta = ByteBuffer.wrap(header)
            val ispe = (0..header.size - 16).first { meta.getInt(it) == 0x69737065 }
            // The same section of the picture as the painting, 2304 by 2438.
            assertEquals(name, 2304f / 2438, meta.getInt(ispe + 8).toFloat() / meta.getInt(ispe + 12), .002f)
            assertTrue("$name has ${file.length()} bytes", file.length() in 5_000..150_000)
        }
    }

    @Test
    fun failuresAreExplained() {
        assertEquals(R.string.scene_problem_network, deliveryProblem(AssetPackErrorCode.NETWORK_ERROR))
        assertEquals(R.string.scene_problem_space, deliveryProblem(AssetPackErrorCode.INSUFFICIENT_STORAGE))
        for (code in listOf(AssetPackErrorCode.APP_NOT_OWNED, AssetPackErrorCode.API_NOT_AVAILABLE,
            AssetPackErrorCode.PACK_UNAVAILABLE, AssetPackErrorCode.UNRECOGNIZED_INSTALLATION, NO_PLAY_STORE))
            assertEquals(R.string.scene_problem_store, deliveryProblem(code))
        assertEquals(R.string.scene_problem_other, deliveryProblem(AssetPackErrorCode.INTERNAL_ERROR))
        assertEquals(R.string.scene_problem_other, deliveryProblem(-9999))
    }

    @Test
    fun progressIsAShareOfTheDownload() {
        assertEquals(0f, Delivery.Coming(0, 0).share, 0f)
        assertEquals(.25f, Delivery.Coming(5, 20).share, 0f)
        assertEquals(1f, Delivery.Coming(21, 20).share, 0f)
    }
}
