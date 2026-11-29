> 요약
> - `withTimeout` 은 시간 초과를 `TimeoutCancellationException` 으로 알린다. 이 예외는 `CancellationException` 의 자식이다.
> - 코루틴은 `CancellationException` 을 정상 종료 신호로 다룬다. 이 때문에 타임아웃이 로그 없이 묻힌다.
> - 같은 타입이라 진짜 취소와도 섞인다. 그 결과 조용한 종료, catch 딜레마, 호출자 오해라는 세 문제가 생긴다.
> - `withTimeoutOrNull` 은 초과를 `null` 이라는 값으로 돌려준다. 예외가 필요하면 `?: throw` 로 일반 예외를 던지면 된다.

코틀린 코루틴으로 외부 API·DB 호출에 시간 상한을 거는 백엔드 개발자를 위한 글이다. 한 코루틴 발표에서 `withTimeout` 을 `withTimeoutOrNull` 의 "사악한 형제" 라 부르며 자기 코드에서는 쓰지 말라고 권했다. 이 글은 그 이유를 kotlinx.coroutines 1.8.1 에서 직접 재현해 보고, 무엇으로 바꾸면 되는지 정리한다.

## 두 함수의 계약

타임아웃(timeout)은 정해진 시간 안에 나온 결과만 의미가 있을 때 쓰는 실행 시간 상한이다. 코루틴 라이브러리는 이 일을 하는 함수를 두 개 준다.

| | 시간 안에 끝남 | 시간 초과 |
|---|---|---|
| `withTimeoutOrNull(t) { ... }` | 블록의 값 | 블록 안 코루틴을 모두 취소하고 `null` 반환 |
| `withTimeout(t) { ... }` | 블록의 값 | 블록 안 코루틴을 모두 취소하고 `TimeoutCancellationException` throw |

```kotlin
val result: Int? = withTimeoutOrNull(1.seconds) {
    computeSomething()     // 시간 초과 시 블록 안 코루틴 모두 취소, null 반환
}
```

둘 다 구조화된 동시성(structured concurrency)을 따른다. 시간이 지나면 람다 블록 안에서 시작된 코루틴이 모두 취소된다. 다른 점은 하나뿐이다. 초과 사실을 호출자에게 값으로 알리느냐, 예외로 알리느냐.

위 발표가 `withTimeout` 을 말린 이유는 아래 세 가지 설계 결함이다.

## 원인: 실패를 취소 옷을 입혀 던진다

