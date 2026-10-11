## 4.1 통신 고속화

### 4.1.1 Keep Alive

> 문제 — HTTP/1.0은 요청 하나에 연결 하나였음

매 요청마다 TCP 3-way 핸드셰이크가 필요함. 왕복 1회(RTT)가 그냥 날아감.
Keep Alive 방식은 RTT을 줄여 비용을 절감함.

![](https://velog.velcdn.com/images/cksgodl/post/6006fc7f-55ab-4c5c-9176-e9fa492f2356/image.png)

- HTTP/1.1에서는 기본 동작이 됨. 끊고 싶을 때 Connection: close를 보냄. 기본값이 뒤집힌 것임
- TCP 슬로우 스타트 때문에 연결 초반에는 혼잡 윈도우가 작아 대역폭을 다 못 씀. 연결이 짧으면 제 속도를 내기도 전에 끝남


#### 혼잡 윈도우와 수신 윈도우

> 혼잡 윈도우(cwnd, Congestion Window)는 TCP 네트워크 통신에서 송신 측이 수신 측의 버퍼 크기와 상관없이, 네트워크의 혼잡 상태를 스스로 파악하여 데이터 전송량을 제한하기 위해 사용하는 윈도우(크기 값)

![](https://velog.velcdn.com/images/cksgodl/post/718a8d2f-3119-4295-8ce1-929e2d147447/image.png)

- 슬로우 스타트 방식
연결을 처음 맺으면 네트워크 상태를 전혀 모름. 그래서 작게 시작해서 ACK가 돌아올 때마다 늘림
초기값은 10 MSS ≈ 14KB 임 (RFC 6928)
증가 속도는 RTT마다 2배임. 지수 증가

![](https://velog.velcdn.com/images/cksgodl/post/708e7412-1260-4712-b9c2-4ce62bf2a19b/image.png)


- Slow Start는 HTTP 기능이 아니라 OS 커널의 TCP 스택

아래는 커널 설정
![](https://velog.velcdn.com/images/cksgodl/post/e858e76b-5ae5-480d-844a-d9845198bbfa/image.png)

**왜 Keep-Alive와 직결되는가**

cwnd는 연결마다 따로 관리됨. 새 연결은 항상 처음부터 다시 시작함
즉 연결을 새로 맺는 비용은 핸드셰이크 1 RTT만이 아님. 애써 키워놓은 cwnd를 버리는 것이 더 큰 손실임
Keep-Alive로 연결을 유지하면 이미 커진 cwnd를 그대로 재사용함. 두 번째 요청부터는 처음부터 빠르게 나감

#### HTTP의 고속화 기법은 전부 "우회책"이었음

HTTP는 TCP를 제어할 수 없으므로, TCP를 적게 쓰는 방향으로만 최적화할 수 있었음.

![](https://velog.velcdn.com/images/cksgodl/post/a00cc0e9-7eec-4d0f-a678-96d4c2ec948b/image.png)

### 4.1.2. 파이프라이닝

>"아메리카노, 라떼, 모카 주세요"라고 한 번에 다 주문

기다리는 횟수가 한 번으로 줄어서 훨씬 빨라질 것을 고려
Keep-Alive가 "연결을 재사용"하는 것이라면, 파이프라이닝은 "재사용하는 연결을 쉬지 않고 쓰는" 것임

![](https://velog.velcdn.com/images/cksgodl/post/5a8c01fd-bacb-46bb-aea1-bb5da84b2d79/image.png)

그러나 실패

![](https://velog.velcdn.com/images/cksgodl/post/072a1cc7-68b2-4281-b58e-d73efc4ad4a5/image.png)

HTTP/2에서 스트림이라는 형태로 다시 태어남

![](https://velog.velcdn.com/images/cksgodl/post/c5b2587b-3664-4756-888a-1818541aec8d/image.png)

#### 레디스에서의 파이프라이닝

같은 원리가 Redis 파이프라이닝에서는 성공함
명령 여러 개를 응답 기다리지 않고 연달아 보내고, 응답을 순서대로 받음. 구조가 HTTP 파이프라이닝과 완전히 같음

**1000개 명령을 순차로 보내면 1000 RTT, 파이프라인으로 보내면 사실상 1 RTT임**

- 같은 원리인데 왜 Redis에서는 성공했나 — 실패 요인이 전부 없기 때문

HTTP 파이프라이닝의 실패 요인이 Redis에서는 없음

![](https://velog.velcdn.com/images/cksgodl/post/7465d0db-f6ef-4cc6-882c-9ff033291589/image.png)

- 즉 파이프라이닝은 환경을 통제할 수 있고 처리 시간이 균일할 때 강력한 기법임. 인터넷 전체라는 통제 불가능한 환경에서 실패했을 뿐
- Lettuce 같은 Redis 클라이언트는 자동 파이프라이닝을 기본으로 함. 여러 스레드의 명령을 하나의 연결에 모아 연달아 보냄


## 4.2 전송 계층 보안(TLS)

TLS가 지키는 세 가지
HTTP는 평문이라 세 가지가 무방비 상태임. TLS는 이걸 각각 다른 암호 부품으로 막음.

> HTTPS = HTTP + TLS입니다. HTTP 자체는 그대로이고, 그 아래에 보안 층이 하나 더 들어감
  
![](https://velog.velcdn.com/images/cksgodl/post/910b26d4-0364-4022-a60a-b1832a8c7bd6/image.png)

### 암호키를 어떻게 나눠 갖나

암호화 방식은 두 가지가 있다.

- 대칭키: 잠그는 열쇠와 여는 열쇠가 같음. 빠름. 그런데 처음 만난 상대에게 열쇠를 어떻게 안전하게 전달하느냐가 문제임. 열쇠를 엽서로 보내면 의미가 없음
- 비대칭키(공개키): 누구나 잠글 수 있는 자물쇠(공개키)를 뿌리고, 여는 열쇠(개인키)는 나만 가짐. 열쇠 전달 문제는 없지만 느림

![](https://velog.velcdn.com/images/cksgodl/post/9444f8d8-5366-4310-ae78-8b89cb333fd9/image.png)


**TLS는 두 방식을 섞어 쓴다.**

> 처음에만 비대칭키 방식으로 "이번 대화용 대칭키"를 안전하게 합의하고, 실제 데이터는 빠른 대칭키로 암호화

![](https://velog.velcdn.com/images/cksgodl/post/7585c74d-8288-4fb4-9a67-aade2e5129b6/image.png)

![](https://velog.velcdn.com/images/cksgodl/post/d6675b0b-bb87-496a-97ff-e3027740a6db/image.png)

#### 상대가 진짜 서버인가

메모에서 놓치기 쉬운 지점임. 키 합의 자체는 상대가 누군지 보장하지 않음.

그래서 서버는 자기가 보낸 섞은 값에 개인키로 서명하고, 클라이언트는 인증서의 공개키로 그 서명을 검증함
즉 키 합의는 ECDHE가, 상대 확인은 인증서와 서명이 맡는 분업 구조임. 둘 중 하나만 있으면 TLS가 성립하지 않음


---

아래는 TLS 1.3 예시

![](https://velog.velcdn.com/images/cksgodl/post/5d31c77a-ed57-40a9-afdc-5118e7846614/image.png)


- 1.3의 핵심 개선은 클라이언트가 첫 인사에 키 공유 값을 미리 실어 보내는 것임. 서버가 응답하는 시점에 이미 키가 합의됨
- 브라우저·OS에는 루트 인증서가 처음부터 내장돼 있음
- 서버 운영자는 미리 CA에 공개키와 도메인을 제출(CSR) 함
- CA는 그 도메인의 진짜 주인인지 확인하고, 서명한 인증서를 발급해 줌
- 개인키는 서버만 보관함. CA에도 안 넘김

![](https://velog.velcdn.com/images/cksgodl/post/93351c7a-2f0b-4080-9d6e-2a56943a9106/image.png)

> SNI(Server Name Indication, 서버 이름 표시)는 TLS(전송 계층 보안) 프로토콜의 확장 기능으로, 클라이언트가 서버에 접속할 때 연결하려는 도메인 이름을 미리 알려주는 기술입니다.

> ALPN(Application-Layer Protocol Negotiation, 응용 계층 프로토콜 협상)은 TLS(전송 계층 보안) 핸드셰이크 과정에서 클라이언트와 서버가 어떤 응용 계층 프로토콜을 사용할지 추가적인 왕복 통신(Round-trip) 없이 안전하게 결정하도록 돕는 TLS 확장 기능입니다 (RFC 7301)



#### CA란?

CA는 "이 사이트 주인 맞다"고 보증해주는 회사·단체이고, 돈이나 공익이나 자기 서비스 때문에 이 일을 함.
그리고 그 CA들을 믿을지 말지는 브라우저·OS 회사가 최종 결정함.

![](https://velog.velcdn.com/images/cksgodl/post/b7d7cc3f-ee1b-4eb7-a1c0-f1fcbc972ed0/image.png)


### TLS와 Keep Alive 통신의 고속화

![](https://velog.velcdn.com/images/cksgodl/post/13d8b4b5-a5fd-4cfd-a4af-3e41753647a1/image.png)


## 4.3 PUT 메서드와 DELETE 메서드의 표준화 

![](https://velog.velcdn.com/images/cksgodl/post/abdc1e7e-e6df-46c5-b3ec-b1b853565a57/image.png)

![](https://velog.velcdn.com/images/cksgodl/post/e9087693-f0e6-49d6-992f-fa11e6295cd1/image.png)

## 4.4 OPTIONS, TRACE, CONNECT 메서드 추가

![](https://velog.velcdn.com/images/cksgodl/post/fe3bab9f-093f-431f-a2df-9310eebf29bc/image.png)

![](https://velog.velcdn.com/images/cksgodl/post/5f516b5f-5af2-4ca6-860b-0ce707d9bb20/image.png)

## 4.5 프로토콜 업그레이드

같은 연결로 다른 프로토콜로 갈아타기
- HTTP로 대화를 시작했다가, 같은 TCP 연결을 그대로 쓰면서 다른 프로토콜로 전환하는 기능임
- HTTP/1.1에서 추가됨

![](https://velog.velcdn.com/images/cksgodl/post/4bd24c4d-db0b-4609-9f73-99fb37eb84e7/image.png)

## 4.6 가상 호스트 지원

HTTP/1.1의— Host 헤더 필수
```
GET /index.html HTTP/1.1
Host: a.com          ← "a.com 사이트로 온 요청이에요"
```

- 1.1은 Host 헤더를 필수로 만들었음. 없으면 서버가 400 Bad Request로 거절함
- 서버는 이 값을 보고 어느 사이트로 보낼지 결정함
- 이렇게 IP 하나로 여러 사이트를 운영하는 걸 가상 호스트(virtual host) 라고 부름

![](https://velog.velcdn.com/images/cksgodl/post/7f12391b-0393-4e63-a6c6-8fbe7413388f/image.png)

![](https://velog.velcdn.com/images/cksgodl/post/b8229b6d-c4ff-448d-a24b-70ec900e5f0f/image.png)


## 4.7 청크

바디가 어디서 끝나는지 어떻게 알리나
- HTTP/1.0은 연결을 끊는 것으로 바디의 끝을 알렸음
- 1.1에서 Keep-Alive가 기본이 되자 연결을 안 끊으니 이 방법을 못 씀
- 대신 Content-Length로 "바디는 몇 바이트"라고 미리 알려줘야 함
- 그런데 크기를 미리 모르는 경우가 많음 — DB에서 읽으면서 바로 내보내는 응답, 실시간 압축, 끝이 정해지지 않은 스트림 등
   - 전체 크기는 몰라도 지금 보낼 조각의 크기는 알 수 있음
   - 그래서 조각마다 길이를 앞에 붙여서 보내고, 마지막에 길이 0짜리 조각으로 끝을 알림

![](https://velog.velcdn.com/images/cksgodl/post/5aa0adf6-6d43-4522-8812-03a03bbfa99e/image.png)

![](https://velog.velcdn.com/images/cksgodl/post/5649c87e-a35b-43a3-8cba-fb3325574e8d/image.png)

## 4.8 바디 전송 확인

문제 — 다 보내고 나서야 거절당함을 알게 됨

1GB짜리 파일을 업로드하는 상황을 생각해보면 이럼.

- 클라이언트가 헤더와 함께 1GB를 열심히 다 보냄
- 서버가 그제야 헤더를 보고 "로그인 안 됐네"(401) 또는 "너무 크네"(413)라고 거절함
- 1GB 전송이 통째로 헛수고가 됨. 시간도 대역폭도 다 날아감

서버는 사실 헤더만 보고도 거절할지 알 수 있었음. 그래서 HTTP/1.1은 "헤더만 먼저 보내서 허락받고, 그다음에 바디를 보내는" 방법을 만들었음.

![](https://velog.velcdn.com/images/cksgodl/post/6a926a92-be6f-4635-86af-9a05c1dd9f78/image.png)

![](https://velog.velcdn.com/images/cksgodl/post/d7be0aae-083c-490a-98c9-e88a362c8ffe/image.png)

![](https://velog.velcdn.com/images/cksgodl/post/7adc9ef8-b7cc-4e42-a529-553f91ffd93d/image.png)



