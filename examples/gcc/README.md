# GCC는 언제 switch를 계산식으로 바꿀까?

FOSDEM 2025 · Filip Kastl · CC BY 2.0 BE 분기가 많아도 각 case가 상수만 대입하면 GCC는 결과를 표에서 읽거나 식으로 계산할 수 있다. 예를 들어 1, 2, 4, 8처럼 간격이 벌어지는 입력도 2의 지수로 바꾸면 0, 1, 2, 3이 된다. 결과가 그 지수와 같다면 별도 표조차 필요 없다.

**해석할 때 주의할 점** 발표의 예제는 1부터 64까지의 2의 거듭제곱만 받는다. 입력 8의 결과는 3이지만 입력 3은 기본값 −1로 가야 한다. 정수 로그만 취하면 기본 분기로 가야 할 값이 정상 입력과 섞인다. 발표 예시는 유효성 검사를 전제로 한다. 질의응답에서는 점프 테이블이 더 빠르다는 설명에도 이견이 나왔다.

**노트 작성자가 제안하는 확인 방법** 직접 식으로 고치기 전에 기본 분기 결과부터 테스트하자. 같은 컴파일 옵션에서 생성된 코드와 실제 입력 분포로 잰 시간을 함께 비교해야 한다.

근거 장면 · [00:02:40](#c2) · [00:12:39](#c9) · [00:15:00](#c11)

## [00:00:00](https://video.fosdem.org/2025/k3201/fosdem-2025-4547-optimizing-switch-statements-overview-and-what-s-new.mp4#t=0) · case가 몇 개인지만으로는 부족하다

![입력 변수와 최솟값, 최댓값 사이의 빈자리를 표시했다.](assets/0007.webp)

00:00:41 · 입력 변수와 최솟값, 최댓값 사이의 빈자리를 표시했다.

- 같은 수의 case라도 최솟값과 최댓값이 멀면 표가 커진다.
- 각 값을 순서대로 비교하면 마지막에 일치하거나 하나도 맞지 않을 때 비교 횟수가 늘어난다.

<a id="c2"></a>

## [00:02:40](https://video.fosdem.org/2025/k3201/fosdem-2025-4547-optimizing-switch-statements-overview-and-what-s-new.mp4#t=160) · 두 코드의 차이는 오른쪽에 있다

![두 switch가 나란히 놓여 있다.](assets/0009.webp)

00:02:49 · 두 switch가 나란히 놓여 있다.

- 두 예제 모두 입력값이 2의 거듭제곱이다. 한쪽은 임의의 상수를, 다른 쪽은 입력의 지수를 돌려준다.
- 입력의 간격과 결과의 규칙성을 따로 봐야 두 코드가 다르게 바뀌는 이유가 보인다.

## [00:03:20](https://video.fosdem.org/2025/k3201/fosdem-2025-4547-optimizing-switch-statements-overview-and-what-s-new.mp4#t=200) · 상수 대입을 배열 조회로 바꾸기

![왼쪽 대입문을 오른쪽 표와 조회식으로 옮겼다.](assets/0010.webp)

00:03:23 · 왼쪽 대입문을 오른쪽 표와 조회식으로 옮겼다.

- 여러 분기에서 같은 변수에 상수를 넣는다면 해당 값을 모아 두고 인덱스로 읽을 수 있다.
- 빈자리가 조금 있어도 가능하지만 범위가 지나치게 넓으면 빈칸이 많아진다.

## [00:04:55](https://video.fosdem.org/2025/k3201/fosdem-2025-4547-optimizing-switch-statements-overview-and-what-s-new.mp4#t=295) · 표 안의 값도 규칙적이라면

![결과값이 일정한 폭으로 증가한다.](assets/0011.webp)

00:04:55 · 결과값이 일정한 폭으로 증가한다.

- 예제에서는 결과가 3 × i + 5여서 배열을 읽는 대신 곱셈과 덧셈으로 구할 수 있다.
- 발표자가 설명한 이 선형 변환에는 범위 중간에 빠진 case가 없어야 한다.

## [00:06:11](https://video.fosdem.org/2025/k3201/fosdem-2025-4547-optimizing-switch-statements-overview-and-what-s-new.mp4#t=371) · 실행할 코드가 다르면 비교를 나눈다

![비교 결과에 따라 아래로 갈라지는 트리가 보인다.](assets/0015.webp)

00:06:11 · 비교 결과에 따라 아래로 갈라지는 트리가 보인다.

- 중간 기준으로 후보를 나누고 남은 범위에서 다시 비교한다. 순차 비교와 달리 한 번에 여러 후보를 제외한다.

## [00:07:44](https://video.fosdem.org/2025/k3201/fosdem-2025-4547-optimizing-switch-statements-overview-and-what-s-new.mp4#t=464) · 점프 테이블에는 무엇이 들어갈까

![간접 점프가 들어간 코드가 오른쪽에 있다.](assets/0016.webp)

00:07:48 · 간접 점프가 들어간 코드가 오른쪽에 있다.

- 앞의 표는 결과값을 담았다. 점프 테이블은 실행할 코드의 위치를 담는다.
- 인덱스로 목적지를 골라 이동한다. 빈칸이 많은 범위는 이 방식에도 불리하다.

## [00:09:10](https://video.fosdem.org/2025/k3201/fosdem-2025-4547-optimizing-switch-statements-overview-and-what-s-new.mp4#t=550) · 여러 값이 같은 동작을 할 때

![여러 case가 한 블록으로 모이고 비트 배열이 표시된다.](assets/0017.webp)

00:09:13 · 여러 case가 한 블록으로 모이고 비트 배열이 표시된다.

- 이때 필요한 정보는 입력이 특정 집합에 속하는지다. 해당 위치의 비트를 켜 두면 한 비트를 검사해 판단할 수 있다.

## [00:10:26](https://video.fosdem.org/2025/k3201/fosdem-2025-4547-optimizing-switch-statements-overview-and-what-s-new.mp4#t=626) · 드문드문 있는 값을 지수로 바꾸기

![거듭제곱을 입력받던 switch 옆에 지수를 쓰는 코드가 있다.](assets/0019.webp)

00:11:30 · 거듭제곱을 입력받던 switch 옆에 지수를 쓰는 코드가 있다.

- 2의 거듭제곱에서 지수를 얻으면 연속한 번호가 된다. 그 번호로 첫 번째 예제의 결과표를 읽을 수 있다.
- 발표자는 일부 검사 코드를 슬라이드에서 생략했다고 설명한다.

> **노트 작성자의 해석**
>
> 입력 0과 3, 허용 범위를 넘는 다음 거듭제곱을 각각 넣어 보자. 세 경우 모두 원래의 기본 분기가 유지되는지 확인해야 한다.

<a id="c9"></a>

## [00:12:39](https://video.fosdem.org/2025/k3201/fosdem-2025-4547-optimizing-switch-statements-overview-and-what-s-new.mp4#t=759) · 두 번째 예제에서 표까지 사라지는 이유

![지수 변환과 선형 변환이 함께 표시된다.](assets/0021.webp)

00:12:53 · 지수 변환과 선형 변환이 함께 표시된다.

- 입력 8에서 첫 예제의 결과는 2지만 두 번째는 3이다. 두 번째 switch가 내놓던 값은 방금 구한 지수 자체다. 유효한 입력이면 결과표를 다시 읽을 이유가 없다.

## [00:13:40](https://video.fosdem.org/2025/k3201/fosdem-2025-4547-optimizing-switch-statements-overview-and-what-s-new.mp4#t=820) · if 체인에도 적용될까

- 질의응답에서 발표자는 GCC가 일부 조건문 체인을 내부적으로 switch로 바꿀 수 있다고 설명했다.
- 여기서 다룬 지수 변환은 밑이 2인 경우다. 임의의 등비수열로 넓히지는 않았다.

<a id="c11"></a>

## [00:15:00](https://video.fosdem.org/2025/k3201/fosdem-2025-4547-optimizing-switch-statements-overview-and-what-s-new.mp4#t=900) · 질의응답에서 다시 본 점프 테이블

![발표자가 점프 테이블 슬라이드로 돌아왔다.](assets/0028.webp)

00:16:47 · 발표자가 점프 테이블 슬라이드로 돌아왔다.

- 청중은 간접 점프의 실제 비용을 지적했다. 발표자도 점프 테이블을 만들 수 있어도 GCC가 비교 트리를 선택할 수 있다고 답했다.
- 이 발표에서는 두 방식의 우열을 확정할 동일 조건의 실측치를 제공하지 않았다.

[발표 화면 · FOSDEM 2025](https://video.fosdem.org/2025/k3201/fosdem-2025-4547-optimizing-switch-statements-overview-and-what-s-new.mp4) · [CC BY 2.0 BE](https://creativecommons.org/licenses/by/2.0/be/)
