package com.example.plugin

import io.ktor.server.application.*
import io.ktor.server.websocket.*
import kotlin.time.Duration.Companion.seconds

fun Application.configureSockets() {
    install(WebSockets) {
        pingPeriod = 15.seconds
        timeout = 15.seconds
        maxFrameSize = 4 * 1024L // 클라이언트가 보내는 건 "bye" 뿐이라 큰 프레임을 받을 이유가 없다
        masking = false
    }
}