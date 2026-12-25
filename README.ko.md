# Watchless

**영상에서 다시 보고 싶은 장면을 글로 찾아보세요.** 실제 영상에서 뽑은 화면과 그때 발표자가 한 말을 나란히 정리합니다. 결과물은 오프라인에서도 열리는 HTML 파일 한 개입니다.

[English](README.md) · [예시 읽기](examples/queue/README.md) · [설치](#설치) · [CLI 사용법](docs/usage.md)

### 8초 영상으로 보는 예시

[원본 영상 받기 · MP4](examples/queue/talk.mp4?raw=true) · [요약 읽기](examples/queue/README.md) · [HTML 받기](examples/queue/index.html?raw=true)

| 00:00 · 주문 대기 | 00:05 · 대기열 포화 |
| --- | --- |
| ![빈 대기열](examples/queue/assets/0001.webp) | ![가득 찬 대기열](examples/queue/assets/0002.webp) |
| 작업자 세 명이 새 주문을 기다립니다. | 발표자는 처리 지연을 막기 위해 새 요청을 받는 속도를 낮추자고 제안합니다. |

Whisper가 ‘Q’라고 받아쓴 단어를 화면과 대조해 ‘대기열’로 정리했습니다. 원래 전사문은 HTML에서 펼쳐 볼 수 있습니다.

<details>
<summary>HTML 결과 화면 보기</summary>

[![대기열 그림과 발표자의 설명, 해당 장면으로 연결되는 핵심 요약](examples/preview.png)](examples/queue/README.md)

</details>

## 설치

[Node.js](https://nodejs.org/)와 [uv](https://docs.astral.sh/uv/), 이미지를 읽을 수 있는 에이전트가 필요합니다. YouTube 영상을 처리하려면 [Deno](https://deno.com/)도 설치하세요.

프로젝트 폴더에서 사용하는 도구에 맞는 명령을 실행하세요. 위 영상을 같은 폴더에 `talk.mp4`로 저장한 뒤 새 세션에서 예시를 실행하세요.

### Codex

```sh
npx skills add raw-anvil/watchless --skill watchless -a codex
```

```text
$watchless talk.mp4를 한국어로 정리해 줘. 대기열이 차기 전과 후를 화면과 함께 보여 줘.
```

### Claude Code

```sh
npx skills add raw-anvil/watchless --skill watchless -a claude-code
```

```text
/watchless talk.mp4를 한국어로 정리해 줘. 대기열이 차기 전과 후를 화면과 함께 보여 줘.
```

두 도구에 함께 설치하려면 `-a codex claude-code`를 쓰세요. 전역 설치는 `-g`를 추가하세요. `talk.mp4` 대신 공개 영상 URL을 넣어도 됩니다.

## 결과물 읽기

- **핵심 요약**에서 궁금한 항목을 누르면 해당 장면으로 이동합니다.
- **화면**을 누르면 크게 볼 수 있고, 음성 전사를 펼치면 시간대별 발언을 확인할 수 있습니다.
- **타임스탬프**를 누르면 해당 시점부터 원본을 재생합니다. 재생 위치 지정이 가능한 사이트에서 지원합니다.

## 지원 범위와 개인정보

공개 영상 링크, 발표 페이지에 삽입된 영상, 미디어 파일 주소와 로컬 녹화 파일을 받습니다. 사이트의 재생 방식에 따라 추출이 어려울 수 있습니다. 실시간 방송과 DRM으로 보호된 영상은 지원하지 않습니다. 자세한 내용은 [지원 범위](docs/usage.md#source-coverage)를 참고하세요.

Whisper는 처음 실행할 때 모델을 내려받고 내 컴퓨터에서 음성을 인식합니다. [에이전트](SKILL.md)가 선별한 화면과 전사문을 읽고 요약하므로 사용 중인 서비스의 데이터 처리 정책과 요금이 적용됩니다. 처리 권한이 있는 영상만 사용하고 공유 전에는 문서 내용을 확인하세요.
