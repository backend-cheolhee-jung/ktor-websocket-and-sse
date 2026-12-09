package com.example.scheduler

import com.example.event.ConcurrentUserEvent
import com.example.event.EventPublisher
import com.example.util.CONCURRENT_USER_KEY
import io.github.oshai.kotlinlogging.KotlinLogging
import io.ktor.server.application.*
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import org.koin.ktor.ext.inject
import kotlin.time.Duration.Companion.seconds

/**
 * 1초마다 접속자 수 변화를 Redis 에 반영하고 이벤트를 발행한다.
 * Application 스코프에서 돌기 때문에 서버가 멈추면 같이 멈추고, 한 번 실패해도 다음 주기에 다시 시도한다.
 */
fun Application.configureConcurrentUserScheduler(): Job {
    val concurrentUserEventPublisher by inject<EventPublisher<ConcurrentUserEvent>>()
    val concurrentUserCounter by inject<ConcurrentUserCounter>()
    val logger = KotlinLogging.logger {}

    return launch {
        while (isActive) {
            delay(1.seconds)
            try {
                concurrentUserCounter.flush()
                concurrentUserEventPublisher.registerEvent(ConcurrentUserEvent(CONCURRENT_USER_KEY))
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                logger.error(e) { "동시 접속자 수를 Redis 에 반영하지 못했습니다. 다음 주기에 다시 반영합니다." }
            }
        }
    }
}
