package com.example.plugin

import com.example.event.*
import com.example.scheduler.ConcurrentUserCounter
import io.ktor.server.application.*
import kotlinx.coroutines.channels.Channel
import org.koin.dsl.module
import org.koin.ktor.plugin.Koin
import org.koin.logger.slf4jLogger

fun Application.configureFrameworks() {
    install(Koin) {
        slf4jLogger()
        modules(redisModule, eventModule, concurrentUserModule)
    }
}

val eventModule = module {
    // 컨슈머가 밀려 있으면 아직 못 읽은 이벤트는 최신 하나로 합쳐진다.
    single<Channel<ConcurrentUserEvent>> { Channel(Channel.CONFLATED) }
    single<EventPublisher<ConcurrentUserEvent>> { ConcurrentUserEventPublisher(get()) }
}

val concurrentUserModule = module {
    single { ConcurrentUserCounter(get()) }
}
