package com.example.router

import com.example.model.SocketConnection
import com.example.model.currentSocketConnections
import io.ktor.server.routing.*
import io.ktor.server.websocket.*
import io.ktor.websocket.*
import kotlinx.coroutines.channels.ClosedSendChannelException
import kotlinx.coroutines.launch
import java.util.*

/**
 * workflow:
 * 1. 소켓이 연결될 때마다 전역 변수인 currentSocketConnections 에 연결을 저장하고, 끊기면 뺍니다.
 * 2. 1초마다 스케줄러가 이 인스턴스의 접속자 수(웹소켓 + SSE)를 Redis 해시의 자기 필드에 그대로 씁니다. 필드는 5초 뒤 만료됩니다.
 * 3. 연결이 몇 번 생기고 끊기든 Redis 에는 인스턴스마다 1초에 한 번만 씁니다.
 * 4. 쓰고 나면 이벤트를 발행하고, 컨슈머가 모든 인스턴스의 합계를 구해 각 연결의 우편함에 넣습니다.
 * 5. 이 라우터가 우편함에서 최신 인원을 꺼내 소켓으로 보냅니다.
 */
fun Route.socketRouter() {
    webSocket("/ws") {
        val connection = SocketConnection(
            sessionId = UUID.randomUUID().toString(),
            session = this,
        )

        currentSocketConnections.add(connection)
        val sender = launch {
            try {
                for (concurrentUserCount in connection.latestCount) {
                    send(Frame.Text("concurrentUserCount: $concurrentUserCount"))
                }
            } catch (e: ClosedSendChannelException) {
                // 세션이 닫히면 보내기를 멈춘다. 목록에서 빼는 일은 아래 finally 가 한다.
            }
        }

        try {
            for (frame in incoming) {
                if (frame is Frame.Text) {
                    val text = frame.readText()
                    if (text.equals("bye", ignoreCase = true)) {
                        close(CloseReason(CloseReason.Codes.NORMAL, "커넥션 종료"))
                    }
                }
            }
        } finally {
            currentSocketConnections.remove(connection)
            sender.cancel()
        }
    }
}
