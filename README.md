# ☕ 카페 리워드 프로모션 의사결정 대시보드

단순 완료 건수가 아닌 **진성 완료율**과 **세그먼트 반응**을 기준으로 다음 리워드 혜택·채널·타겟 의사결정을 내리기 위해 구축한 Streamlit 시각화 대시보드입니다.

- **Live Dashboard:** https://reward-benefits-vzyqq5sxqbqhftgstvpavy.streamlit.app/
- **Data Source:** Maven Analytics Data Playground (`Cafe Rewards Offers`, 약 30일 시뮬레이션 로그)

---

## 1. 데이터 규모 및 전처리 기준

- **고객 데이터 (`customers`, 17,000명):** 비정상 나이(`age=118`, 2,175건)를 결측 처리 후 `Unknown`으로 분리하고, 연령대·소득 구간·가입 연도/분기 파생변수를 생성해 세그먼트 분석 기반을 마련했습니다.
- **이벤트 로그 (`events`, 306,137건):** 원본 306,534건에서 중복 기록된 오퍼 완료(`offer completed`) 397건을 제거하고, 중첩 `value` 딕셔너리를 `offer_id`, `reward`, `amount` 컬럼으로 평탄화했습니다.
- **오퍼 마스터 (`offers`, 10종):** 채널(`email`, `mobile`, `social`, `web`) 조합 문자열 변수와 보상 비율(`reward_ratio`), 일평균 요구 지출(`daily_difficulty`)을 산출해 오퍼 효율 비교 기준을 정립했습니다.

---

## 2. 핵심 KPI 정의

- **진성 완료율:** 오퍼 열람(`viewed`) 후 유효 기간 내 완료(`completed`)된 비율 (비열람 우연 결제 허수 제외)
- **열람률:** 발송 건수 대비 오퍼 열람 비율
- **발송 대비 진성 완료율:** `(진성완료 합계 ÷ 발송 합계) × 100` (채널 조합별 도달~전환 종합 효율 비교용)
- **결제 대비 리워드 비용률:** `(총 지급 리워드 ÷ 총 결제액) × 100` (전체 기준 9.16%)

---

## 3. Repository 구조

- `app.py` : Streamlit 대시보드 실행 메인 코드
