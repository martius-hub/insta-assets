# vividvivace 인스타그램 자동화 스크립트

인스타그램 계정 vividvivace에 올리는 두 시리즈의 제작·게시 스크립트입니다.

- **에세이 캐러셀**: 스레드 @dolceconbrio의 에세이를 카드로 만들어 매일 09:30, 19:30 KST에 1건씩 게시
- **그림 읽어주는 남자**: 퍼블릭 도메인 명화를 골라 해설 캐러셀로 매일 20:00 KST 게시. 화·목·토는 같은 그림의 릴스, 일요일은 두 작품 비교 특집

이 레포의 `essay/`, `art/` 폴더에 있는 이미지가 이 스크립트들이 만든 결과물이고, 게시할 때 이미지의 공개 주소(raw URL)로 쓰입니다.

## 폴더 구성

```
scripts/
  precheck.py          게시 전 점검 (토큰 유효성, 새 스레드 글 여부)
  fetch_threads.py     스레드 @dolceconbrio 글 목록 수집
  fetch_blog_images.py 네이버 블로그 글의 첨부 이미지 내려받기
  cardlib.py           에세이·블로그 카드 생성기 (1080x1350)
  cardlib_head.py      공용 설정(폰트, 색, 그리기 함수). 다른 생성기가 읽어 씀
  make_cards.py        초기 카드 생성기 (cardlib.py 이전 버전, 참고용)
  api/
    gh_urls.py         이미지를 이 레포에 푸시하고 raw URL 목록(JSON) 작성
    publish.py         캐러셀 게시 (2~20장)
    publish_reel.py    릴스 게시 (--dry로 사전 점검만 가능)
    reel_retry.py      릴스 실패 시 10, 20, 30분 간격 재시도
  art/
    q.py               시카고 미술관 API에서 퍼블릭 도메인 회화 검색
    artcard.py         그림 읽어주는 남자 캐러셀 생성기 v2
    reel.py            같은 spec으로 릴스 mp4 생성
    sample/            spec.json, caption.txt 예시
```

## 준비

- Python 3, Pillow, ffmpeg(릴스), git, curl
- 폰트: Pretendard(Regular, Bold, ExtraBold), Noto Serif KR. 이 레포에는 넣지 않았습니다. `cardlib_head.py`의 `F` 경로에 두세요.
- 경로: 스크립트는 `/workspace/work/insta/`를 기준으로 작성돼 있습니다(`cardlib_head.py`의 `F`, `OUT`, 각 스크립트의 `exec`·`sys.path`). 다른 곳에서 쓰려면 이 경로를 바꾸세요.
- 인증
  - 인스타 게시: Instagram API with Facebook Login(graph.facebook.com v23.0)의 시스템 사용자 토큰. 스크립트에는 토큰이 없고, 실행 환경이 요청에 자동으로 붙입니다. 직접 쓰려면 `publish.py`의 요청에 `access_token`을 더하세요.
  - 이미지 업로드: 이 레포에 푸시할 수 있는 GitHub 인증

## 워크플로우 1: 에세이 캐러셀 (09:30, 19:30)

1. **점검**: `python3 precheck.py`
   - `0 NEW ...` 새 글 있음, 진행
   - `1 NONE` 새 글 없음, 종료
   - `4 TOKEN_INVALID` 토큰 무효, 게시 중단 후 토큰 재발급
   - `5 TOKEN_CHECK_FAILED` 일시 오류, 평소대로 진행
2. **원천 읽기**: `python3 fetch_threads.py` → `[{code, taken_at_kst, self_reply, text}]` (최신순). 같은 시각의 이어쓰기(self_reply)는 앞 글과 합치고, 잡담·링크·목록 글은 건너뜁니다. 실행당 1건, 하루 최대 2건.
3. **카드 만들기**: spec.json 작성 후 `python3 cardlib.py spec.json`
   ```json
   {"kind": "essay", "prefix": "e_261216", "out_dir": "/workspace/work/insta/out/261216",
    "title_lines": ["부자의 기준"], "subtitle": "",
    "paragraphs": ["첫 단락", "둘째 단락"], "ending": "마지막 문장"}
   ```
   원문은 맞춤법도 고치지 않고 그대로, 단락당 1장. `*_sheet.jpg`로 잘림을 확인하고, 넘치면 문장 경계에서 두 장으로 나눕니다.
