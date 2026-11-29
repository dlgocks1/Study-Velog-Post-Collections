## HTTP/2

HTTP/2의 목적은 통신 고속화이다.

![](https://velog.velcdn.com/images/cksgodl/post/9bb3291d-ee6d-40de-be30-d7bf7b2e60ce/image.png)


### 7.1.1 스트림을 이용한 통신 고속화

- HTTP/1.1은 빨라지려면 연결 자체를 여러 개 열어야 했음 (브라우저는 호스트당 6개)
- HTTP/2는 TCP 연결은 하나만 열고, 그 안에 스트림이라는 가상의 통로를 원하는 만큼 만듦

![](https://velog.velcdn.com/images/cksgodl/post/059f510c-ad4b-429e-846b-1008e4d86ce1/image.png)

헤더 프레임에 스트림 관련 정보를 저장

![](https://velog.velcdn.com/images/cksgodl/post/ba165593-4088-46d3-a9d3-6e53b561a7ab/image.png)

![](https://velog.velcdn.com/images/cksgodl/post/5a982d4e-9b07-4ff2-815c-ecb8a127f656/image.png)

#### 스트림의 흐름 제어

- 연결을 공유하니까, 큰 파일 다운로드 하나가 대역폭을 다 먹으면 다른 스트림이 기아 상태 발생
- 그래서 받는 쪽이 스트림마다 + 연결 전체에 "지금 이만큼 받을 수 있음"이라는 윈도우을 정해둠 (기본 약 64KB)
- 받아서 처리할 때마다 WINDOW_UPDATE로 창을 다시 열어줌
- 4장에서 본 TCP 수신 윈도우와 같은 원리를 스트림 단위로 한 번 더 적용한 것임

#### 상태 머신

스트림 하나는 태어나서 끝날 때까지 정해진 상태들을 차례로 거침. 어떤 프레임을 보내거나 받으면 다음 상태로 넘어감.

![](https://velog.velcdn.com/images/cksgodl/post/0af3d9d4-e1ac-4431-ab96-6ee396feba39/image.png)

![](https://velog.velcdn.com/images/cksgodl/post/6c8344e0-3bd3-4796-8d24-23f1761abc75/image.png)


### 7.1.2. HTTP/2의 어플리케이션 계층

- HTTP에서는 메서드와 경로, 헤더, 바디, 스테이터스 코드 네 가지 기본요소가 존재 
- 메서드와 경로, 스테이터스 코드, 프로토콜 버전 등은 헤더 안에 들어감
- 어플리케이션의 관점에서는 "헤더" 및 "바디"만 남아서 수정

![](https://velog.velcdn.com/images/cksgodl/post/74376546-e1d1-4cfc-abbf-f1c8e7261cb5/image.png)

![](https://velog.velcdn.com/images/cksgodl/post/c32c958b-d994-4e49-92bd-087c5aea5857/image.png)

데이터센터 내부처럼 지연이 짧은 구간에서는 HTTP/1.1이라도 Keep-Alive와 풀 크기만 잘 맞추면 충분한 경우가 많음

### 7.1.3 플로우 컨트롤

- HTTP/2는 연결 하나를 여러 스트림이 나눠 씀
- 큰 파일 다운로드 스트림 하나가 데이터를 마구 쏟아내면, 받는 쪽 버퍼가 그걸로 꽉 차서 다른 스트림이 굶음
- TCP에도 흐름 제어(수신 윈도우, 4장)가 있지만, TCP는 연결 전체만 볼 수 있고 그 안의 스트림을 구분하지 못함
- 그래서 HTTP/2는 스트림 단위의 흐름 제어를 프로토콜 안에 따로 넣었음

![](https://velog.velcdn.com/images/cksgodl/post/adad918e-ba79-4485-93e6-95b720566e6f/image.png)

수신측의 WINDOW_UPDATE 프레임에 맞춰서 진행함

![](https://velog.velcdn.com/images/cksgodl/post/d4ad46a4-a001-4bc6-a715-299ae3640588/image.png)

- 받는 쪽이 데이터를 처리할 때마다 WINDOW_UPDATE 프레임으로 "이만큼 더 보내도 됨"을 알려줌
- WINDOW_UPDATE의 스트림 ID가 특정 번호면 그 스트림 창, 0번이면 연결 창을 늘림 (0번은 연결 전체용이라고 했던 그 규칙)
- 받는 쪽이 느리면 업데이트가 늦게 가고, 보내는 쪽은 자연스럽게 속도를 맞춤

#### TCP의 수신윈도우와 차이점

![](https://velog.velcdn.com/images/cksgodl/post/7626f4b7-33d4-48fc-8eb0-3388eab477fe/image.png)

![](https://velog.velcdn.com/images/cksgodl/post/9687d0d2-fb07-416e-8277-c1ccc12796bb/image.png)

```
보낼 수 있는 양 = min( HTTP/2 스트림 창,
                      HTTP/2 연결 창,
                      TCP 수신 윈도우,
                      TCP 혼잡 윈도우 )
```

TCP 수신 윈도우는 커널이 연결 단위로 바이트를 조절하는 것이고, HTTP/2 흐름 제어는 라이브러리가 스트림 단위로 DATA를 조절하는 것임. 
TCP는 스트림을 구분 못 해서 하나가 막히면 전부 막히지만, HTTP/2 창은 문제 스트림만 멈추게 해줌.


> **송신 윈도우 (Send Window)**
>
• 역할: 송신 측이 ACK를 기다리지 않고 연속으로 전송할 수 있는 데이터 크기입니다.
• 구성: 이미 보냈지만 ACK를 못 받은 데이터와, 아직 안 보냈지만 바로 보낼 수 있는 데이터가 포함됩니다.
• 이동 방식: ACK를 받으면 윈도우가 오른쪽으로 이동하며 전송 가능 범위가 늘어납니다.

> **수신 윈도우 (Receive Window, rwnd)**
>
>• 역할: 수신 측이 현재 버퍼에서 추가로 받아 저장할 수 있는 데이터 양을 나타냅니다.
• 동작: 수신 측이 데이터를 읽고 처리하면 여유 공간이 늘어나 윈도우 크기가 커집니다.
• 흐름 제어: 수신 측은 TCP 헤더의 윈도우 크기 필드로 이 값을 송신 측에 알려주며, 버퍼가 가득 차 0이 되면 송신 측은 전송을 멈춥니다.

### 7.1.4 서버 푸시

![](https://velog.velcdn.com/images/cksgodl/post/001f685b-7904-45e6-9903-1be515f10d8c/image.png)

정적인 데이터의 경우 (css, style등)을 미리 보냄)

### 7.1.5 HPACK을 이용한 헤더 압축

그냥 gzip으로 압축하면 안 되나?

HTTP/2의 전신인 SPDY는 실제로 헤더를 deflate(gzip 계열) 로 압축했음.
그런데 CRIME 공격에 뚫렸음 — 공격자가 요청에 추측 문자열을 섞어 보내고, 압축된 크기가 줄어드는지 보면서 쿠키 값을 한 글자씩 알아내는 방식
그래서 HTTP/2는 헤더 전용 압축 방식 HPACK을 새로 만들었음.


### 7.1.6 SPDY와 QUIC

구글이 실험한 프로토콜

- 구글은 크롬 브라우저와 자기 서버(검색·유튜브·지메일) 를 둘 다 갖고 있음
- 그래서 새 프로토콜을 만들어 양쪽에 동시에 넣고 실제 트래픽으로 효과를 검증할 수 있었음
- 효과가 확인되면 IETF(인터넷 표준 단체)에 넘겨서 표준으로 다듬는 흐름임

![](https://velog.velcdn.com/images/cksgodl/post/64d1517f-019c-4774-9c32-17c0c5ea9781/image.png)

#### SPDY

![](https://velog.velcdn.com/images/cksgodl/post/e0900e68-0b63-41db-929e-e0f4d28a6452/image.png)

#### QUIC

![](https://velog.velcdn.com/images/cksgodl/post/445cb2fe-0f5f-4adf-8a5c-6f220f4afe9e/image.png)

HTTP/3 = HTTP의 의미 + QUIC 위에서 동작



## 7.2 Fetch API

fetch는 프로토콜이 아니라 API
- 브라우저 JavaScript에서 HTTP 요청을 보내는 표준 API
- 콜백 대신 Promise로 동작해서 async/await로 깔끔하게 씀
- 요청·응답을 Request, Response, Headers라는 객체로 다룸. 그래서 요청을 만들어 두거나, 응답을 저장·복사하는 게 자연스러움


![](https://velog.velcdn.com/images/cksgodl/post/0fe00b5d-185d-456b-a4b7-f36869e00389/image.png)

![](https://velog.velcdn.com/images/cksgodl/post/8645391f-a3cd-49a9-bcd3-2de8fe7506c6/image.png)

## 7.3 server-sent events

SSE란
서버 → 클라이언트 한 방향으로 이벤트를 계속 흘려보내는 표준 방식임
특별한 프로토콜이 아니라 평범한 HTTP 응답을 끝내지 않고 계속 이어 쓰는 것뿐

![](https://velog.velcdn.com/images/cksgodl/post/dccd1552-3d4f-4331-adc4-a79729e5cb56/image.png)


## 7.4 웹소켓

WebSocket이란
- HTTP로 시작해서, 업그레이드한 뒤 양방향 통신으로 바꾸는 프로토콜
- 업그레이드 이후에는 HTTP가 아니라 WebSocket 프레임이 오감
- 서버와 클라이언트가 아무 때나 서로 보낼 수 있음. 

![](https://velog.velcdn.com/images/cksgodl/post/0aa56c95-0870-419d-aad3-9b655ede84f0/image.png)

보통 HTTP/1.1로 시작함
- 일반적인 WebSocket(RFC 6455)은 HTTP/1.1의 Upgrade 헤더 → 101 응답으로 전환함 (4.5)
- 그런데 HTTP/2에서는 Upgrade가 금지돼 있음. 연결 하나에 여러 스트림이 섞여 흐르는데, 그 연결을 통째로 다른 프로토콜로 바꿀 수는 없기 때문

![](https://velog.velcdn.com/images/cksgodl/post/c9005be8-22e2-4398-8c86-cad8d0045f34/image.png)

#### 웹소켓의 상태

웹소켓 연결의 경우 상태 있는 연결이라 서버를 늘리기가 까다로움
- HTTP 요청은 아무 서버로나 보내도 되지만, WebSocket은 특정 서버에 연결이 붙어 있음
- 사용자 A는 서버 1에, 사용자 C는 서버 2에 붙어 있는데 서버 1에서 생긴 이벤트를 C에게 보내야 하면?
![](https://velog.velcdn.com/images/cksgodl/post/a6ea87e9-2f3e-47d0-bc45-f634c366b7a1/image.png)

서버들 사이에 Redis Pub/Sub, Kafka 같은 브로커를 두고, 이벤트를 모든 서버에 뿌린 뒤 각 서버가 자기에게 붙은 사용자에게만 전달함

채널(방)이 많아지면 Redis Pub/Sub이 클러스터 전체로 메시지를 퍼뜨리는 부담이 커져서, 채널을 샤드별로 나누는 Sharded Pub/Sub 같은 기능을 씀

## WebRTC

브라우저끼리 서버를 거치지 않고 직접 영상·음성·데이터를 주고받는 기술
- 화상회의, 음성 통화, 화면 공유, 브라우저 간 파일 전송에 쓰임
- 지금까지 본 HTTP·WebSocket은 전부 클라이언트 ↔ 서버였는데, WebRTC는 클라이언트 ↔ 클라이언트(P2P) 라는 게 결정적 차이임

![](https://velog.velcdn.com/images/cksgodl/post/f54bd617-be0c-4ff9-9d85-42659f915d37/image.png)

![](https://velog.velcdn.com/images/cksgodl/post/d2de8b12-992f-4e9c-abed-75bba614029a/image.png)

#### STUN, TURN 서버

STUN 서버는 클라이언트의 공인 주소 확인하고 연결 경로를 보내준다.

![](https://velog.velcdn.com/images/cksgodl/post/baf2ff8d-d92c-4239-8a83-70a0520c12ef/image.png)

STUN 서버는 공유기 뒤에 있는 브라우저에게 "밖에서 보면 네 주소는 이거야"를 알려주는 거울임. 그 주소를 상대에게 전해서 직접 연결을 시도하고, 그래도 안 되면 TURN이 중계함.

#### 트위치의 퇴출

- 기본 구조

![](https://velog.velcdn.com/images/cksgodl/post/565f38f9-8c41-4cca-bb8a-03cd87be36c7/image.png)

- P2P 구조 (그리드 딜리버리)

![](https://velog.velcdn.com/images/cksgodl/post/3eee63b4-ed65-4259-9e14-b483390b2199/image.png)

- 서버가 모두에게 보내는 대신, 먼저 받은 시청자가 다른 시청자에게 조각을 나눠주는 방식임

라이브 방송은 시청자마다 영상을 따로 보내서 트래픽 비용이 시청자 수에 비례함. 트위치는 한국의 트래픽 기반 망 비용을 줄이려고 WebRTC 기반 P2P 전달을 실험하고 화질을 720p로 낮췄지만, 결국 비용 문제를 이유로 2024년에 철수했음. 

![](https://velog.velcdn.com/images/cksgodl/post/1e36e219-d464-4e9d-bac7-0abaf694f1b5/image.png)

_트위치 설치 프로그램이 있었던 것 같기도한데...
_

## 7.6 웹 푸시

사이트를 닫아놔도 브라우저가 알림을 띄워주는 기능임. 스마트폰 앱 푸시 알림의 웹 버전
- SSE나 WebSocket은 페이지가 열려 있어야 받을 수 있었는데, 웹 푸시는 탭이 닫혀 있어도 도착함
- 그게 가능한 건 브라우저 회사의 푸시 서버가 중간에서 대신 받아주기 때문임

![](https://velog.velcdn.com/images/cksgodl/post/14be675b-8d6e-4870-ae7f-ff60788cd6c2/image.png)

Google Cloud Messaging, Firebase Cloud Messaging 주로 사용




