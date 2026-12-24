## 8.1 반응형 디자인

- URL 하나, HTML 하나로 스마트폰·태블릿·데스크톱 화면에 모두 맞추는 방식
- 화면 폭에 따라 CSS가 레이아웃을 바꿈.
- 겉보기엔 프론트엔드 이야기지만, "어떻게 기기별로 다른 걸 보낼 것인가" 는 2.4의 콘텐츠 협상, 2.8의 캐시와 직결되는 HTTP 이야기이기도 함

![](https://velog.velcdn.com/images/cksgodl/post/8c99648a-8fc7-4ab0-bd8a-b0ebd6bedd3e/image.png)

```html
<img src="img-960.jpg"
     srcset="img-480.jpg 480w, img-960.jpg 960w, img-1920.jpg 1920w"
     sizes="100vw"
     alt="상품 사진">
```


## 8.2 시멘틱 웹

HTML은 사람이 보기 좋게 만든 형식임. 기계(검색 엔진, SNS, AI)가 보면 이야기가 달라짐.

![](https://velog.velcdn.com/images/cksgodl/post/8f94762e-a508-495a-a471-bbe4c7e55334/image.png)


![](https://velog.velcdn.com/images/cksgodl/post/51f3c30d-2048-4976-a930-a6f9893d5346/image.png)

현재는 JSON-LD를 주로 사용

```json
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Product",
  "name": "무선 이어폰",
  "offers": { "@type": "Offer", "price": 49000, "priceCurrency": "KRW" },
  "aggregateRating": { "@type": "AggregateRating", "ratingValue": 4.5, "reviewCount": 120 }
}
</script>
```


## 8.3 오픈 그래프 프로토콜

> OGP란
>
>2010년 페이스북이 만든 규칙임. 웹 페이지를 SNS 안의 "하나의 객체" (영화, 기사, 상품…)처럼 다룰 수 있게 정보를 붙이자는 취지였음
실제로는 링크 공유 미리보기 카드의 사실상 표준이 됐음. 카카오톡, 슬랙, 디스코드, 라인, 링크드인 등이 전부 이 태그를 읽음



```html
<meta property="og:title" content="무선 이어폰 특가">
<meta property="og:description" content="오늘만 49,000원">
<meta property="og:image" content="https://example.com/earphone.jpg">
<meta property="og:url" content="https://example.com/products/42">
```

![](https://velog.velcdn.com/images/cksgodl/post/f2352c31-975f-4b3b-9f1a-3c9c2ab161ff/image.png)


- 미리보기 카드는 메신저 쪽에 캐시됨

메신저·SNS는 한 번 만든 미리보기를 자기 서버에 캐시해둠
그래서 og 이미지나 제목을 바꿔도 이미 공유된 링크의 카드는 그대로인 경우가 많음
각 서비스가 캐시 초기화 도구를 제공함 (페이스북의 공유 디버거, 카카오의 공유 디버거 등). 마케팅 페이지를 수정했는데 카드가 안 바뀌면 이걸 써야 함

## 8.4 AMP

>AMP란
>Accelerated Mobile Pages. 2015년 구글이 주도해서 만든, 모바일 웹페이지를 아주 빠르게 열리게 하기 위한 틀임
주 대상은 뉴스 기사 같은 콘텐츠 페이지였음
핵심 아이디어는 두 가지 — "느려질 수 있는 것을 규칙으로 금지" 하고, "구글 캐시에서 미리 받아두기"

![](https://velog.velcdn.com/images/cksgodl/post/2076a845-437c-47c4-b278-7e986bf891e9/image.png)

현재는 잘 안씀

- 원래 구글 검색의 "주요 뉴스" 상단 영역에 뜨려면 AMP가 필수였음.   - 그래서 언론사들이 울며 겨자 먹기로 도입했음
- 2021년 구글이 이 AMP 필수 조건을 없애고, 대신 어떤 기술로 만들었든 실제로 빠르기만 하면 되는 기준(Core Web Vitals)으로 바꿨음
그 뒤로 AMP를 접는 사이트가 많아졌음. 
- AMP가 강제하던 "빠른 페이지의 조건"이 일반 웹 표준 지표로 흡수된 셈임


## 8.8 HTTP 라이브 스트리밍에 의한 동영상 스트리밍 재생

>HLS란
>
>2009년 애플이 만든 동영상 전송 방식임
핵심은 영상을 몇 초짜리 조각 파일로 잘라서, 평범한 HTTP 다운로드로 보내는 것
특별한 스트리밍 서버나 프로토콜 없이, 지금까지 배운 HTTP·CDN·캐시만으로 동영상을 재생함
앞에서 본 트위치 같은 라이브 방송이 시청자에게 영상을 보내는 방식도 대부분 이것임

![](https://velog.velcdn.com/images/cksgodl/post/51e68a3f-4563-4916-8ccb-5ab2ea48d6e5/image.png)


재생목록 — .m3u8 파일

플레이어가 제일 먼저 받는 건 영상이 아니라 목록 파일임. 목록이 두 단계로 되어 있음.

![](https://velog.velcdn.com/images/cksgodl/post/74072d5a-9da2-41a5-961d-c861a651848a/image.png)

![](https://velog.velcdn.com/images/cksgodl/post/e8b0169e-7346-4b00-9b87-02e594fc1f5a/image.png)

화질 결정은 전부 플레이어가 함. 서버는 그냥 파일을 내줄 뿐임 

#### HLS 자체는 HTTP 위라서 TCP임

UDP를 쓰는 건 주로 화상 통화처럼 실시간 양방향인 경우임 
HLS 같은 동영상 시청은 HTTP로 조각 파일을 내려받는 방식이라, 기본적으로 TCP 위에서 동작함
단, 브라우저가 서버와 HTTP/3로 통신하면 그때는 7.1.6의 QUIC(UDP 위) 로 조각을 받음. 유튜브처럼 HTTP/3를 적극 쓰는 서비스는 시청 트래픽도 상당 부분 UDP임

![](https://velog.velcdn.com/images/cksgodl/post/eb04bd4e-1e67-4e81-9469-08c66d3d0a3f/image.png)


## 8.6 MPEG-DASH 동영상 스트리밍 재생

>DASH란
>
>Dynamic Adaptive Streaming over HTTP. 2012년에 정해진 국제 표준임
발상은 8.8의 HLS와 똑같음 — 영상을 조각 파일로 잘라 평범한 HTTP로 받고, 회선에 맞춰 화질을 바꿈
HLS가 애플 주도였다면, DASH는 여러 회사가 참여한 표준 단체가 만든 것이고, 특정 코덱에 묶이지 않는 게 특징임
유튜브, 넷플릭스 같은 대형 서비스가 브라우저·TV 앱에서 많이 씀

- MPD 파일

HLS의 .m3u8에 해당하는 게 MPD(.mpd)라는 XML 파일임. 계층 구조가 더 체계적임

![](https://velog.velcdn.com/images/cksgodl/post/875de41c-f484-4c06-ab5f-cf9bc4c5c279/image.png)

- 대부분의 브라우저는 DASH를 직접 재생하지 못함
- JavaScript 플레이어(dash.js, Shaka Player 등)가 MPD를 읽고, 조각을 fetch로 받아서, 브라우저의 미디어 소스 확장(MSE) 에 넣어주는 방식으로 재생함
- 애플 기기에서는 HLS가 기본

#### 유료 콘텐츠 보호 — DRM

넷플릭스 같은 서비스는 조각 파일을 암호화해서 보냄. 구조가 이렇게 나뉨.

![](https://velog.velcdn.com/images/cksgodl/post/1b3661a1-4c7a-4144-9af7-76d4780d6610/image.png)

조각 자체는 CDN에 공개돼 있어도, 키가 없으면 재생이 안 됨
복호화와 화면 출력이 브라우저의 보호된 영역에서 일어나서, 넷플릭스 화면을 캡처하면 검게 나오는 이유가 이것임

DRM은 완벽하게 못 뚫는 것을 목표로 하지 않음. 소프트웨어는 결국 분석될 수 있다는 걸 전제로 깔고 있음
대신 기기의 보호 수준에 따라 주는 화질을 다르게 함
- 하드웨어 보호 영역에서 복호화 (TV, 최신 스마트폰 등)	
  - 4K · 1080p 같은 최고 화질
- 소프트웨어만으로 복호화 (일부 브라우저 등)	
  - 낮은 화질로 제한

소프트웨어 방식은 과거에 뚫린 사례가 보고된 적이 있어서, 서비스들이 아예 고화질을 안 내주는 쪽으로 대응
같은 넷플릭스라도 브라우저·기기에 따라 최고 화질이 다른 이유가 이것

But 하드웨어 수준도 뚫림 
- https://binary.ninja/2026/12/10/breaking-hdcp-2x-keys-in-the-firmware.html

> 2026년 12월, AI 에이전트가 모니터 펌웨어에서 HDMI 복사 방지 기술(HDCP 2.x)의 개인 키를 추출해 4K 넷플릭스 영상을 복호화하는 데 성공한 사건이 공개되었습니다.
다만 넷플릭스 자체 서버나 핵심 DRM(Widevine, PlayReady)이 직접 해킹당한 것이 아니라, 모니터 제조사들이 펌웨어에 남긴 보안 키가 유출된 사례입니다.
> 
>• 유출 경위. 보안 연구원 쉬성 리(Xusheng Li)가 AI 에이전트를 활용해 삼성, LG, 에이수스 등 31개 브랜드 303개 모니터 모델의 펌웨어 이미지 814개를 분석하던 중, 12개의 고유한 HDCP 2.x 개인 키와 공통 상수(LC128)가 그대로 노출된 것을 발견했습니다.
• 복호화 시연. 연구원은 약 1,700달러 상당의 FPGA 개발 보드(ZCU104)에 유출된 키를 심어 모니터로 위장한 뒤, HDMI 케이블을 통과하는 4K 넷플릭스 영상을 복호화해 녹화하는 데 성공했습니다.
• 넷플릭스 DRM과의 차이. 넷플릭스 스트리밍 자체를 보호하는 Widevine이나 PlayReady 암호화가 풀린 것은 아닙니다. PC나 기기에서 모니터로 넘어가는 HDMI 케이블 구간(HDCP)의 암호화가 뚫린 것입니다.


 대형 서비스와 스포츠 중계는 영상에 눈에 안 보이는 표식을 시청자마다 다르게 심음 (포렌식 워터마크)

## 8.7 마치며

![](https://velog.velcdn.com/images/cksgodl/post/92f92e10-5b0d-4eea-89c5-f73424d8cd2d/image.png)



![](https://velog.velcdn.com/images/cksgodl/post/03444f9f-a02a-4059-98f7-5c5d540211bb/image.png)
