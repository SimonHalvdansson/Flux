package io.github.simonhalvdansson.flux

import org.junit.Assert.assertEquals
import org.junit.Test

class LicenseTextTest {
    @Test
    fun restoresParagraphsWithoutJoiningHeadingsOrListItems() {
        val source = """
            PREAMBLE
            Text with a hard
            wrap.

            (a) First
                condition
            (b) Second condition
        """.trimIndent()
        assertEquals("PREAMBLE\nText with a hard wrap.\n\n(a) First condition\n(b) Second condition", reflowLicense(source))
    }

    @Test
    fun keepsLicenseMetadataOnSeparateLines() {
        val source = "   Apache License\n   Version 2.0, January 2004\n    http://www.apache.org/licenses/\n"
        assertEquals("Apache License\nVersion 2.0, January 2004\nhttp://www.apache.org/licenses/", reflowLicense(source))
    }

    @Test
    fun removesFixedWidthFrameAroundWarrantyText() {
        val source = "*********\n* Title *\n* ----- *\n*       *\n* First *\n* line. *\n*********"
        assertEquals("Title\n\nFirst line.", reflowLicense(source))
    }
}
