Spring 블로그가 12월 8일에 [Fullstack rendering with Spring and Compose HTML](https://spring.io/blog/2026/12/08/fullstack-rendering-with-spring-and-compose-html)이라는 글을 올렸다. 화면을 Kotlin `@Composable` 함수로 쓰고 Spring MVC가 그것을 HTML로 내보내는 실험 라이브러리 `spring-compose-html`을 소개하는 글이다.

글만 읽어서는 구조가 이해되지 않아서 사이드 프로젝트의 매장 탐색 화면을 이 방식으로 옮겨 봤다. 원본 예제는 Kotlin 2.4.21인데 여기서는 2.5.0으로 올렸다.

![완성된 목록 화면](https://velog.velcdn.com/images/cksgodl/post/2e19c525-9f27-4d15-a3a1-ecefd1eda5d4/image.png)

## 한눈에

- 화면 전체는 서버가 HTML로 그린다. 필터 칩만 Kotlin/Wasm이 브라우저에서 이어받는다.
- Kotlin 2.5.0, Spring Boot 4.2.0, Compose HTML EAP 0.0.2+dev8 조합으로 문제없이 동작했다.
- API는 서버가 부른다. 브라우저에는 Ktor 같은 HTTP 클라이언트가 필요 없다.
- 목록 페이지는 HTML 4.3 KB와 JS/Wasm 약 271 KB를 받는다. 상세 페이지는 HTML 2.4 KB만 받는다.
- 전송량만 보면 Wasm 아일랜드가 붙는 페이지는 React보다 많이 받는다. 뒤에서 숫자로 비교한다.

## 왜 만들어 봤나

Spring에서 화면을 만드는 방법은 보통 둘이다. Thymeleaf 같은 템플릿으로 서버가 HTML을 만들거나, 서버는 API만 내고 React 프런트엔드를 따로 둔다.

화면을 Kotlin `@Composable` 함수로 쓰고 서버가 이 함수를 실행해 HTML을 낸다. 브라우저에서 움직여야 하는 부분만 같은 함수를 Wasm으로 다시 실행한다.

용어 네 개만 먼저 정리한다.

| 용어 | 뜻 |
| --- | --- |
| Composable | `@Composable`이 붙은 Kotlin 함수. 호출하면 화면이 만들어진다. |
| SSR | 서버가 완성된 HTML을 만들어 보내는 방식. |
| 아일랜드 | 페이지 안에서 브라우저 코드가 맡는 작은 영역. |
| 하이드레이션 | 서버가 만든 HTML을 그대로 두고 브라우저 코드가 클릭 동작만 붙이는 과정. |

## 같은 코드가 HTML이 된다

Compose는 원래 Android 화면을 만드는 도구다. `Button { Text("영업 중만") }`이라고 쓰면 화면에 버튼이 그려진다.

Compose HTML에서도 같은 모양으로 쓴다. 달라지는 것은 결과물이다. 서버에서 실행하면 `<button>영업 중만</button>`이라는 글자가 나온다. 브라우저에서 실행하면 이미 그려진 버튼에 클릭 동작이 붙는다.

![같은 Compose 코드가 실행되는 곳에 따라 다른 결과를 낸다](https://velog.velcdn.com/images/cksgodl/post/017a2d24-1e6b-48ad-bbd1-ecae76a7cca9/image.png)

Android에서 Compose를 써 본 사람은 문법을 새로 배울 것이 거의 없다. `Column`, `Row` 자리에 `Div`, `Button`, `A` 같은 HTML 태그 이름을 쓰는 것만 다르다.

## 누르면 일어나는 일

서버가 보낸 HTML은 링크를 빼면 눌러도 반응하지 않는다. 버튼을 눌러 화면을 바꾸려면 브라우저에서 도는 코드가 있어야 한다.

이 예제는 화면에서 누를 수 있는 것을 둘로 나눴다. 서버에 다시 물어봐야 하는 것은 링크로 두고, 이미 받은 데이터 안에서 해결되는 것만 브라우저 코드에 맡겼다.

![브라우저 코드가 붙는 곳은 주황색 한 군데다](https://velog.velcdn.com/images/cksgodl/post/c653e696-9355-425d-bd90-dd06595daf34/image.png)

## 코드 묶음 네 개

코드는 어디서 실행되느냐에 따라 나뉜다.

| 묶음 | 실행되는 곳 | 하는 일 |
| --- | --- | --- |
| `shared` | 서버와 브라우저 양쪽 | 필터와 카드 화면, 카드에 담는 데이터 클래스 |
| `server` | 서버 | Spring 컨트롤러, 페이지 틀, 외부 API 호출 |
| `frontend` | 브라우저 | 아일랜드를 시작시키는 `main()` 하나, 11줄 |
| `spring-compose-html-webmvc` | 서버 | Compose 결과를 Spring 응답으로 내보내는 라이브러리 |

![화면 코드는 shared에 한 번만 쓰고 서버와 브라우저가 같이 쓴다](https://velog.velcdn.com/images/cksgodl/post/eac45a47-eb7b-4dc3-9c0c-019597efc563/image.png)

라이브러리는 아직 Maven에 배포되지 않았다. 본체가 Kotlin 파일 두 개, 108줄이라서 소스를 프로젝트에 넣고 Kotlin 2.5.0으로 같이 컴파일했다.

## 빌드 순서

`shared`는 소스 하나를 두 번 컴파일한다. 한 번은 JVM용, 한 번은 Wasm용이다. 프런트엔드가 만든 번들은 서버 jar 안의 정적 파일 폴더로 들어간다. 배포할 것은 jar 하나다.

![소스 하나가 두 갈래로 컴파일되고 jar 하나로 다시 모인다](https://velog.velcdn.com/images/cksgodl/post/d0e86ffe-8f15-4fd7-b642-f0c7106968d4/image.png)

Gradle 9.4.1, JDK 21을 썼다. Compose HTML EAP는 JetBrains 개발 저장소에만 있어서 저장소를 하나 더 넣어야 한다.

```toml
[versions]
kotlin = "2.5.0"
spring-boot = "4.2.0"
compose-runtime = "1.12.0"
compose-html-eap = "0.0.2+dev8"
kotlinx-browser-common-subset = "0.0.1+dev2"
kotlinx-serialization = "1.9.0"
```

```kotlin
// settings.gradle.kts
maven("https://packages.jetbrains.team/maven/p/cmp/dev") {
    content { includeGroupByRegex("org\\.jetbrains\\.compose\\.html.*") }
}
```

## 요청 한 번

목록 페이지를 한 번 여는 동안 오가는 요청을 순서대로 그렸다.

![외부 API를 부르는 것은 서버뿐이고 브라우저는 Spring 서버만 안다](https://velog.velcdn.com/images/cksgodl/post/a9b7b7a6-a5f4-4355-bd32-1e319b68f48f/image.png)

컨트롤러는 평범한 Spring MVC 컨트롤러다. `composeDocument { ... }`를 반환하면 HTML 문서가 응답으로 나간다.

```kotlin
@GetMapping("/")
fun explore(@RequestParam sort: SortType?): ComposeHtmlView {
    val sortType = sort ?: SortType.POPULAR
    val state = ExploreState(api.storeList(sortType).results.map { it.toCard() })
    return composeDocument(key = "explore-page") {
        ExploreDocument(sortType, state)
    }
}
```


## 네트워크

일반적인 Compose Multiplatform 웹 앱은 화면 전체가 브라우저에서 실행된다. API도 브라우저가 부른다. 브라우저용 HTTP 클라이언트(보통 Ktor Client)를 넣고, 토큰을 브라우저에 두고, API 서버에 CORS 설정을 하거나 프록시를 세워야 한다.

이 방식에서는 서버가 API를 부른다. 브라우저 코드에는 네트워크 호출이 한 줄도 없다.

![API 호출이 서버로 옮겨 가면서 Ktor, CORS 설정, 브라우저 토큰이 함께 빠진다](https://velog.velcdn.com/images/cksgodl/post/88dcb5ec-d2e8-40ac-8140-b2938e3c44f1/image.png)

| 항목 | 일반적인 Compose Multiplatform 웹 | 이 예제 |
| --- | --- | --- |
| API를 부르는 곳 | 브라우저 | 서버 |
| HTTP 클라이언트 | Ktor Client | Spring에 들어 있는 `RestClient`. Ktor를 쓰지 않는다. |
| 이미지 | Coil 같은 이미지 로더 | `<img>` 태그 |
| JSON | kotlinx.serialization | kotlinx.serialization |
| CORS 대응 | 필요 | 필요 없음 |

- 브라우저 번들에는 네트워크 라이브러리가 들어가지 않는다.

![서버와 브라우저가 같은 데이터 클래스를 쓰니 타입을 두 번 정의하지 않는다](https://velog.velcdn.com/images/cksgodl/post/a86de5d7-5527-4bd5-8e81-d61a18d5c808/image.png)

## 아일랜드

필터와 카드 격자를 그리는 함수는 `StoreExplorer` 하나다. 한 줄씩 보면 이렇다.

```kotlin
@Composable
fun StoreExplorer(initial: ExploreState) {
    // ① 사용자가 고른 필터를 기억하는 값. React의 useState와 같은 역할이다.
    var category by remember { mutableStateOf<String?>(null) }
    var openOnly by remember { mutableStateOf(false) }

    // ② 받은 매장 24곳 중에서 필터에 맞는 것만 고른다.
    val visible = initial.stores.filter { store ->
        (category == null || category in store.categories) && (!openOnly || store.isOpen)
    }

    // ③ 칩을 그린다. 누르면 ①의 값이 바뀐다.
    FilterChip("영업 중만", selected = openOnly) { openOnly = !openOnly }

    // ④ 고른 매장만 카드로 그린다.
    P { Text("매장 ${visible.size}곳") }
    Div { visible.forEach { StoreCardView(it) } }
}
```

①의 값이 바뀌면 Compose가 이 함수를 다시 실행하고, 달라진 카드만 화면에서 고친다. 함수 안에는 "서버용", "브라우저용" 구분이 없다.

| 실행되는 곳 | 언제 | 결과 |
| --- | --- | --- |
| 서버 | 요청마다 한 번 | 필터가 꺼진 상태의 HTML. 클릭 동작(③의 중괄호 안)은 실행될 일이 없다. |
| 브라우저 | 페이지가 뜬 뒤 계속 | 서버가 그린 HTML에 클릭 동작을 붙이고, 칩을 누를 때마다 ②~④를 다시 실행한다. |

## Compose인데 왜 script 태그가 있나

서버가 보낸 HTML을 보면 `<script>` 태그가 두 개 있다. Kotlin으로 화면을 다 썼는데 스크립트가 왜 필요한지 처음에는 이상해 보인다.

브라우저가 Kotlin을 실행하지 못하기 때문이다. 서버는 `StoreExplorer`를 실행해서 HTML 글자를 만들어 보낸다. HTML 글자에는 "칩을 누르면 무엇을 할지"가 들어 있지 않다. 브라우저에서 칩이 동작하려면 `StoreExplorer`를 브라우저가 실행할 수 있는 형태(Wasm)로 컴파일해서 따로 보내야 한다. 첫 번째 `<script>`가 이 파일을 불러온다.

React도 같다. 서버에서 JSX로 HTML을 그려 보내도, 브라우저에서 버튼이 동작하려면 번들 JS를 `<script>`로 넣는다.

![script 태그는 Wasm으로 컴파일한 같은 Kotlin 코드를 불러온다](https://velog.velcdn.com/images/cksgodl/post/b94db0a5-fa2d-4faf-b084-a34f2bae9052/image.png)

| 태그 | 내용 | 왜 필요한가 |
| --- | --- | --- |
| `<script type="module" src="/moree.js">` | Wasm 파일을 내려받아 시작시키는 로더. Kotlin 빌드가 만들어 준다. | 브라우저는 `.wasm` 파일을 HTML에서 바로 실행하지 못한다. JS 로더가 있어야 한다. |
| `<script type="text/plain" ...>` | 매장 24곳의 JSON. 코드가 아니고 실행되지도 않는다. | 브라우저 쪽 `StoreExplorer`가 시작할 때 읽을 처음 데이터다. |

내가 직접 쓴 JavaScript는 없다. 서버 페이지에서 아일랜드를 감싸고, 브라우저 진입점에서 같은 함수를 넘기면 나머지는 빌드와 라이브러리가 한다.

```kotlin
// 서버 페이지: 아일랜드라고 표시하고 처음 상태를 HTML에 싣는다
HydrationRoot(state, ExploreState::serialize, hydrationId = EXPLORER_ID) { StoreExplorer(it) }

// 브라우저 진입점 전체
fun main() {
    hydrateRoot(ExploreState::deserialize, hydrationId = EXPLORER_ID) { StoreExplorer(it) }
}
```

브라우저에서는 이런 순서로 진행된다.

![브라우저는 화면을 다시 그리지 않고 서버가 만든 HTML에 동작만 붙인다](https://velog.velcdn.com/images/cksgodl/post/5a32b676-d355-4086-881a-78de1ef7bcdd/image.png)

"가챠샵"과 "영업 중만"을 차례로 눌러 봤다. 매장 수가 24곳에서 8곳, 다시 3곳으로 줄었다. 그동안 새로 나간 네트워크 요청은 0건이고 콘솔 오류도 없었다.

![칩 두 개를 켠 뒤. 서버를 다녀오지 않고 카드가 3장으로 줄었다](https://velog.velcdn.com/images/cksgodl/post/9fe862b3-8610-4755-a609-412dbf53b9e9/image.png)

화면 폭을 줄여도 같은 HTML이 그대로 쓰인다.

![모바일 폭으로 본 목록 화면](https://velog.velcdn.com/images/cksgodl/post/44070c47-3740-4665-9cd8-530a4f636063/image.png)


## 재 본 숫자

로컬에서 Chrome으로 한 번씩 열어 잰 값이다. 서버는 gzip 압축을 켰다. 글꼴 파일은 뺐다.

| 항목 | 원본 크기 | 전송 크기 |
| --- | ---: | ---: |
| 목록 페이지 HTML (매장 24곳) | 27,087 B | 4,259 B |
| 상세 페이지 HTML | 7,445 B | 2,449 B |
| `moree.js` | 16,455 B | 4,999 B |
| Wasm 파일 | 728,815 B | 265,673 B |

### HTML을 매번 전체로 받는가

페이지를 옮길 때는 그렇다. 무엇을 누르느냐에 따라 받는 것이 다르다.

| 동작 | 서버에서 받는 것 | 전송 크기 |
| --- | --- | ---: |
| 처음 방문 | HTML 전체 + JS/Wasm | 약 275 KB |
| 정렬 탭을 누름 | HTML 전체를 다시 받는다. JS/Wasm은 캐시에서 쓴다. | 4,259 B |
| 필터 칩을 누름 | 없음 | 0 B |
| 매장 카드를 누름 | 상세 페이지 HTML 전체 | 2,449 B |

화면 일부만 서버에서 받아 교체하는 기능은 이 예제에 없다. 일부만 바뀌는 것은 아일랜드 안에서뿐이고, 그때는 서버를 RTT가 없다.

### 목록 HTML 27 KB에 든 것

![아일랜드가 있는 페이지는 같은 매장 데이터가 마크업과 JSON으로 두 번 들어간다](https://velog.velcdn.com/images/cksgodl/post/a3493838-bd8b-4df4-a184-1c13dccda04d/image.png)

상태 JSON 7,576 B는 브라우저 쪽 코드가 처음 데이터를 알아야 해서 붙는다. 이 JSON을 빼면 HTML은 gzip 기준 3,447 B다.

## React와 전송량 비교

React로 만든 SPA는 처음에 JS 번들을 받고 이후에는 바뀐 데이터만 JSON으로 받는다. 같은 화면을 React로 만들었다면 얼마를 받았을지 계산해 봤다. React 앱을 실제로 만들지는 않았다. 아래 값으로 추정했다.

| 재 본 것 | gzip 크기 | 어떻게 쟀나 |
| --- | ---: | --- |
| React 18.3.1 라이브러리 (`react` + `react-dom`) | 47,161 B | 배포용 파일 두 개를 받아 gzip. 앱 코드는 들어 있지 않다. |
| 매장 24곳 JSON, 화면에 쓰는 값만 | 1,376 B | 이 예제의 상태 JSON을 gzip |
| 매장 24곳 JSON, API 응답 그대로 | 4,450 B | API 응답 47,581 B를 gzip |
| 이 예제의 목록 HTML 전체 | 4,259 B | 브라우저 전송 크기 |
| 이 예제의 목록 HTML, 아일랜드 없이 | 3,447 B | 상태 JSON을 빼고 gzip |

### 처음 방문할 때

![처음 받는 양은 Wasm 아일랜드가 React 라이브러리의 5.7배다](https://velog.velcdn.com/images/cksgodl/post/6b7861f6-30de-4026-a96d-ffede4fef3d1/image.png)

### 정렬을 바꿀 때마다

| 방식 | 받는 것 | gzip 크기 |
| --- | --- | ---: |
| Compose HTML (이 예제) | HTML 전체 | 4,259 B |
| React, 화면용으로 줄인 JSON | JSON | 1,376 B |
| React, API 응답 그대로 | JSON | 4,450 B |

- HTML 전체를 다시 받아도 화면용으로 줄인 JSON보다 약 2.9 KB 많다. 3배다.
- API 응답을 줄이지 않고 그대로 받는 React 앱이라면 HTML 전체(4,259 B)가 JSON(4,450 B)보다 작다. 서버가 화면에 쓰는 값만 남기고, HTML은 같은 태그가 반복돼서 gzip으로 잘 줄어든다.
- 원본 크기로는 HTML이 27 KB, 줄인 JSON이 7.6 KB다. gzip을 끄면 차이가 더 벌어진다.

### 페이지를 여러 번 옮기면

![Wasm 아일랜드를 쓰면 처음에도 옮길 때마다도 React보다 많이 받는다](https://velog.velcdn.com/images/cksgodl/post/3d9b8dd4-bdfa-4aec-bef0-006d02202322/image.png)

| 방식 | 처음 | 정렬 1번마다 | 정리 |
| --- | ---: | ---: | --- |
| Compose HTML + Wasm 아일랜드 | 275 KB | 4.3 KB | 두 항목 모두 가장 크다. 전송량으로는 React보다 불리하다. |
| React SPA | 49 KB + 앱 코드 | 1.4 KB | 자주 옮겨 다니는 화면일수록 유리하다. |
| Compose HTML, 아일랜드 없이 | 3.4 KB | 3.4 KB | 옮긴 횟수가 22번쯤 되기 전까지는 가장 적게 받는다. |

전송량만 보면 이 방식이 유리한 곳은 아일랜드가 없는 페이지다. 한두 번 보고 나가는 페이지라면 React 라이브러리 47 KB를 받지 않는 만큼 덜 받는다. 정렬과 조회를 수십 번 반복하는 화면은 JSON만 받는 React가 덜 받는다.

Wasm 번들 271 KB는 아일랜드 수와 상관없이 한 번 받고 캐시된다. 그래도 React 라이브러리보다 224 KB 많고, 이 차이는 페이지를 옮겨도 줄지 않는다.


## 써 보고 든 생각

좋았던 점은 이렇다.

- 컨트롤러에서 화면까지 타입이 끊기지 않는다. 데이터 클래스의 필드 이름을 바꾸면 화면 코드가 컴파일되지 않는다.
- 서버와 브라우저가 같은 화면 코드, 같은 데이터 클래스를 쓴다. 필터 로직을 두 번 쓰지 않았다.
- API를 서버가 부르니 브라우저 쪽에 Ktor도, CORS 설정도, 토큰도 필요 없다.
- 페이지마다 JS를 보낼지 정한다. 상세 페이지는 HTML 2.4 KB가 전부다.

아직 이른 점도 있다.

- 라이브러리가 배포 전이고 Compose HTML이 EAP라서 API가 바뀔 수 있다.
- 아일랜드가 하나라도 있으면 Wasm 271 KB가 붙는다. React 라이브러리의 5.7배다.
- Kotlin Multiplatform 구성과 Wasm 빌드가 필요해서 Thymeleaf보다 준비할 것이 많다.

글쓴이는 Compose HTML이 안정 버전으로 나오면 Spring Framework에 넣는 것을 검토하겠다고 했다([이슈 #37664](https://github.com/spring-projects/spring-framework/issues/37664)).

## 참고

- [Fullstack rendering with Spring and Compose HTML](https://spring.io/blog/2026/12/08/fullstack-rendering-with-spring-and-compose-html)
- [sdeleuze/spring-compose-html](https://github.com/sdeleuze/spring-compose-html)
- [Compose HTML EAP](https://github.com/JetBrains/compose-multiplatform/tree/master/html/eap)
