# Watchless

영상 링크를 주면 **실제 영상에서 뽑은 화면**에 그 구간의 음성 요약을 붙여 읽을 수 있는 문서를 만듭니다.

[예시 문서](examples/queue/README.md) · [세부 설정과 지원 범위](README.md)

## 설치

Node.js와 [uv](https://docs.astral.sh/uv/)가 필요합니다. YouTube는 [Deno](https://deno.com/)도 설치해 주세요.

```sh
npx skills add raw-anvil/watchless --skill watchless -a codex claude-code
```

새 세션에서 이렇게 요청해 보세요.

> watchless로 https://d2.naver.com/news/9972986 의 첫 번째 발표를 정리해 줘. 실제 발표 자료와 그때 발표자가 한 설명을 같이 보여 줘.

> 이 영상의 실습 부분을 한국어로 정리해 줘. 코드와 실행 결과가 나온 시점을 구분해 줘.

## 작동 방식

- 영상에서 화면이 바뀌는 지점을 찾고 비슷한 화면을 걸러냅니다. 그림을 새로 그리지 않습니다.
- Apple Silicon에서는 MLX Whisper, 그 외에는 faster-whisper로 음성을 로컬에서 전사합니다. 첫 실행 때 모델을 받습니다.
- 화면을 볼 수 있는 Codex나 Claude Code가 스크린샷과 전사문을 대조해 구간별 요약을 작성합니다. 별도 음성 인식 API 키는 필요 없지만 에이전트의 사용량과 데이터 처리 정책은 적용됩니다.
- 결과물은 오프라인 HTML과 Markdown입니다. 이미지가 포함된 `notes.zip`을 풀면 됩니다.

공개 YouTube, D2의 영상 링크, 임베드 플레이어, 직접 연결된 영상, HLS, 로컬 파일을 처리합니다. 사이트가 접근을 제한하거나 플레이어가 바뀌면 실패할 수 있습니다. 일부 네이버 TV 링크는 추출에 실패해 같은 발표의 YouTube 링크를 우선 사용합니다. 로그인 우회, DRM 해제, 실시간 방송은 지원하지 않습니다. 처리 권한이 있는 영상에만 사용하세요.
