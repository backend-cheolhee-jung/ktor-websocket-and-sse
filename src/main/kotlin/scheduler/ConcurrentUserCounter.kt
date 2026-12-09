package com.example.scheduler

import com.example.external.WriteRedisService
import com.example.model.currentSocketConnections
import com.example.model.currentSseConnections
import com.example.util.CONCURRENT_USER_KEY
import kotlinx.coroutines.NonCancellable
import kotlinx.coroutines.withContext

/**
 * 이 인스턴스의 접속자 수 중 Redis 에 반영해 둔 값(flushedUserSize)을 기억하고, 달라진 만큼만 Redis 에 더하고 뺀다.
 * flush 는 스케줄러에서만 부르고, release 는 종료 훅이 스케줄러를 멈춘 뒤에 부른다. 그래서 둘이 동시에 돌지 않는다.
 */
class ConcurrentUserCounter(
    private val writeRedisService: WriteRedisService,
) {
    @Volatile
    private var flushedUserSize = 0L

    suspend fun flush() {
        // 명령이 Redis 에 반영됐는데 flushedUserSize 만 못 바뀌는 일이 없게, 종료로 취소돼도 끝까지 실행한다.
        withContext(NonCancellable) {
            val currentUserSize = (currentSocketConnections.size + currentSseConnections.size).toLong()
            val addedUserSize = currentUserSize - flushedUserSize

            if (addedUserSize > 0) writeRedisService.increaseBy(CONCURRENT_USER_KEY, addedUserSize)
            else if (addedUserSize < 0) writeRedisService.decreaseBy(CONCURRENT_USER_KEY, -addedUserSize)

            flushedUserSize = currentUserSize
        }
    }

    suspend fun release() {
        if (flushedUserSize == 0L) return
        writeRedisService.decreaseBy(CONCURRENT_USER_KEY, flushedUserSize)
        flushedUserSize = 0
    }
}
