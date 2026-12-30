package io.github.simonhalvdansson.flux

import java.io.File

/** Finds a scene's files in the app or in the pack that delivers it, as [SceneStore] does on the phone. */
internal object SceneFiles {
    val app = File("src/main/assets")
    val packs = app.resolve("scene_packs.txt").useLines { scenePacks(it) }
    private val packOf = packs.flatMap { (pack, scenes) -> scenes.map { it to pack } }.toMap()

    fun pack(name: String) = File("../scenes/$name/src/main/assets")

    fun resolve(path: String): File {
        val pack = packOf[path.removePrefix("hillside/").substringBefore('/')]
        return (if (pack == null) app else pack(pack)).resolve(path)
    }

    /** Every file below hillside/ in the app and in all packs, by its path on the phone. */
    fun paths(): List<String> = (packs.keys.map(::pack) + app).flatMap { root ->
        root.resolve("hillside").walk().filter { it.isFile }.map { it.relativeTo(root).invariantSeparatorsPath }.toList()
    }
}
