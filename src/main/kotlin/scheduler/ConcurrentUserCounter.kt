package com.example.scheduler

import com.example.external.WriteRedisService
import com.example.model.currentSocketConnections
import com.example.model.currentSseConnections
import com.example.util.CONCURRENT_USER_KEY
import java.util.*
import kotlin.time.Duration.Companion.seconds

/**
 * 이 인스턴스의 접속자 수를 Redis 해시의 자기 필드에 그대로 쓴다.
 * 필드는 5초 뒤 만료되므로, 강제 종료로 더 쓰지 못한 인스턴스의 몫은 5초 안에 합계에서 빠진다.
 */
class ConcurrentUserCounter(
    private val writeRedisService: WriteRedisService,
) {
    private val instanceId = UUID.randomUUID().toString()

    suspend fun record() {
        val currentUserSize = currentSocketConnections.size + currentSseConnections.size
        writeRedisService.setFieldWithExpiration(
            key = CONCURRENT_USER_KEY,
            field = instanceId,
            value = currentUserSize.toString(),
            expiration = 5.seconds, // 1초마다 다시 쓰므로 네 번 연속 실패해야 만료된다
        )
    }

    suspend fun remove() {
        writeRedisService.deleteField(CONCURRENT_USER_KEY, instanceId)
    }
}
