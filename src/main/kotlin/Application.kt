package com.example

import com.example.plugin.*
import com.example.scheduler.ConcurrentUserCounter
import com.example.scheduler.configureConcurrentUserScheduler
import io.ktor.server.application.*
import kotlinx.coroutines.cancelAndJoin
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.withTimeoutOrNull
import org.koin.ktor.ext.inject
import kotlin.time.Duration.Companion.seconds

fun main(args: Array<String>) {
    io.ktor.server.netty.EngineMain.main(args)
}

fun Application.module() {
    configureSerialization()
    configureSockets()
    configureRedis()
    configureRouting()
    configureFrameworks()
    val concurrentUserScheduler = configureConcurrentUserScheduler()
    configureEventConsumer()

    val concurrentUserCounter by inject<ConcurrentUserCounter>()
    monitor.subscribe(ApplicationStopPreparing) {
        // 스케줄러를 먼저 멈춰야 지운 필드를 다시 쓰지 않는다. 그다음 이 인스턴스의 필드를 지우고 연결을 닫는다.
        // 지우지 못해도 필드는 5초 뒤 만료된다.
        runBlocking {
            withTimeoutOrNull(5.seconds) {
                concurrentUserScheduler.cancelAndJoin()
                concurrentUserCounter.remove()
            }
        }
        redisConnection.close()
        redisClient.shutdown()
    }
}
