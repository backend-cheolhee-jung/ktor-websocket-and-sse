package com.example.model

import io.ktor.server.sse.ServerSSESession
import kotlinx.coroutines.channels.Channel
import java.util.concurrent.ConcurrentHashMap

val currentSseConnections: MutableSet<SSEConnection> = ConcurrentHashMap.newKeySet()

data class SSEConnection(
    val sessionId: String,
    val session: ServerSSESession,
) {
    /** 아직 보내지 못한 최신 동시 접속자 수. 느린 연결은 마지막 값 하나만 남긴다. */
    val latestCount = Channel<Long>(Channel.CONFLATED)
}
