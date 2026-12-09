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
        // 스케줄러를 먼저 멈춰야 종료 중에 끊기는 연결이 한 번 더 차감되지 않는다.
        // 그다음 이 인스턴스가 Redis 에 더해 둔 만큼만 되돌리고, 끝난 걸 확인한 뒤 연결을 닫는다.
        runBlocking {
            withTimeoutOrNull(5.seconds) {
                concurrentUserScheduler.cancelAndJoin()
                concurrentUserCounter.release()
            }
        }
        redisConnection.close()
        redisClient.shutdown()
    }
}
