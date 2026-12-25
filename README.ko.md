# Watchless

**영상에서 다시 보고 싶은 장면을 글로 찾아보세요.** 실제 영상에서 뽑은 화면과 그때 발표자가 한 말을 나란히 정리합니다. 결과물은 오프라인에서도 열리는 HTML 파일 한 개입니다.

**[▶ D2 발표 데모](https://raw-anvil.github.io/watchless/?lang=ko)** · [전체 HTML 열기](https://raw-anvil.github.io/watchless/examples/d2-go/index.html) · [설치](#설치) · [English](README.md)

[개발 실습 · 가상 인터뷰 · 산책 안내 영상과 노트 비교](https://raw-anvil.github.io/watchless/?lang=ko#compare)

### 57분짜리 기술 발표를 주제별로 읽기

[네이버 D2](https://d2.naver.com/news/9972986) · [Go를 프로젝트에 적용한다는 것은](https://www.youtube.com/watch?v=B5WKKyPkJxc) · 도경태, 김기훈 (삼성SDS) · 2017년 5월

Java 팀이 납기를 지키면서 Go를 도입할 수 있을까? 아래 화면을 누르면 해당 장면의 노트가 열립니다.

<!-- demo:start -->
| 25:50 · 커밋에서 AWS 배포까지 | 49:08 · 그래프의 2일과 발표자가 말한 3일 |
| --- | --- |
| [![Git과 Jenkins에서 시작한 화살표가 테스트와 빌드를 거쳐 AWS로 이어진다.](examples/d2-go/assets/0111.webp)](https://raw-anvil.github.io/watchless/examples/d2-go/index.html#c16) | [![리드타임 그래프의 제목에 ACT 평균 2일이 표시돼 있다.](examples/d2-go/assets/0185.webp)](https://raw-anvil.github.io/watchless/examples/d2-go/index.html#c31) |
| 커밋 하나가 테스트와 빌드를 거쳐 AWS의 실행 파일을 교체하기까지. | 슬라이드의 2일은 ACT 평균이다. 이 프로젝트에서는 릴리스까지 약 3일이 걸렸다. |
<!-- demo:end -->

### FOSDEM 2025 · 실제 발표 화면이 담긴 HTML 노트

| [Booking.com의 MySQL 8.4 전환](https://raw-anvil.github.io/watchless/examples/mysql/index.html) | [GCC의 switch 최적화](https://raw-anvil.github.io/watchless/examples/gcc/index.html) | [CLI 설계](https://raw-anvil.github.io/watchless/examples/cli/index.html) |
| --- | --- | --- |
| [![Booking.com의 MySQL 8.4 전환](examples/mysql/assets/0030.webp)](https://raw-anvil.github.io/watchless/examples/mysql/index.html) | [![GCC의 switch 최적화](examples/gcc/assets/0021.webp)](https://raw-anvil.github.io/watchless/examples/gcc/index.html) | [![CLI 설계](examples/cli/assets/0037.webp)](https://raw-anvil.github.io/watchless/examples/cli/index.html) |
| 32:23 · [English](https://raw-anvil.github.io/watchless/examples/mysql/index.en.html) · [한국어](https://raw-anvil.github.io/watchless/examples/mysql/index.html) | 18:04 · [English](https://raw-anvil.github.io/watchless/examples/gcc/index.en.html) · [한국어](https://raw-anvil.github.io/watchless/examples/gcc/index.html) | 24:54 · [English](https://raw-anvil.github.io/watchless/examples/cli/index.en.html) · [한국어](https://raw-anvil.github.io/watchless/examples/cli/index.html) |

Simon Mudd · Filip Kastl · Hartmut Obendorf · [FOSDEM 2025](https://video.fosdem.org/2025/) · [CC BY 2.0 BE](https://creativecommons.org/licenses/by/2.0/be/) · [검토 방법](docs/evaluation.md)

[Markdown](examples/d2-go/README.md) · [8초 실습 예시](https://raw-anvil.github.io/watchless/queue.html?lang=ko) · [CLI 사용법](docs/usage.md)

## 설치

[Node.js](https://nodejs.org/)와 [uv](https://docs.astral.sh/uv/), 이미지를 읽을 수 있는 에이전트가 필요합니다. YouTube 영상을 처리하려면 [Deno](https://deno.com/)도 설치하세요.

프로젝트 폴더에서 사용하는 도구에 맞는 명령을 실행하고 새 세션에서 아래와 같이 요청하세요.

### Codex

```sh
npx skills add raw-anvil/watchless --skill watchless -a codex
```

```text
$watchless https://www.youtube.com/watch?v=B5WKKyPkJxc 코드 예시, 실행 결과, 질의응답까지 주제별로 나눠 한국어 HTML로 정리해 줘.
```

### Claude Code

```sh
npx skills add raw-anvil/watchless --skill watchless -a claude-code
```

```text
/watchless https://www.youtube.com/watch?v=B5WKKyPkJxc 코드 예시, 실행 결과, 질의응답까지 주제별로 나눠 한국어 HTML로 정리해 줘.
```

두 도구에 함께 설치하려면 `-a codex claude-code`를 쓰세요. 전역 설치는 `-g`를 추가하세요. 공개 영상 URL 대신 로컬 파일 경로를 넣어도 됩니다.

## 결과물 읽기

### Go로 바꿔서 하루 더 걸렸을까?

[그래프에는 2일, 발표자의 설명에는 3일](https://raw-anvil.github.io/watchless/examples/d2-go/index.html#c31)이 나옵니다. 2일은 이 팀의 전환 전 기록이 아니라 ACT 평균입니다. 이런 차이가 판단에 어떤 영향을 주는지 7개 장면에서 짚었습니다. 발표 내용과 노트 작성자의 해석을 따로 표시합니다.

**공유용 HTML로 만들어 줘**라고 요청하면 원본 링크와 녹취를 뺀 파일을 만듭니다. 보내기 전에 화면과 글에 민감한 정보가 없는지 확인하세요. [설치 진단](docs/usage.md) · [검증 결과와 한계](docs/evaluation.md)

- **핵심 요약**에서 궁금한 항목을 누르면 해당 장면으로 이동합니다.
- **화면**을 누르면 크게 볼 수 있습니다. 개인 노트에서는 전사문도 펼쳐 볼 수 있고, D2 공개 예시에는 녹취 없이 발표 요약과 해석을 담았습니다.
- **타임스탬프**를 누르면 해당 시점부터 원본을 재생합니다. 재생 위치 지정이 가능한 사이트에서 지원합니다.

## 지원 범위와 개인정보

공개 영상 링크, 발표 페이지에 삽입된 영상, 미디어 파일 주소와 로컬 녹화 파일을 받습니다. 사이트의 재생 방식에 따라 추출이 어려울 수 있습니다. 실시간 방송과 DRM으로 보호된 영상은 지원하지 않습니다. 자세한 내용은 [지원 범위](docs/usage.md#source-coverage)를 참고하세요.

Whisper는 처음 실행할 때 모델을 내려받고 내 컴퓨터에서 음성을 인식합니다. [에이전트](SKILL.md)가 선별한 화면과 전사문을 읽고 요약하므로 사용 중인 서비스의 데이터 처리 정책과 요금이 적용됩니다. 처리 권한이 있는 영상만 사용하고 공유 전에는 문서 내용을 확인하세요.
