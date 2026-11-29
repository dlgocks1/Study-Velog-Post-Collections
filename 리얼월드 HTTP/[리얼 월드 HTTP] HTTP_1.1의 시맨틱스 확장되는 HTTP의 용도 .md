## 5.1 파일 다운로드 후 로컬에 저장하기 

> 브라우저의 기본 행동 — 보여줄 수 있으면 보여줌

- 브라우저는 응답의 Content-Type을 보고 화면에 띄울 수 있는 건 띄움. HTML, 이미지, PDF, 텍스트 등
- 띄울 수 없는 형식(zip, exe, 모르는 타입)이면 다운로드로 처리함
- 그래서 PDF 링크를 누르면 대부분 브라우저 안에서 열림. 저장되지 않음

서버가 "이건 화면에 띄우지 말고 파일로 저장시켜라"라고 지시하고 싶을 때 쓰는 게 Content-Disposition 헤더임.

![](https://velog.velcdn.com/images/cksgodl/post/c40138a0-d863-4d70-af67-efa5ceb34fd5/image.png)

![](https://velog.velcdn.com/images/cksgodl/post/5203ab69-c789-4cd3-8523-674fdca03ee7/image.png)


- inline (기본값)	화면에 표시해도 됨	PDF가 브라우저에서 열림. 사용자가 "저장"하면 filename을 기본 이름으로 제안
- attachment	파일로 저장해라	바로 다운로드 창이 뜨거나 다운로드 폴더에 저장됨

## 5.2 다운로드 중단과 재시작 

> 1GB 파일을 900MB까지 받았는데 네트워크가 끊김
그냥 다시 요청하면 서버는 처음부터 전체를 또 보냄
이미 받은 900MB가 헛수고가 됨

그래서 HTTP/1.1은 "이미 받은 부분 다음부터만 줘" 라고 요청하는 방법을 만들었음. 이게 Range 요청임.



![](https://velog.velcdn.com/images/cksgodl/post/dd5a580e-6db7-41b4-880b-047128698884/image.png)

![](https://velog.velcdn.com/images/cksgodl/post/74c4bcf4-694b-4004-956c-6304817d489d/image.png)

### 병렬 다운로드 

Range 헤더에 구간을 콤마로 여러 개 적으면 한 번에 받을 수 있음.


```sql
GET /book.pdf HTTP/1.1
Range: bytes=0-99,500-599       ← 앞부분 100바이트 + 중간 100바이트
```

![](https://velog.velcdn.com/images/cksgodl/post/2f0c3b26-438e-4166-8ab0-a1cbc46630ea/image.png)

서버에 부담이 되어 많이 사용 X. 한 사람이 연결을 여러 개 차지하는 셈
CDN 보급에 따라 속도 빨라짐에 따라 잘 활용 X


## 5.3 XMLHttpRequest

> 브라우저의 JavaScript에서 HTTP 요청을 보내는 기능
핵심은 페이지를 이동하지 않고 뒤에서 몰래 서버와 통신할 수 있다는 것

![](https://velog.velcdn.com/images/cksgodl/post/f80c00c1-0cbb-4679-b5df-b44993fc433e/image.png)


![](https://velog.velcdn.com/images/cksgodl/post/4c684f29-aeb6-4824-8f39-9fc3852e1cef/image.png)

- 검사 ① — JS가 손댈 수 없는 것들

헤더: Host, Cookie, Content-Length, Referer, Connection 등은 브라우저만 정할 수 있음. JS가 바꾸면 위조 요청을 만들 수 있기 때문임

- 검사 ② — 동일 출처 정책과 CORS

기본적으로 JS는 같은 출처(스킴 + 도메인 + 포트) 의 응답만 읽을 수 있음
다른 출처의 응답을 읽으려면 서버가 Access-Control-Allow-Origin으로 허락해줘야 함

### 5.3.2 코멧

HTTP는 클라이언트가 물어봐야 서버가 답하는 구조임

채팅에서 상대가 메시지를 보냈어도, 서버는 그걸 내 브라우저에 먼저 밀어줄 방법이 없음
그래서 "서버가 먼저 보내는 것처럼" 흉내 내는 기법들이 나왔는데, 이걸 통틀어 코멧이라고 부름

![](https://velog.velcdn.com/images/cksgodl/post/76df72fd-1b70-41c9-9345-4bcd2396a525/image.png)

결국엔 서버에서 롱 폴링 하는 방법임 그래서 서버가 먼저 보내는 것처럼 보임.
소식이 한참 없으면 서버가 일정 시간 뒤 빈 응답을 주고, 브라우저는 다시 요청함 (연결이 너무 오래 매달려 있지 않게)

![](https://velog.velcdn.com/images/cksgodl/post/fffdd4e3-9ffb-454d-a7d0-ab11e8225e63/image.png)

### 롱 폴링이 서버를 멈추게 만들던 이유 — 비동기 서버의 탄생

전통적인 서버(Tomcat 기본 설정 등)는 요청 하나에 스레드 하나를 배정함. 스레드 수는 보통 200개 정도로 제한됨
롱 폴링 요청은 응답을 기다리며 스레드를 계속 붙잡고 있음
대기 중인 사용자가 200명만 돼도 스레드가 바닥나서 다른 일반 요청까지 처리를 못 하게 됨

따라서 비동기 서버가 생김 

응답을 기다리는 동안 스레드를 놓아주고, 소식이 생기면 그때 다른 스레드가 응답을 마무리하는 방식임
서블릿의 비동기 처리, Spring의 `DeferredResult`, `Netty` 기반의 WebFlux 같은 것들이 이 흐름에서 나왔음

### 5.3.3 XMLHttpRequest의 보안

> 내가 은행에 로그인한 상태에서 악성 사이트에 들어갔다고 하면
>
> 악성 사이트의 JS가 XHR로 https://bank.com/api/account를 호출하면 → 내 은행 쿠키가 자동으로 붙어서 요청이 감 → 응답에 내 계좌 정보가 담겨 옴

![](https://velog.velcdn.com/images/cksgodl/post/61bc1a4f-4f37-48ca-94e0-f3bec74ed2ee/image.png)


### 광고 서드파티 쿠키와 구글 애널리틱스

- 퍼스트파티 쿠키 — 지금 주소창에 떠 있는 사이트(예: news.com)가 심은 쿠키
- 서드파티 쿠키 — 그 페이지 안에 박힌 다른 도메인(예: 광고 ads.example)이 심은 쿠키

뉴스 사이트에 광고 배너가 있으면, 배너 이미지나 스크립트를 ads.example에서 불러옴. 이때 ads.example도 쿠키를 심을 수 있음. 이게 서드파티 쿠키임.

![](https://velog.velcdn.com/images/cksgodl/post/0765c5c0-4288-4a93-8bc9-5cb8dc8a5d07/image.png)

![](https://velog.velcdn.com/images/cksgodl/post/880e3206-964c-44e9-8412-3f79b682333a/image.png)

GA의 동작 방식

1. 사이트에 넣은 GA 스크립트가 JavaScript로 그 사이트 도메인에 _ga 쿠키를 심음 → 브라우저 입장에서는 퍼스트파티 쿠키
2. 방문 기록은 그 쿠키 값을 요청 파라미터에 담아서 구글 서버로 보냄 (페이지를 떠날 때도 유실 없도록 sendBeacon 같은 방식 사용)
3. 쿠키를 구글 도메인이 아니라 각 사이트 도메인에 두니까 서드파티 차단에 걸리지 않음
4. 대신 사이트마다 ID가 달라서 사이트 간 추적은 안 됨. GA의 목적은 "우리 사이트 방문자 분석"이라 그걸로 충분함


## 5.4 지오로케이션

사용자가 어디 있는지 알아내는 방법은 크게 둘임. 브라우저가 직접 구하거나, 서버가 추측하거나.

![](https://velog.velcdn.com/images/cksgodl/post/0da0dae2-9e1a-460a-abcd-5df4ad842f33/image.png)

![](https://velog.velcdn.com/images/cksgodl/post/4cca3eb4-7d7e-47b0-b280-337da5ce018d/image.png)

#### Wi-Fi 위치 계산

- 노트북에 GPS가 없어도 위치가 꽤 정확하게 나오는 이유
- 브라우저가 주변에 보이는 Wi-Fi 공유기들의 고유 주소 목록과 신호 세기를 모아서 구글·애플 같은 위치 서비스에 HTTP로 보냄
- 위치 서비스는 "이 공유기들은 어디에 있다"는 거대한 DB(차량 수집·스마트폰 수집 데이터)를 갖고 있어서 위도·경도를 계산해 돌려줌

#### GeoIP — 서버가 IP로 추측하기

- 서버는 요청을 보낸 IP 주소를 알 수 있음
- IP 주소 대역별로 "이 대역은 어느 나라·도시의 어느 통신사"라는 위치 DB가 있음 (MaxMind 같은 회사가 판매·무료 배포)
- 사용자 허가가 필요 없고, 첫 요청부터 바로 알 수 있음

## 5.5 X-Powered-By 헤더 

정체 — "이 서버는 이걸로 만들었어요"
```
HTTP/1.1 200 OK
Server: nginx/1.18.0
X-Powered-By: PHP/7.2.5
Content-Type: text/html; charset=UTF-8
```

응답에 붙어서 서버가 어떤 기술(언어·프레임워크)로 돌아가는지 알려주는 헤더임

공격자에게 가이드를 제공

![](https://velog.velcdn.com/images/cksgodl/post/56433174-30b4-4bfd-ad26-b94cb5c293c5/image.png)

## 5.6 원격 프로시저 호출 (RPC)

> RPC란 — "남의 컴퓨터에 있는 함수를 내 함수처럼 부르기"
그 사이의 네트워크 통신은 HTTP가 운반 수단으로 대신해줌

![](https://velog.velcdn.com/images/cksgodl/post/5339bbad-a7ea-42dc-9323-13dfa2b25add/image.png)

![](https://velog.velcdn.com/images/cksgodl/post/939d8837-3d55-4a1c-a2f4-b4052fa9ab3a/image.png)

- XML-RPC — 원조. 함수 이름과 인자를 XML로 적음
- SOAP — XML-RPC를 기업용으로 키운 것
- JSON-RPC — XML 대신 JSON으로 단순하게

RPC의 경우는 HTTP를 "운반용"으로만 쓴다.

![](https://velog.velcdn.com/images/cksgodl/post/6ff2dcef-5105-46b6-b053-c0d67e1af282/image.png)

#### gRPC — 지금까지 배운 HTTP 내용이 총출동하는 RPC

현재 서버 간 RPC의 사실상 표준임. 앞 장들과 연결해서 보면 이해가 쉬움.

-  HTTP/2 필수 — 연결 하나에 여러 호출을 동시에 섞어 보냄 (4.1의 파이프라이닝 문제를 해결한 멀티플렉싱)
![](https://velog.velcdn.com/images/cksgodl/post/6611548b-ea4f-4749-a085-ab0fa1d3b228/image.png)

-  Protobuf — JSON 대신 바이너리 형식이라 작고 빠름. 

![](https://velog.velcdn.com/images/cksgodl/post/695170d8-a4fa-4af4-acd8-4dfd3a0b39d5/image.png)

- 스트리밍 — 요청·응답을 한 번씩 주고받는 것뿐 아니라, 한쪽이나 양쪽이 계속 흘려보내는 호출도 지원함
 HTTP/2 스트림 활용

![](https://velog.velcdn.com/images/cksgodl/post/4c1bdcb3-00a4-4654-8eff-367a05ba57b3/image.png)

- Protobuf는 필드를 이름이 아니라 번호로 구분해서, 필드를 추가해도 구버전 클라이언트가 깨지지 않음. 서비스를 따로 배포하는 마이크로서비스에서 큰 장점임

![](https://velog.velcdn.com/images/cksgodl/post/65fe8d5d-d4bd-480a-97d1-17e5b0e0df0e/image.png)


