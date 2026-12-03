> 원문: [What's new in Kotlin 2.5.0](https://kotlinlang.org/docs/whatsnew25.html)
> 이 글은 원문 중 Stable로 올라온 기능과 Kotlin/Wasm, JVM, Gradle 내용을 골라 정리한 것이다. Experimental 기능(companion block, full value class, `onTrue()` 등)은 다루지 않는다. 캡처는 모두 공식 문서 화면이다.

Kotlin 2.5.0이 2026년 12월 2일에 나왔다. 릴리스 노트 첫 문장이 "Kotlin/Wasm is Stable"이다.

![Kotlin 2.5.0 하이라이트](https://velog.velcdn.com/images/cksgodl/post/aa412f80-96bf-48fa-bda0-cf25b2f3781f/image.png)

## 이번에 Stable이 된 것

이전 버전에서 Experimental로 들어왔다가 2.5.0에서 opt-in 없이 쓰게 된 기능은 다음과 같다.

| 영역 | 기능 |
| --- | --- |
| Kotlin/Wasm | Kotlin/Wasm 자체가 Stable |
| 언어 | 개선된 컴파일 타임 상수 |
| 언어 | `@IntroducedAt` 애너테이션 |
| 언어 | 사용하지 않은 반환값 검사기 (`check` 모드 기본) |
| 언어 | 이름 기반 구조 분해 (`only-syntax` 모드 기본) |
| 표준 라이브러리 | 수학 상수 `TAU` |
| Kotlin/JVM | `KCallable.container` 프로퍼티 |
| Kotlin/JS | `ES2020` 타깃, npm 의존성 선언 DSL |
| Gradle | Kotlin settings 플러그인 |

![Stable로 올라온 기능 목록](https://velog.velcdn.com/images/cksgodl/post/24feacf2-390e-4fce-93c7-686e537d72de/image.png)

## 언어

Kotlin 2.3.0~2.4.0에서 실험 기능이던 네 가지가 Stable이 됐다.

![Stable language features](https://velog.velcdn.com/images/cksgodl/post/88361510-63c2-492b-a5dd-b72212ccc408/image.png)

### 이름 기반 구조 분해

`only-syntax` 모드가 기본값이 됐다. 이 모드에서는 문법에 따라 동작이 나뉜다.

- 기존 문법 `val (x, y)`는 지금처럼 위치 기반으로 동작한다.
- 새 문법 `(val x, val y)`는 이름 기반으로 동작한다.

```kotlin
data class User(val name: String, val age: Int)

fun main() {
    val user = User("kim", 30)

    // 기존 문법: 위치 기반. 첫 번째 값이 name, 두 번째 값이 age다.
    val (a, b) = user

    // 새 문법: 이름 기반. 순서를 바꿔 써도 age에는 age가 들어간다.
    (val age, val name) = user
}
```

위치 기반 구조 분해는 프로퍼티 순서가 바뀌면 컴파일은 되는데 값이 뒤바뀌는 문제가 있었다. 새 문법은 프로퍼티 이름으로 찾기 때문에 이 문제가 없다. 기존 코드는 그대로 동작하므로 마이그레이션은 필요 없다.

### 사용하지 않은 반환값 검사기

반환값을 쓰지 않고 버리는 호출을 컴파일러가 경고하는 기능이다. 2.5.0부터 `check` 모드로 기본 활성화된다. 업그레이드 후 새 경고가 보이면 이 검사기가 낸 것일 가능성이 높다. 모드는 Gradle에서 바꾼다. 방법은 아래 Gradle 절에 적었다.

### 나머지 두 가지

- 개선된 컴파일 타임 상수가 Stable이 됐다.
- `@IntroducedAt`이 Stable이 됐다. 선택 파라미터를 나중에 추가할 때 버전별 오버로드를 생성해 주는 애너테이션이다. 라이브러리에 파라미터를 추가하면서 바이너리 호환성을 지켜야 할 때 쓴다.

## 표준 라이브러리: TAU

`kotlin.math`에 `TAU` 상수가 추가됐다. `Double` 타입 컴파일 타임 상수이고 값은 `2 * PI`(약 6.28319)다. 원 한 바퀴가 `TAU` 라디안이므로 4분의 1 회전은 `TAU / 4`로 쓴다. 직접 `2 * PI` 상수를 선언할 필요가 없어졌다.

![TAU 상수](https://velog.velcdn.com/images/cksgodl/post/7c75b25a-06cb-4073-990c-c2345e176e09/image.png)

## Kotlin/JVM

두 가지가 바뀌었다. Java 28 바이트코드를 지원하고, 리플렉션에 `KCallable.container`가 추가됐다.

### KCallable.container

프로퍼티나 함수 참조가 어느 클래스에 선언됐는지 얻는 공개 API가 그동안 없었다. 일반 멤버는 `PropertyReference1Impl` 같은 내부 클래스로 캐스팅해야 했다.

```kotlin
// 2.5.0 이전: 내부 클래스 캐스팅
((callable as PropertyReference1Impl).owner as ClassReference).jClass.kotlin
```

2.5.0부터는 `container` 프로퍼티로 바로 얻는다.

```kotlin
import kotlin.reflect.*

class Person(val name: String)

fun main() {
    val person = Person("John")
    inspect(person::name) // "Person's name is John"
}

fun inspect(p: KProperty0<*>) {
    val container = (p.container as? KClass<*>)?.simpleName?.let { "$it's " }
    println("${container ?: ""}${p.name} is ${p.get()}")
}
```

반환값은 선언 위치에 따라 다르다.

| 선언 위치 | `container` 값 |
| --- | --- |
| 클래스·인터페이스·object의 멤버 | 해당 `KClass` |
| 최상위 선언 | 파일 클래스 |
| 로컬 함수, 로컬 위임 프로퍼티 | `null` |

![Kotlin/JVM 변경 사항](https://velog.velcdn.com/images/cksgodl/post/2f3fcc65-18de-4d55-974c-9605d5d626b7/image.png)

### JVM 프로젝트에 영향을 주는 컴파일러 변경

JVM 절에는 없지만 JVM 프로젝트라면 알아야 하는 변경이 세 가지 있다.

첫째, 컴파일러 실행에 필요한 최소 JDK가 8에서 17로 올라가는 중이다. 2.5.0에서는 JDK 17 미만으로 컴파일러를 실행하면 컴파일 오류가 난다. `-Xallow-pre-17-runtime-jdk` 옵션으로 우회할 수 있지만 이 옵션은 2.5.20에서 사라지고 JDK 17이 필수가 된다. 컴파일러를 실행하는 JDK 이야기이므로 `jvmTarget`과는 별개다.

둘째, Gradle·Maven 플러그인이 컴파일러 참조 인덱스(CRI)를 기본으로 생성한다. 빌드 중에 어느 파일이 어느 선언을 참조하는지 기록해 두면, IntelliJ IDEA가 Find Usages에서 관계없는 파일을 건너뛴다. 공식 벤치마크로는 검색 시간이 프로젝트 크기에 따라 최대 78.7% 줄었다. 조건은 다음과 같다.

- Kotlin/JVM 컴파일에서만 생성한다.
- CI 빌드에서는 생성하지 않는다.
- Maven은 증분 컴파일이 켜져 있어야 한다.
- `kotlin.compiler.generateCompilerRefIndex` 프로퍼티로 직접 켜고 끈다.

셋째, 타입 추론 중 만드는 제약 조건 수를 줄여 컴파일 성능이 좋아졌다. 복잡한 제네릭 코드에서 컴파일이나 IDE 분석이 멈추던 문제를 겨냥한 변경이다. 대신 빌더 추론이나 플랫폼 타입이 얽힌 엣지 케이스에서 추론 결과, 선택되는 오버로드, 진단이 달라질 수 있다. 문제가 생기면 `-XXLanguage:-EliminateSecondKindIncorporation`으로 이전 동작으로 되돌린다.

![타입 추론 성능 개선](https://velog.velcdn.com/images/cksgodl/post/960d765a-0d95-44b7-82f8-bdd70199d5ab/image.png)

Lombok 컴파일러 플러그인도 개선됐다. Kotlin 클래스 하나에 Lombok 애너테이션 여러 개를 붙일 수 있고, `AccessLevel.PROTECTED`가 Kotlin `protected`로 매핑된다. Kotlin에는 package-private이 없어서 `AccessLevel.MODULE`과 `AccessLevel.PACKAGE`는 컴파일 오류가 된다.

## Kotlin/Wasm

이번 릴리스에서 가장 큰 변화다.

![Kotlin/Wasm is Stable](https://velog.velcdn.com/images/cksgodl/post/ad008279-5af1-43e5-b827-554f9a2ae839/image.png)

### Stable이 뜻하는 것

2.5.0부터 Kotlin/Wasm은 Stable이고 프로덕션에 쓸 수 있다고 공식 문서가 밝혔다. Beta와 비교해 달라진 점은 세 가지다.

- 생성되는 바이너리 크기가 줄어 애플리케이션이 더 빨리 로드된다.
- 다른 Kotlin 타깃과 동작 의미를 맞췄다. 같은 코드는 어느 타깃에서 실행해도 같게 동작한다.
- Stable API는 Kotlin 호환성 규칙을 따른다. 호환성이 깨지는 변경이 필요하면 마이그레이션 경로를 먼저 준다.

### Stable 범위에 들어가지 않는 것

안정화 대상에서 빠진 영역이 있다. 다음 세 가지는 이후 릴리스에서 바뀔 수 있다.

| 영역 | 상태 |
| --- | --- |
| JavaScript 상호 운용 | 안정화 대상 아님 |
| WebAssembly Component Model 지원 | 안정화 대상 아님 |
| `@WasmImport`, `@WasmExport` | 안정화 대상 아님 |

Kotlin 코드만으로 구성한 부분은 호환성을 보장받지만 JS나 다른 Wasm 모듈과 맞닿는 부분은 아직 변경될 수 있다. 프로덕션에 도입한다면 상호 운용 코드를 한곳에 모아 두어야 나중에 고치기 쉽다.

시작점으로 공식 문서는 두 가지를 안내한다. Compose Multiplatform으로 웹 앱을 만들거나, WASI로 Kotlin/Wasm 애플리케이션을 실행하는 것이다.

### suspend 람다 바이너리 크기 감소

람다에 쓰던 클래스 공유를 suspend 람다에도 적용했다. suspend 람다마다 클래스를 따로 만들지 않고 형태가 같은 람다끼리 클래스를 재사용한다. 배포된 Kotlin/Wasm 애플리케이션 바이너리가 평균 3~4% 줄어든다. 동적 호출이 늘어나므로 런타임 성능에는 영향이 있을 수 있다.

![suspend 람다 바이너리 크기 감소](https://velog.velcdn.com/images/cksgodl/post/ea924c42-7ac7-4288-ae06-1da5355e3873/image.png)

### Wasm 빌드에 영향을 주는 그 밖의 변경

- Kotlin Gradle 플러그인이 Kotlin/Wasm 타깃에 build tools API(BTA)를 기본으로 쓴다. 문제가 있으면 `kotlin.wasm.runViaBuildToolsApi=false`로 끈다.
- `klib` 컴파일에서 모듈 간 인라인이 기본 활성화됐다. Kotlin/Native, Kotlin/JS, Kotlin/Wasm에서 inline 함수가 일관되게 인라인된다. 문제가 있으면 `-Xklib-ir-inliner=disabled`로 끈다.
- external interface 안의 companion object에 `COMPANION_OBJECT_IN_EXTERNAL_INTERFACE` 오류가 따로 보고된다. `NESTED_CLASS_IN_EXTERNAL_INTERFACE`를 suppress하고 있었다면 이름을 바꿔야 한다.

webpack 없이 ES 모듈과 import map으로 배포하는 모드와 Playwright 기반 브라우저 테스트 DSL도 들어왔지만 둘 다 Experimental이라 여기서는 넘어간다.

## Kotlin/JS

Stable로 들어온 것과 기본값이 바뀐 것만 적는다.

![ES2020 타깃](https://velog.velcdn.com/images/cksgodl/post/64b06128-37dc-4064-8ff0-85feaa288e83/image.png)

- `es2020` 타깃이 추가됐다. 전에는 `es5`와 `es2015`만 있었고 `BigInt` 같은 기능은 따로 켜야 했다. 이제 `target.set("es2020")` 하나로 ECMAScript 2020까지의 기능을 쓴다.
- npm 의존성 선언 DSL이 바뀌었다. `implementation(npm("lodash", "^4.17.21"))` 대신 소스 세트의 `dependencies {}` 안에 `npm("lodash", "^4.17.21")`을 바로 쓴다. `devNpm()`, `optionalNpm()`, `peerNpm()`은 `npmDev()`, `npmOptional()`, `npmPeer()`로 이름이 바뀌었고 예전 방식은 지원 중단 예정 경고가 뜬다.
- 기본 Node.js 버전이 24.16.0에서 24.22.1로 올라갔다. 24.16.0에는 인증서 보안 사고에 관련된 eMudhra 루트 인증서가 들어 있었다.
- TypeScript 선언 생성 방식이 새로 바뀌어 기본 활성화됐다. `@JsExport`를 붙인 typealias가 TypeScript type alias로 나간다.
- `null`을 `T & Any`로 캐스팅하면 `ClassCastException` 대신 `NullPointerException`이 난다. JVM·Native와 맞춘 변경이지만 `ClassCastException`을 잡던 코드는 고쳐야 한다.

## Gradle

Kotlin 2.5.0은 Gradle 8.14부터 9.8.1까지 완전히 호환된다. 더 최신 Gradle도 쓸 수 있지만 지원 중단 예정 경고가 뜨거나 일부 새 기능이 동작하지 않을 수 있다.

![Gradle 변경 사항](https://velog.velcdn.com/images/cksgodl/post/c23e7d98-70df-453a-9348-4189f426d100/image.png)

### AGP

- 최소 지원 AGP 버전이 8.8.2로 올라갔다.
- Android Gradle 플러그인과 직접 통합하는 방식이 조건 없이 지원 중단 예정이 됐다. AGP 8.x를 포함해 어떤 버전에서든 경고가 뜬다. `kotlin-android` 플러그인을 쓰고 있다면 AGP 9.0 이상으로 올리고 AGP에 내장된 Kotlin 지원을 써야 한다.

### Kotlin settings 플러그인

`settings.gradle.kts`에 적용하는 새 플러그인이다. 상위 프로젝트와 하위 프로젝트에 공통인 설정을 한곳에서 잡는 용도다. 첫 버전은 실험 단계인 Node.js 툴체인 서비스만 지원하고 이후 릴리스에서 기능이 늘어난다.

```kotlin
// settings.gradle.kts
plugins {
    id("org.jetbrains.kotlin.ecosystem") version "2.5.0"
}
```

### 반환값 검사기 모드 설정

기본 활성화된 반환값 검사기의 모드를 Gradle DSL로 바꾼다. `returnValueCheckerMode`는 main 소스 세트에, `returnValueCheckerModeForTests`는 그 외 소스 세트에 적용된다. 뒤쪽을 지정하지 않으면 앞쪽 값을 따른다. 이 DSL 프로퍼티 자체는 아직 opt-in이 필요하다.

```kotlin
import org.jetbrains.kotlin.gradle.ExperimentalKotlinGradlePluginApi
import org.jetbrains.kotlin.gradle.dsl.ReturnValueCheckerMode

@OptIn(ExperimentalKotlinGradlePluginApi::class)
kotlin {
    // main 소스 세트는 full 모드
    returnValueCheckerMode = ReturnValueCheckerMode.Full
    // 테스트 소스 세트는 검사하지 않음
    returnValueCheckerModeForTests = ReturnValueCheckerMode.Disabled
}
```

### Build tools API

![Build tools API](https://velog.velcdn.com/images/cksgodl/post/74d106ad-d21d-41fc-9830-f67a6dfbf0c3/image.png)

- Kotlin/JS, Kotlin/Wasm, Kotlin metadata 타깃이 BTA를 기본으로 쓴다. 타깃별로 `kotlin.js.runViaBuildToolsApi=false`처럼 끌 수 있다.
- 컴파일러 캐시를 빌드 세션 전체에 걸쳐 유지한다. 전에는 세션 안에서 빌드 작업이 하나 끝날 때마다 비웠다.

캐시 유지의 효과는 Ktor 프로젝트 벤치마크로 공개됐다. Kotlin/Native를 뺀 모든 `compile*` 태스크 기준으로 평균 22초가 20초로 줄어 5~10% 빨라졌다. 대신 빌드 세션 중 메모리를 조금 더 쓴다. 메모리가 부족해지면 Kotlin 데몬 힙 크기를 늘려야 한다.

## 컴파일러

![klib 인라인과 CRI](https://velog.velcdn.com/images/cksgodl/post/e9dd2f44-8a9a-479a-86c3-670f7a2e6397/image.png)

앞에서 다룬 세 가지가 컴파일러 절의 전부다.

| 변경 | 기본값 | 끄는 방법 |
| --- | --- | --- |
| `klib` 모듈 간 인라인 | 켜짐 | `-Xklib-ir-inliner=disabled` |
| 컴파일러 참조 인덱스(CRI) | 켜짐 (CI 제외, JVM만) | `kotlin.compiler.generateCompilerRefIndex=false` |
| 타입 추론 제약 조건 축소 | 켜짐 | `-XXLanguage:-EliminateSecondKindIncorporation` |

## 업그레이드 전에 확인할 것

![Breaking changes and deprecations](https://velog.velcdn.com/images/cksgodl/post/d648efaf-735b-4f56-bebc-74d86c91b8bc/image.png)

- 컴파일러를 실행하는 JDK가 17 미만이면 오류가 난다. 2.5.20에서 JDK 17이 필수가 된다.
- `-language-version=2.0`과 `-language-version=2.1`을 더는 지원하지 않는다.
- AGP 직접 통합은 지원 중단 예정이다. AGP 9.0 이상과 내장 Kotlin 지원으로 옮겨야 한다.
- 최소 지원 AGP는 8.8.2다.
- `watchosArm32`, `macosX64`, `tvosX64`, `watchosX64` 타깃은 오류가 난다.
- Android NDK 타깃(`androidNativeArm32` 등 4종)은 지원 중단 예정이다.
- 컴파일러 1.6.0보다 오래된 버전이 만든 `klib`은 읽지 못한다.
- Kotlin/JS에서 `null`을 non-null 타입으로 캐스팅하면 예외 타입이 `NullPointerException`으로 바뀐다.
- 반환값 검사기와 타입 추론 변경으로 경고나 추론 결과가 달라질 수 있다.

보안 쪽으로는 보안 이슈 4건을 고쳤고 서드파티 의존성 7개를 올렸다.

## 정리

서버 개발자 입장에서 2.5.0은 새 문법보다 기본값 변경이 많은 릴리스다. 이름 기반 구조 분해와 반환값 검사기가 기본으로 켜지고, 컴파일러 실행 JDK가 17로 올라가고, CRI와 컴파일러 캐시 유지로 IDE 검색과 빌드가 빨라진다. Kotlin/Wasm은 Stable이 됐지만 JS 상호 운용과 Component Model은 범위 밖이라는 점을 알고 써야 한다.

## 참고

- [What's new in Kotlin 2.5.0](https://kotlinlang.org/docs/whatsnew25.html)
- [Compatibility guide for Kotlin 2.5.x](https://kotlinlang.org/docs/compatibility-guide-25.html)
