# 직접 빌드하기

## 준비물
- 원본 bin/cue 두 디스크(README의 해시와 일치). 트랙을 `disc/o1_1.bin`…`disc/o2_3.bin`으로 둡니다.
- Python 3.12 이상과 `pillow numpy opencv-python capstone fonttools`, `ffmpeg`, `xdelta3`
- 글꼴: 나눔스퀘어네오·서울한강체 `.ttf`를 상위 폴더에, 갈무리 `.ttf`를 `fonts/`에
- 번역 대본 `trans/` (저장소 미포함)과 추출 과정에서 만드는 색인 `t1/*.pkl`

## 순서 (작업 폴더에서)
```
python tools/unpack.py            # 디스크와 MKD 묶음 풀기
python tools/collect.py           # 글자 그림을 모아 색인 만들기
python tools/build_mov.py         # 영상에 자막을 넣어 다시 인코딩
REL=1 python tools/build.py 12    # 글자 그림을 만들어 두 디스크의 트랙 3에 기록
python tools/putmov.py 12         # 자막 영상을 트랙 3에 기록
xdelta3 -e -f -s "원본 (Track 3).bin" "한글판 (Track 3) [KR].bin" 패치.xdelta
```

## 검수 도구
- `tools/fc.py` — Flycast를 보이지 않는 창으로 띄우고 Lua로 버튼 입력·상태 저장·스크린샷
- `tools/auto.py` — 전략 페이즈를 자동으로 넘기며 처음 보는 화면만 저장
- `tools/endrun.py` — 엔딩 문장 32종을 차례로 화면에 띄워 촬영
- `tools/dexrun.py`, `tools/mvrun.py` — 도감과 무비 리플레이 촬영
