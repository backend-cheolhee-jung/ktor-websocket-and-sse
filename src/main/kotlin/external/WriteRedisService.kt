package com.example.external

import io.lettuce.core.ScriptOutputType
import io.lettuce.core.api.async.RedisAsyncCommands
import kotlinx.coroutines.future.await
import java.time.ZonedDateTime
import kotlin.time.Duration

class WriteRedisService(
    private val redisAsyncCommands: RedisAsyncCommands<String, String>,
) {
    suspend fun set(
        key: String,
        value: String,
    ): String = redisAsyncCommands.set(key, value).await()

    suspend fun set(
        key: String,
        value: String,
        expiration: Duration,
    ): String = redisAsyncCommands.setex(key, expiration.inWholeSeconds, value).await()

    suspend fun increase(
        key: String,
    ): Long = redisAsyncCommands.incr(key).await()

    suspend fun increaseBy(
        key: String,
        value: Long,
    ): Long = redisAsyncCommands.incrby(key, value).await()

    suspend fun decrease(
        key: String,
    ): Long = redisAsyncCommands.decr(key).await()

    suspend fun decreaseBy(
        key: String,
        value: Long,
    ): Long = redisAsyncCommands.decrby(key, value).await()

    suspend fun delete(
        key: String,
    ): Long = redisAsyncCommands.del(key).await()

    suspend fun exists(
        key: String,
    ): Boolean = redisAsyncCommands.exists(key).await() > 0

    suspend fun expire(
        key: String,
        seconds: Long,
    ): Boolean = redisAsyncCommands.expire(key, seconds).await()

    suspend fun expireAt(
        key: String,
        timestamp: ZonedDateTime,
    ): Boolean = redisAsyncCommands.expireat(key, timestamp.toInstant().toEpochMilli() / 1000).await()

    suspend fun setFieldWithExpiration(
        key: String,
        field: String,
        value: String,
        expiration: Duration,
    ): Long =
        redisAsyncCommands.eval<Long>(
            SET_FIELD_WITH_EXPIRATION_SCRIPT,
            ScriptOutputType.INTEGER,
            arrayOf(key),
            field,
            value,
            expiration.inWholeSeconds.toString(),
        ).await()

    suspend fun deleteField(
        key: String,
        field: String,
    ): Long = redisAsyncCommands.hdel(key, field).await()

    companion object {
        // HSET 과 HEXPIRE(Redis 7.4 이상)를 한 번에 실행해, 만료 시간 없이 필드만 남는 일이 없게 한다.
        private const val SET_FIELD_WITH_EXPIRATION_SCRIPT = """
            redis.call('HSET', KEYS[1], ARGV[1], ARGV[2])
            redis.call('HEXPIRE', KEYS[1], ARGV[3], 'FIELDS', 1, ARGV[1])
            return 1
        """
    }
}