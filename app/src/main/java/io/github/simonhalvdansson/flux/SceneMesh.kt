package io.github.simonhalvdansson.flux

import android.opengl.GLES30.*
import java.nio.ByteBuffer
import java.nio.ByteOrder
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.sin

internal class SceneMesh(vertices: ByteBuffer, indices: ByteBuffer, type: Int = GL_SHORT) {
    val count = indices.remaining() / 2
    private val array = IntArray(1)

    init {
        glGenVertexArrays(1, array, 0)
        glBindVertexArray(array[0])
        val buffers = IntArray(2)
        glGenBuffers(2, buffers, 0)
        glBindBuffer(GL_ARRAY_BUFFER, buffers[0])
        glBufferData(GL_ARRAY_BUFFER, vertices.remaining(), vertices, GL_STATIC_DRAW)
        glEnableVertexAttribArray(0)
        glVertexAttribPointer(0, 4, type, false, 0, 0)
        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, buffers[1])
        glBufferData(GL_ELEMENT_ARRAY_BUFFER, indices.remaining(), indices, GL_STATIC_DRAW)
        glBindVertexArray(0)
    }

    fun draw(instances: Int = 1) {
        glBindVertexArray(array[0])
        glDrawElementsInstanced(GL_TRIANGLES, count, GL_UNSIGNED_SHORT, 0, instances)
    }

    fun setHubs(hubs: FloatArray) {
        val data = ByteBuffer.allocateDirect(hubs.size * 4).order(ByteOrder.nativeOrder())
        data.asFloatBuffer().put(hubs)
        val buffer = IntArray(1)
        glGenBuffers(1, buffer, 0)
        glBindVertexArray(array[0])
        glBindBuffer(GL_ARRAY_BUFFER, buffer[0])
        glBufferData(GL_ARRAY_BUFFER, data.remaining(), data, GL_STATIC_DRAW)
        glEnableVertexAttribArray(1)
        glVertexAttribPointer(1, 4, GL_FLOAT, false, 0, 0)
        glVertexAttribDivisor(1, 1)
        glBindVertexArray(0)
    }
}

// Towers and nacelles are static in all three scenes. Instance three
// blades per hub with an edge pair at each twisted airfoil section.
internal fun turbine(): SceneMesh {
    fun bytes(size: Int) = ByteBuffer.allocateDirect(size).order(ByteOrder.LITTLE_ENDIAN)
    fun ByteBuffer.index(i: Int) = putShort(i.toShort())
    val segments = 32
    val vertices = bytes(6 * (segments + 1) * 16)
    val indices = bytes(18 * segments * 2)
    for (blade in 0..2) {
        val angle = blade * PI.toFloat() * 2 / 3
        val x = cos(angle)
        val y = sin(angle)
        for (i in 0..segments) {
            val t = i.toFloat() / segments
            val j = vertices.position() / 16
            vertices.putFloat(x).putFloat(y).putFloat(t).putFloat(-1f)
            vertices.putFloat(x).putFloat(y).putFloat(t).putFloat(1f)
            if (i < segments) {
                indices.index(j).index(j + 1).index(j + 2)
                indices.index(j + 1).index(j + 3).index(j + 2)
            }
        }
    }
    return SceneMesh(vertices.apply { flip() }, indices.apply { flip() }, GL_FLOAT)
}
