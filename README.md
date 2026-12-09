<img src="docs/img/hero.svg" alt="접속이 몇 번이든, Redis에는 1초에 한 번" width="100%">

## 동작 방식

<img src="docs/img/flow.svg" alt="접속·해제는 메모리에만 기록하고, 1초마다 인스턴스의 현재 인원을 Redis 해시에 5초 만료로 쓴 뒤, 모든 인스턴스의 합계를 접속한 모두에게 보내는 흐름" width="100%">
<img src="docs/img/sequence.svg" alt="접속, 1초 주기의 기록과 합계 전송, 접속 종료까지의 순서" width="100%">

## 인스턴스별 현재 인원과 5초 TTL

<img src="docs/img/instances.svg" alt="강제 종료된 서버 C의 필드가 5초 뒤 만료되어 합계가 250명에서 200명으로 바로잡히는 그림" width="100%">

## Redis 부하

<img src="docs/img/load.svg" alt="연결마다 호출하면 초당 200만 번, 1초에 한 번 현재 인원을 기록하면 서버 100대 기준 초당 100번" width="100%">

## 종료

<img src="docs/img/shutdown.svg" alt="정상 종료는 자기 필드를 지워 바로 빠지고, 강제 종료는 5초 뒤 필드가 만료되어 빠짐" width="100%">

## API

<img src="docs/img/api.svg" alt="GET / 헬스 체크, WS /ws, SSE /events 로 1초마다 접속자 수를 받음" width="100%">

## 알아둘 점

<img src="docs/img/limits.svg" alt="최대 1초 지연, 강제 종료 몫은 최대 5초 남음, Redis 7.4 이상 필요" width="100%">

## 실행

```bash
docker run -d -p 6379:6379 redis:7            # 7.4 이상 (HEXPIRE)
./gradlew run                                   # PORT, REDIS_PASSWORD 환경 변수 / ktor.redis.host·port 는 application.conf
curl -N http://localhost:8080/events             # SSE
websocat ws://localhost:8080/ws                  # WebSocket
```
