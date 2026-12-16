package io.github.simonhalvdansson.flux

// Undo fixed-width wrapping for display only. Keep section breaks and list items separate.
internal fun reflowLicense(source: String): String = buildString {
    val item = Regex("""^(\([a-z0-9]+\)|\d+\))\s""")
    val heading = setOf("PREAMBLE", "DEFINITIONS", "PERMISSION & CONDITIONS", "TERMINATION", "DISCLAIMER")
    var separator = ""
    for (raw in source.lineSequence()) {
        // The MPL surrounds two paragraphs with an ASCII box.
        val line = raw.trim().trim('*').trim()
        if (line.all { it == '=' || it == '-' }) {
            if (isNotEmpty()) separator = "\n\n"
            continue
        }
        val separateLine =
            line.startsWith("http") || line.startsWith("Version ") || item.containsMatchIn(line)
        append(if (separateLine && separator == " ") "\n" else separator)
        append(line)
        separator = if (line in heading) "\n" else " "
    }
}
