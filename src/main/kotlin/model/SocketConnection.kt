package com.example.model

import io.ktor.server.websocket.*
import kotlinx.coroutines.channels.Channel
import java.util.concurrent.ConcurrentHashMap

val currentSocketConnections: MutableSet<SocketConnection> = ConcurrentHashMap.newKeySet()

data class SocketConnection(
    val sessionId: String,
    val session: DefaultWebSocketServerSession,
) {
    /** 아직 보내지 못한 최신 동시 접속자 수. 느린 연결은 마지막 값 하나만 남긴다. */
    val latestCount = Channel<Long>(Channel.CONFLATED)
}
