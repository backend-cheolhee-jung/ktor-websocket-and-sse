package com.example.router

import com.example.model.SSEConnection
import com.example.model.currentSseConnections
import io.github.oshai.kotlinlogging.KotlinLogging
import io.ktor.server.routing.*
import io.ktor.server.sse.*
import io.ktor.sse.*
import java.util.*
import kotlin.time.Duration.Companion.seconds

fun Route.sseRouter() {
    val logger = KotlinLogging.logger { }
    sse("/events") {
        heartbeat {
            period = 15.seconds
            event = ServerSentEvent("heartbeat")
        }

        val connection = SSEConnection(
            sessionId = UUID.randomUUID().toString(),
            session = this,
        )

        currentSseConnections.add(connection)
        try {
            for (concurrentUserCount in connection.latestCount) {
                send("concurrentUserCount: $concurrentUserCount")
            }
        } catch (e: Exception) {
            logger.info { "SSE connection failure: $e" }
        } finally {
            currentSseConnections.remove(connection)
        }
    }
}
