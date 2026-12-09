package com.example.plugin

import com.example.event.ConcurrentUserEvent
import com.example.external.ReadRedisService
import com.example.model.currentSocketConnections
import com.example.model.currentSseConnections
import io.github.oshai.kotlinlogging.KotlinLogging
import io.ktor.server.application.*
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.channels.Channel
import kotlinx.coroutines.launch
import org.koin.ktor.ext.inject

fun Application.configureEventConsumer() {
    val channel by inject<Channel<ConcurrentUserEvent>>()
    val readRedisService by inject<ReadRedisService>()
    val logger = KotlinLogging.logger {}

    launch {
        for (event in channel) {
            try {
                val concurrentUserCount = readRedisService.values(event.key).sumOf { it.toLong() }
                // 각 연결의 우편함에 최신 값만 넣는다. 실제 전송은 각 연결의 라우터가 한다.
                currentSocketConnections.forEach { it.latestCount.trySend(concurrentUserCount) }
                currentSseConnections.forEach { it.latestCount.trySend(concurrentUserCount) }
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                logger.error(e) { "동시 접속자 수를 전송하지 못했습니다. 다음 이벤트에서 다시 전송합니다." }
            }
        }
    }
}