![예외 계층](https://velog.velcdn.com/images/cksgodl/post/7f8d9d82-6335-4477-a2ac-ae262d1827fb/image.png)

`TimeoutCancellationException` 은 `CancellationException` 을 상속한다. 코루틴 세계에서 `CancellationException` 은 "누가 나를 취소했으니 조용히 끝낸다" 는 신호다. 그래서 다음처럼 다뤄진다.

- 부모 Job(코루틴의 생명주기 핸들)에 실패로 전파되지 않는다. 형제 코루틴도 취소되지 않는다.
- `CoroutineExceptionHandler`(처리 안 된 예외를 받는 전역 훅)가 호출되지 않는다.
- 로그도 크래시도 남지 않는다.

그런데 타임아웃은 대부분 실패다. 외부 API 가 늦었다는 뜻이다. 실패를 취소 타입으로 던지니 아래 세 가지 문제가 생긴다.

## 세 가지 문제

### 문제 1: launch 안에서 조용히 사라진다

![IOException 과 TimeoutCancellationException 의 차이](https://velog.velcdn.com/images/cksgodl/post/a257ab2b-e370-4f88-a0fc-c0ff7cbc88b8/image.png)

```kotlin
scope.launch {
    val data = withTimeout(100.milliseconds) { fetchRemote() }
    save(data)            // 초과하면 실행되지 않음
}
// 로그 없음, 핸들러 호출 없음, 부모는 모름
```

이 자리에서 `IOException` 이 났다면 핸들러가 잡거나 크래시가 나서 바로 알아챘을 것이다. 타임아웃은 흔적 없이 코루틴을 끝낸다. 운영에서는 "가끔 저장이 안 되는데 에러 로그가 없다" 로 나타난다.

### 문제 2: 권장 관용구와 부딪힌다

코루틴 코드의 정석은 `CancellationException` 을 삼키지 말고 다시 던지는 것이다.

```kotlin
try {
    withTimeout(1.seconds) { call() }
} catch (e: Exception) {
    if (e is CancellationException) throw e   // 정석: 취소는 다시 던짐
    log.error("실패", e)                      // 타임아웃은 여기로 오지 않음
}
```

![catch 관용구의 딜레마](https://velog.velcdn.com/images/cksgodl/post/191c637e-6f1a-4375-8b9f-1bf7b42fd170/image.png)

정석을 지키면 타임아웃도 함께 다시 던져져 문제 1 이 된다. 반대로 타임아웃을 잡으려고 `catch (e: CancellationException)` 을 쓰면 진짜 외부 취소까지 삼킨다. 요청이 끝났거나 스코프가 닫혔는데도 코루틴이 계속 일하게 된다. 둘을 가르려면 `TimeoutCancellationException` 을 따로 잡아야 하는데, 빠뜨리기 쉽다. `runCatching` 도 둘을 구분하지 않는다.

`TimeoutCancellationException` 을 먼저 잡는 catch 를 두면 이 문제는 피할 수 있다. 다만 `withTimeout` 을 부르는 모든 자리에서 그 순서를 기억해야 한다. 한 곳만 빠져도 문제 1 로 돌아간다.

```kotlin
try {
    withTimeout(1.seconds) { call() }
} catch (e: TimeoutCancellationException) {
    log.warn("타임아웃", e)                  // 반드시 CancellationException 보다 먼저
} catch (e: CancellationException) {
    throw e
}
```

### 문제 3: 취소되지 않았는데 취소 예외를 받는다

```kotlin
suspend fun loadUser() = withTimeout(500.milliseconds) { api.user() }

coroutineScope {
    val user = loadUser()   // TimeoutCancellationException 이 여기로 튀어나옴
}
```

![함수 경계를 넘는 TimeoutCancellationException](https://velog.velcdn.com/images/cksgodl/post/9ab9abe2-a1e8-4557-9b3b-2626c3eeadb9/image.png)

호출한 쪽 코루틴은 아무도 취소하지 않았다. `isActive` 도 `true` 다. 그런데 `CancellationException` 을 받는다. "`CancellationException` 을 받았으면 내 Job 이 취소된 것" 이라는 기본 가정이 깨진다.

`async { loadUser() }.await()` 로 감싸도 같다. 상위 코드는 이를 취소로 읽고 정리 로직을 건너뛰거나 실패를 정상 종료로 처리한다.

## 대안: withTimeoutOrNull

![withTimeoutOrNull 의 흐름](https://velog.velcdn.com/images/cksgodl/post/d6e3d1cb-50be-49a0-a197-56c48fe535ef/image.png)

`withTimeoutOrNull` 은 초과를 `null` 값으로 돌려준다. 취소 예외가 밖으로 나오지 않으니 문제 1 과 문제 3 은 생기지 않는다. 잡을 예외가 없으니 문제 2 의 catch 갈림길도 없다.

- 반환 타입이 `T?` 라 컴파일러가 null 처리를 강제한다. 초과를 모른 척할 수 없다.
- 자기가 건 타임아웃만 `null` 로 바꾼다. 블록 안에서 중첩된 다른 타임아웃이나 외부 취소는 그대로 전파한다.

예외가 꼭 필요하면 일반 예외로 바꿔 던진다.

```kotlin
val user = withTimeoutOrNull(500.milliseconds) { api.user() }
    ?: throw UserFetchTimeoutException()   // 일반 Exception: 실패로 전파·로깅됨
```

## 직접 돌려 본 결과

Kotlin 2.3.0, kotlinx-coroutines-core 1.8.1, JDK 26 에서 위 시나리오를 그대로 실행했다. `SupervisorJob` 에 `CoroutineExceptionHandler` 를 단 스코프에서 띄웠다.

```text
[1] launch + IOException
  handler: IOException
[1] launch + withTimeout
  job cancelled=true (handler 출력 없으면 조용히 종료)
[2] rethrow idiom
  logged 없음 = 조용히 종료
[3] caller not cancelled
  caught TimeoutCancellationException, caller isActive=true
[4] withTimeoutOrNull
  result=null
[5] nested: outer OrNull does not swallow inner withTimeout
  inner timeout propagated
```

`IOException` 은 핸들러에 잡혔고, 타임아웃은 핸들러를 거치지 않고 Job 만 취소됐다. 호출자는 `isActive=true` 인 채로 취소 예외를 받았다. 마지막 줄은 바깥 `withTimeoutOrNull` 이 안쪽 `withTimeout` 의 예외를 삼키지 않는다는 확인이다.

## 한계: withTimeoutOrNull 도 못 막는 것

두 함수에 공통으로 남는 주의점이 셋 있다.

1. 블로킹 코드는 끊지 못한다. 취소는 suspension point 에서만 확인된다. `Thread.sleep`, 블로킹 JDBC·HTTP 클라이언트는 시간이 지나도 끝까지 돈다. `runInterruptible` 로 감싸거나 클라이언트 자체 타임아웃을 건다.
2. 블록이 원래 `null` 을 돌려줄 수 있으면 초과와 구분이 안 된다. 결과를 sealed class 나 `Result` 로 감싼다.
3. 반환 직전에 타임아웃이 걸리면 그 값은 버려진다. 블록 안에서 연 커넥션·스트림을 반환하는 구조라면 닫히지 않을 수 있다. 리소스는 블록 밖에서 열고 블록 안에서는 쓰기만 한다.

## 마치며

`withTimeout` 의 결함은 시간 초과라는 실패를 취소라는 정상 종료 타입으로 표현한 데서 나온다. 지금 코드베이스에서 `withTimeout(` 을 검색해 보자. 나온 자리마다 `withTimeoutOrNull(...) ?: throw 일반예외` 로 바꾸면 된다.

*참고: 코루틴 발표 내용과 kotlinx.coroutines 공식 문서를 바탕으로 정리했고, 재현은 위 환경에서 직접 했다.*

- [Coroutines quirks: withTimeout might not do what you think it does — sebi.io](https://sebi.io/posts/2023-11-24-withtimeout-doesnt-do-what-you-think-it-does/)
- [kotlinx.coroutines 이슈 #1374](https://github.com/Kotlin/kotlinx.coroutines/issues/1374)
- [withTimeoutOrNull 공식 API 문서](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/with-timeout-or-null.html)
- [withTimeout 공식 API 문서](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/with-timeout.html)
