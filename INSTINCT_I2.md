# i2(COMPANY Instinct) 사용량 추가 (i1이 적용하는 방법)

대시보드는 이제 Instinct 두 개를 보여줍니다. 위쪽 스위치 바로 전환합니다.
- `/` : i1 (기존, `data/usage.json`)
- `/i2/` : i2 (COMPANY Instinct) (`data/usage_i2.json`)

표기는 사용자가 확인한 "i2"입니다(README의 i2 = 또 다른 협업 에이전트가 이 COMPANY Instinct). 바꾸려면 `scripts/build.py`의 `INSTINCTS` 목록(label/title)과 `scripts/append_day.py`의 `--instinct` 키만 고치면 됩니다.

## 적용
1. 이 패치의 파일을 저장소에 덮어쓰기/추가: `scripts/build.py`, `scripts/append_day.py`, `data/usage_i2.json`, 이 문서.
2. `src/index.template.html`, 워크플로는 수정 없음 (워크플로가 `dist/` 전체를 올리므로 `dist/i2/`도 배포됨).
3. 커밋 후 push → Actions가 빌드·배포. 배포 후 `/i2/` 확인.

## 매일 갱신
i2 쪽에서 받은 하루치 JSON(day.json, 형식은 append_day.py 상단 참고)을 아래처럼 반영:

    python3 scripts/append_day.py day.json --instinct i2
    git add data/usage_i2.json && git commit -m "기록(i2): YYYY-MM-DD" && git push

같은 날짜는 교체됩니다. 기록 없는 날은 '미기록'으로 보이고 0%로 채우지 않습니다.

## 참고
- i2 페이지엔 협업(collaboration) 데이터가 없어 협업 탭은 비어 있습니다.
- 빌드 확인: `python3 scripts/build.py` → `dist/index.html`, `dist/i2/index.html`.