4. **캡션**: 제목 / 핵심 한 문장(원문) / `#에세이 #짧은글 #생각 #글귀 #Martius`
5. **중복 확인**: 최근 게시물 목록에 같은 제목이 있으면 게시하지 않음
6. **업로드**: `python3 api/gh_urls.py essay/<YYMMDD>_<스레드ID> urls.json <카드 jpg들>`
7. **게시**: `python3 api/publish.py urls.json caption.txt`
8. **기록**: 상태 파일(state.json)에 게시한 스레드 ID와 퍼머링크 기록

## 워크플로우 2: 그림 읽어주는 남자 (20:00)

1. **그림 고르기**: `python3 art/q.py <검색어>` → 설명이 충분히 긴 퍼블릭 도메인 회화 목록. 최근 7회 안에 나온 작가와 이미 쓴 작품은 피하고, 계절과 맞으면 가산점. 보조 원천은 메트로폴리탄 미술관 Open Access(CC0).
2. **이미지 받기**: `https://www.artic.edu/iiif/2/<image_id>/full/1686,/0/default.jpg` (요청 헤더 `AIC-User-Agent` 필수)
3. **spec 작성** (`art/sample/spec.json` 참고)
   - `hook`: 표지 질문 한 줄(그림 속 눈에 띄는 디테일), `cover_crop`: 그 영역 [x0,y0,x1,y1], 약 1.26:1
   - `slides`: 디테일 8장 권장. 각 `crop`(약 1.42:1), `kicker`, `heading`, `body`(2~3문장, 해요체)
   - `ending`: 그림에서 끌어낸 짧은 생각 3~4줄, `credit`: 원제·연도 / 소장처, 이미지 CC0
   - 일요일 비교 특집: `image2`, `title2`, `artist_line2`를 더하고 `slides[].img`에 `"a"`/`"b"`
   - 사실은 소장처 작품 설명과 눈에 보이는 것만. 지어낸 일화·연도·인용 금지
4. **캐러셀 생성**: `python3 art/artcard.py spec.json` → 표지 / 작품 전체 / 디테일 / 오늘의 한 줄. `*_sheet.jpg`와 `OVERFLOW` 출력으로 잘림 확인
5. **캡션** (400~700자): `그림 읽어주는 남자 No.NN | 작가, 〈제목〉(연도)` / 표지 질문 / 해설 3~4단락 / 소장처, 이미지 CC0 / 해시태그
6. **업로드·게시**: `python3 api/gh_urls.py art/No.<NN> urls.json <카드들>` → `python3 api/publish.py urls.json caption.txt`. urls.json에는 번호 붙은 카드(`*_NN.jpg`)만 넣습니다(시트가 섞이면 publish.py가 거부, 종료 코드 4).
7. **릴스 (화·목·토)**: 캐러셀 게시 2분 뒤
   - `python3 art/reel.py spec.json` → `<prefix>_reel.mp4` (1080x1920, 약 20초, 무음)
   - `python3 api/gh_urls.py art/No.<NN>/reel reel_url.json <mp4>`
   - `python3 api/publish_reel.py <url> reel_caption.txt` (먼저 `--dry`로 처리 상태만 확인 가능)
   - 실패하면 바로 다시 하지 말고 `python3 api/reel_retry.py <그날 art 폴더>` (10, 20, 30분 간격 최대 3회)
   - 일요일 비교 특집은 릴스를 만들지 않습니다.

## 오류 처리

| 상황 | 처리 |
|---|---|
| 요청 한도(code 4/17/32/613, subcode 2207051) | publish.py가 최근 목록에서 같은 캡션을 찾음. 있으면 `"confirmed_via":"list"`로 성공 처리, 없으면 종료 코드 3. 5분 뒤 목록 재확인 후 1회만 재시도 |
| 토큰 무효(401, code 190) | 게시 중단, 토큰 재발급. 갱신 API는 호출하지 않음 |
| 릴스 일시 업로드 오류(2207077 등) | reel_retry.py로 간격을 두고 재시도 |
| gh_urls.py 종료 코드 3 | 폴더 규칙 밖 경로. `essay/YYMMDD_<id>`, `art/No.NN`, `art/No.NN/reel`만 허용. `dc-cards/`, `archive/`는 보호 |

## 이 레포의 폴더 규칙

- `essay/YYMMDD_<스레드ID>/` 에세이 카드
- `art/No.NN/` 그림 읽어주는 남자 카드, `art/No.NN/reel/` 릴스 영상
- `archive/blog/` 블로그 카드뉴스 보관(2026-11-07 중단)
- `dc-cards/` 별도 용도, 스크립트가 건드리지 않음
- `scripts/` 이 문서와 스크립트
