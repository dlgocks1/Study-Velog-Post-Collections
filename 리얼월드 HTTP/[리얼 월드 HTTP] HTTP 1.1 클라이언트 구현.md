## 6.1 Keep Alive

바디를 다 읽어야 함

![](https://velog.velcdn.com/images/cksgodl/post/ebbf39d7-1ffd-4a84-8ada-3bc860e8c177/image.png)

- 프로토콜 관점 — "연결을 재사용하면 핸드셰이크를 아낀다"
- 클라이언트 구현 관점 — "그럼 클라이언트는 연결을 어디에 보관했다가 어떻게 다시 꺼내 쓰나"

답은 커넥션 풀임. 다 쓴 연결을 바로 닫지 않고 창고에 넣어뒀다가 다음 요청 때 꺼내 씀

![](https://velog.velcdn.com/images/cksgodl/post/74b21e15-2844-4280-982e-3705ced9989c/image.png)

## 6.2 TLS

### 6.2.1 인증서 만들기

![](https://velog.velcdn.com/images/cksgodl/post/c1920f25-99d2-44f8-bdb3-1d3aea7b9617/image.png)

### 비밀키를 만들기 위한 OpenSSL?

> OpenSSL = TLS와 암호 기능을 구현한 오픈소스 소프트웨어

![](https://velog.velcdn.com/images/cksgodl/post/397d8f2b-92e2-49f1-a0a0-95d9371b0804/image.png)

- 보통 인증서는 위의 CA가 서명해줌 (서버 인증서 ← 중간 CA ← 루트 CA)
- 책에서는 개인키로 자기 인증서에 서명함. 이게 자체 서명임

![](https://velog.velcdn.com/images/cksgodl/post/b3ca5e3d-b00d-47de-b97b-142c62f9a353/image.png)

![](https://velog.velcdn.com/images/cksgodl/post/b6f28089-f8b5-42cc-89e8-73c103d826be/image.png)

- ② 서버가 신분증 제시	server.crt	"나는 localhost이고, 내 공개키는 이것" — 그대로 전송
- ② 서버가 즉석 사인	server.key	지금까지의 대화 기록에 서명. 키 자체는 전송 안 함
- ③ 도장 확인	ca.crt	server.crt에 찍힌 CA 서명이 진짜인지 검증
- ③ 사인 확인	server.crt 안의 공개키	서버의 즉석 사인이 맞는지 검증 → 개인키를 가진 진짜 주인임을 확인
- ③ 이름 확인	server.crt 안의 SAN	접속한 주소(localhost)와 일치하는지
- ④⑤ 암호화	파일 안 씀	접속할 때마다 새로 만든 임시 키로 대칭키 계산

![](https://velog.velcdn.com/images/cksgodl/post/21ab8447-4de8-4c28-923a-faea9f00849f/image.png)

![](https://velog.velcdn.com/images/cksgodl/post/b0fa9430-3e09-4461-bf0f-0b3c7772eee8/image.png)

- 개인키를 가진 사람만 서명을 만들 수 있음
- 공개키로는 누구나 그 서명이 진짜인지 확인할 수 있음
- 내용이 바뀌면 서명이 안 맞음
> #### TLS에 대입하면
CA가 서버 인증서에 자기 개인키로 서명해둠 
내 컴퓨터에는 CA의 공개키(ca.crt)가 미리 들어 있음
접속하면 내 컴퓨터가 그 공개키로 도장이 진짜인지 확인함

#### 클라이언트의 ca.crt 

브라우저의 경우 기본적으로 가지고 있다. 

![](https://velog.velcdn.com/images/cksgodl/post/9e0bbdf8-da9d-4ee7-8a36-a6325313bfc1/image.png)

## 6.3 프로토콜 업데이트 

![](https://velog.velcdn.com/images/cksgodl/post/a9caf1a1-674c-45a5-a449-6a11195d93a7/image.png)

클라이언트
- TCP 연결을 직접 열고, 업그레이드 요청을 써서 보낸 뒤, 응답이 101인지 확인하고, 그 연결로 새 프로토콜 대화를 시작함

서버	
- 요청에 Upgrade 헤더가 있는지 확인하고, 연결을 가로채서(Go의 Hijack) 101 응답을 직접 써 보낸 뒤, 그 연결로 새 프로토콜 대화를 시작함
- 책에서는 MyProtocol이라는 가짜 프로토콜로 업그레이드해서 몇 마디 주고받는 예제를 만듦
- 요점은 “101을 주고받은 순간부터 그 연결은 그냥 TCP 소켓” 이라는 것임

로챈 뒤에는 라이브러리가 해주던 걸 전부 직접 해야 함
연결을 넘겨받으면 책임도 같이 넘어옴.

이 방식은 평소엔 라이브러리가 해주던 걸 직접 해야 함
- 타임아웃 관리	
- 연결 닫기	
- 죽은 연결 감지	
- 에러 응답
   - HTTP 상태 코드가 없으니 프로토콜 자체 방식으로 알려야 함

업그레이드된 연결은 오래 살아 있는 경우가 많아서, 닫는 걸 빠뜨리면 연결과 스레드(또는 메모리)가 계속 쌓임

## 6.4 청크 

![](https://velog.velcdn.com/images/cksgodl/post/a23da9db-fdaf-48a0-86ef-a516891744a2/image.png)


청크는 라이브러리가 알아서 풀어줌

`5\r\nhello\r\n` 같은 형식을 직접 해석할 필요는 없음. Go든 Kotlin이든 HTTP 라이브러리가 자동으로 벗겨서 내용만 넘겨줌
개발자가 정할 건 "어떻게 읽느냐" 하나임

![](https://velog.velcdn.com/images/cksgodl/post/cf7ada2d-cf38-46c1-b2ff-8937679e708e/image.png)

## 6.5 원격 프로시져 호출 


![](https://velog.velcdn.com/images/cksgodl/post/00ac104b-e490-478a-b518-8575118388b9/image.png)

![](https://velog.velcdn.com/images/cksgodl/post/f62e3e50-8adf-4d8e-b05a-7f575dd56dd3/image.png)

```
POST /rpc HTTP/1.1
Content-Type: application/json

{"method": "Calculator.Multiply", "params": [{"A": 4, "B": 5}], "id": 1}

---

{"id": 1, "result": 20, "error": null}
```

- 서버는 시작할 때 "이 이름으로 호출이 오면 이 함수를 실행한다" 는 표를 만들어둠 (등록)
- 요청이 오면 method 문자열을 표에서 찾아 함수를 실행하고, 결과를 JSON으로 돌려줌

> 코덱을 갈아 끼울 수 있다는 게 구조적 포인트임. 같은 함수를 JSON으로도, 바이너리 형식으로도 내보낼 수 있음. gRPC의 Protobuf도 같은 자리에 들어가는 부품임


But "문자열 이름으로 호출"의 약점 

`"Calculator.Multiply"`를 `"Calculator.Multipy"`로 오타 내도 컴파일은 통과함. 실행해봐야 "그런 메서드 없음" 에러가 남
인자 타입이 틀려도 마찬가지로 실행 시점에야 드러남

### gRpc의 경우

![](https://velog.velcdn.com/images/cksgodl/post/ec32cabc-d523-4ee7-bb4d-6f13a648ef15/image.png)

![](https://velog.velcdn.com/images/cksgodl/post/8356c92b-d8b4-48d3-a546-a40b9614138a/image.png)

- gRPC — .proto 파일

```proto
service Calculator {
  rpc Multiply (MultiplyRequest) returns (MultiplyReply);
}
message MultiplyRequest { int32 a = 1; int32 b = 2; }
message MultiplyReply   { int32 result = 1; }
```
- REST — OpenAPI 문서 (핵심만)

```yaml
paths:
  /multiply:
    post:
      requestBody: { a: integer, b: integer }
      responses:  { 200: { result: integer } }
```

컴파일 타임에 오류를 알 수 있도록 `.poroto` 제공

