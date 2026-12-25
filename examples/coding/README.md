# 결제 완료 주문만 세기

합성 음성으로 만든 JavaScript 실습입니다. 주문 세 건 중 취소 건을 제외한 뒤 개수와 주문 번호를 함께 확인합니다.

## [00:00:00](https://raw-anvil.github.io/watchless/examples/coding/talk.mp4#t=0) · 원본 데이터 확인

![102번 주문에 cancelled가 표시된다.](assets/0001.webp)

00:00:00 · 102번 주문에 cancelled가 표시된다.

- 세 행을 모두 세면 결제 완료 주문이 한 건 더 집계된다.

<details><summary>음성 전사</summary>

00:00:00 The order file has three rows.

00:00:02 One order was cancelled.

</details>

## [00:00:08](https://raw-anvil.github.io/watchless/examples/coding/talk.mp4#t=8) · 상태로 필터링

![콜백에서 order.status를 'paid'와 비교한다.](assets/0002.webp)

00:00:08 · 콜백에서 order.status를 'paid'와 비교한다.

- 조건을 만족하는 주문만 남긴 뒤 배열 길이를 읽는다.

<details><summary>음성 전사</summary>

00:00:08 Filter the orders by status.

00:00:10 Keep only paid orders.

</details>

## [00:00:16](https://raw-anvil.github.io/watchless/examples/coding/talk.mp4#t=16) · 출력과 기댓값 비교

![터미널 예시에 101번과 103번이 표시된다.](assets/0003.webp)

00:00:16 · 터미널 예시에 101번과 103번이 표시된다.

- 결과는 두 건이다. 잘못된 두 건을 골라도 개수는 같으므로 번호까지 확인한다.

<details><summary>음성 전사</summary>

00:00:16 Account is two.

00:00:17 Check the order numbers as well.

</details>
