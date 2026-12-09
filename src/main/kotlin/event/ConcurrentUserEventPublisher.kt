package com.example.event

import kotlinx.coroutines.channels.Channel

class ConcurrentUserEventPublisher(
    private val channel: Channel<ConcurrentUserEvent>,
) : EventPublisher<ConcurrentUserEvent> {
    override suspend fun registerEvent(event: ConcurrentUserEvent) {
        channel.send(event)
    }
}
