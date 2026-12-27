# 기동전사 건담 기렌의 야망 지온의 계보 드림캐스트 한글패치

드림캐스트 일본판 **기동전사 건담 기렌의 야망 지온의 계보(機動戦士ガンダム ギレンの野望 ジオンの系譜, T-13305M)**용 비공식 한국어 패치입니다. 디스크 1(연방 편)과 디스크 2(지온 편) 두 장을 모두 옮겼습니다.

- **문장:** 이벤트·작전 회의·외교·전투 대사, 병기 개발 제안과 설명, 인물·병기 도감, 특별 플랜, 도움말, 시스템 안내, 엔딩 문장 32종, 스태프롤을 모두 직접 번역했습니다.
- **글자 그림:** 이 게임은 대사를 포함한 거의 모든 글이 글꼴이 아니라 그림으로 들어 있습니다. 대사·설명·이름 그림 전부를 한글로 다시 그려 넣었습니다.
- **메뉴·명판:** 메뉴 단추, 명판, 리스트 머리글, 페이즈 표시, 부제 카드를 원본 글자의 위치와 크기에 맞춰 다시 그렸습니다.
- **동영상:** 대사가 있는 이벤트 영상 42편에 한글 자막을 넣었습니다. 음성은 원본 그대로입니다.
- **타이틀:** 원래 로고를 가리지 않도록 로고 아래에 작은 한글 제목을 넣었습니다.

현재 배포판은 **v1.0 (2026-12-27)**입니다.

[패치 다운로드](https://github.com/snake759494/gihren-no-yabou-zeon-no-keifu-dc-korean-patch/releases/latest) · [기술 설명](docs/TECHNICAL.md) · [재빌드](docs/BUILD.md) · [변경 기록](CHANGELOG.md) · [권리 안내](RIGHTS.md)

![타이틀](docs/images/01_title.png)

릴리즈에 첨부한 파일은 디스크별 한글패치 **Gihren_Zeon_no_Keifu_DC_KR_v1.0_Disc1.xdelta**, **Gihren_Zeon_no_Keifu_DC_KR_v1.0_Disc2.xdelta** 두 개입니다. 각 디스크의 트랙 3에 적용합니다.

저장소에는 제작 소스만 공개합니다. 원본·패치된 디스크 이미지, 게임에서 추출한 파일, 일본어 원문과 번역 대본, 글꼴 파일, 외부 실행 파일은 넣지 않았습니다. GitHub가 자동으로 만드는 Source code ZIP/TAR는 저장소 소스를 압축한 것이며, 게임 파일이 아닙니다.

## 게임 소개 및 대상 버전

『기동전사 건담 기렌의 야망 지온의 계보』는 반다이가 2000년에 드림캐스트로 발매한 전략 시뮬레이션 게임입니다. 지구연방군의 레빌 장군이나 지온 공국의 기렌 자비가 되어 자금·자원·기술을 관리하고, 모빌슈트를 개발·생산해 1년전쟁을 지휘합니다. 전쟁이 끝나면 그 결과를 이어받은 제2부에서 티탄즈·에우고·액시즈·델라즈 플리트·정통 지온·신생 지온·네오 지온 등 여러 세력의 이야기가 갈라집니다.

이 패치는 **일본판 Redump 덤프(bin/cue, 디스크마다 트랙 3개)**에 맞춰 만들었습니다. 파일 이름보다 아래 표의 크기와 해시가 맞는지가 중요합니다.

## 적용할 원본

제품 번호 T-13305M, 수정되지 않은 일본판 bin/cue.

| 항목 | 값 |
| --- | --- |
| **디스크 1 (연방 편)** | |
| 대상 파일 | `Kidou Senshi Gundam - Gihren no Yabou - Zeon no Keifu (Japan) (Disc 1) (Earth Federation Disc) (Track 3).bin` (1,185,760,800 바이트) |
| **원본 트랙 3 MD5** | `824455ae1d2c8fdc90bc80bac46b787b` |
| 원본 트랙 3 SHA-1 | `a91a207e7de986d359c5527663ee5717ac054e85` |
| 원본 트랙 3 SHA-256 | `86bb2541965e7adc77ee40327aa258c0e255affdf457621396c6e655fbb4bd31` |
| 패치 파일 | `Gihren_Zeon_no_Keifu_DC_KR_v1.0_Disc1.xdelta` (365,191,767 바이트) |
| xdelta SHA-256 | `3081838e22c79bb182d5dcaa7e71271c25e28e6466398c7442a2a4cb7ced9bf6` |
| 적용 결과 트랙 3 크기 | 1,185,760,800 바이트 |
| 적용 결과 트랙 3 MD5 | `c93d4490236427a3f737fc21812e986b` |
| 적용 결과 트랙 3 SHA-1 | `0e3b4e57425f2c899453ed18e3c4625f681166d0` |
| 적용 결과 트랙 3 SHA-256 | `772843010a626b5a12b7c2eb772d568e077159642048deaee853216a12a86223` |
| **디스크 2 (지온 편)** | |
| 대상 파일 | `Kidou Senshi Gundam - Gihren no Yabou - Zeon no Keifu (Japan) (Disc 2) (Zeon Disc) (Track 3).bin` (1,185,760,800 바이트) |
| **원본 트랙 3 MD5** | `58851ddd4ff7ba10cc2623e598c3aaa7` |
| 원본 트랙 3 SHA-1 | `54eccf120e9a91fd9608f94ce289a9c5cae6fe5f` |
| 원본 트랙 3 SHA-256 | `2cc9509ae42078245b3097b32b1c0ea07da4d158081e4aeb09fd3acd51fe11ae` |
| 패치 파일 | `Gihren_Zeon_no_Keifu_DC_KR_v1.0_Disc2.xdelta` (370,901,537 바이트) |
| xdelta SHA-256 | `30173415535c5cc49848c379927892ddd64b7258385ee6366020f510d9e7a17b` |
| 적용 결과 트랙 3 크기 | 1,185,760,800 바이트 |
| 적용 결과 트랙 3 MD5 | `038c62ab2398db271aeffabd463a5691` |
| 적용 결과 트랙 3 SHA-1 | `48fb2ef44a6096ed40b0aa11b2f5254f7ec3aac0` |
| 적용 결과 트랙 3 SHA-256 | `9a922778f2f7a93fe2e2b4a077e7053bbdc3bafc08d3451b39d81fa158ed7013` |

트랙 1·2는 바꾸지 않습니다. 원본 게임 파일은 사용자가 직접 준비해야 합니다.

## 패치 적용 방법

### 1. 해시 확인

```powershell
Get-FileHash -Algorithm MD5 -LiteralPath '.\Kidou Senshi Gundam - Gihren no Yabou - Zeon no Keifu (Japan) (Disc 1) (Earth Federation Disc) (Track 3).bin'
Get-FileHash -Algorithm MD5 -LiteralPath '.\Kidou Senshi Gundam - Gihren no Yabou - Zeon no Keifu (Japan) (Disc 2) (Zeon Disc) (Track 3).bin'
```

위 표와 다르면 적용을 중단하세요. CHD로 갖고 있다면 먼저 `chdman extractcd`로 bin/cue를 풀어야 합니다.

### 2. xdelta UI로 적용

1. 릴리즈에서 xdelta 파일 두 개를 받습니다.
2. xdelta3 패치를 지원하는 도구에서 **Apply Patch** 기능을 엽니다.
3. **Patch**에는 `Gihren_Zeon_no_Keifu_DC_KR_v1.0_Disc1.xdelta`을, **Source File**에는 `Kidou Senshi Gundam - Gihren no Yabou - Zeon no Keifu (Japan) (Disc 1) (Earth Federation Disc) (Track 3).bin`을 선택합니다.
4. **Output File**에는 `Kidou Senshi Gundam - Gihren no Yabou - Zeon no Keifu (Japan) (Disc 1) (Earth Federation Disc) (Track 3) [KR].bin`을 지정합니다.
5. 디스크 2도 같은 방법으로 `Gihren_Zeon_no_Keifu_DC_KR_v1.0_Disc2.xdelta`를 적용합니다.

### 명령줄로 적용

```powershell
.\xdelta3.exe -d -s '.\Kidou Senshi Gundam - Gihren no Yabou - Zeon no Keifu (Japan) (Disc 1) (Earth Federation Disc) (Track 3).bin' '.\Gihren_Zeon_no_Keifu_DC_KR_v1.0_Disc1.xdelta' '.\Kidou Senshi Gundam - Gihren no Yabou - Zeon no Keifu (Japan) (Disc 1) (Earth Federation Disc) (Track 3) [KR].bin'
.\xdelta3.exe -d -s '.\Kidou Senshi Gundam - Gihren no Yabou - Zeon no Keifu (Japan) (Disc 2) (Zeon Disc) (Track 3).bin' '.\Gihren_Zeon_no_Keifu_DC_KR_v1.0_Disc2.xdelta' '.\Kidou Senshi Gundam - Gihren no Yabou - Zeon no Keifu (Japan) (Disc 2) (Zeon Disc) (Track 3) [KR].bin'
```

### 3. cue 파일 만들기

원본 `.cue`를 복사해 이름 끝에 ` [KR]`을 붙이고, 안의 `(Track 3).bin`을 `(Track 3) [KR].bin`으로 바꿉니다. 트랙 1·2는 원본 파일을 그대로 씁니다.

### 4. 게임 실행

만들어진 `[KR].cue`를 **Flycast**에서 엽니다.

## 스크린샷

| | |
| --- | --- |
| ![연방 편: V작전 제안](docs/images/02_dialog1.png) | ![지온 편: 샤아 아즈나블](docs/images/03_dialog2.png) |
| ![이벤트 영상 한글 자막](docs/images/04_movie1.png) | ![이벤트 영상 한글 자막](docs/images/05_movie2.png) |
| ![전략 메뉴](docs/images/06_menu.png) | ![군 정보](docs/images/07_info.png) |
| ![병기 능력](docs/images/08_unit.png) | ![전술 화면: 반격과 방어](docs/images/09_battle.png) |
| ![메카닉 도감](docs/images/10_mechanic.png) | ![인물 도감](docs/images/11_character.png) |
| ![제2부 부제 카드](docs/images/12_part2.png) | ![엔딩](docs/images/13_ending.png) |
| ![스태프롤](docs/images/14_staff.png) |

## 번역하지 않은 부분

- 일본어 음성(이벤트 영상은 자막으로 옮겼습니다)
- 오프닝 영상의 노래 가사, 연주곡·무음성 영상
- 원래 타이틀 로고, 회사 로고, 저작권 문구, 원본부터 영문인 표시(STRATEGY PHASE, WEAPON-DATA 등)
- 디스크에 함께 든 인터넷 브라우저(드림패스포트 2). 통신 서비스는 끝난 지 오래여서 실제로 쓸 수 없습니다. 게임이 준비한 시작 화면과 머리 그림만 한글로 바꿨습니다.

## 알려진 한계

- 확인은 모두 Flycast에서 했습니다. 실기 드림캐스트(GDEMU 등)에서는 확인하지 못했습니다.
- 확인할 때 자금·영토·턴 수를 메모리 치트로 바꿔 빠르게 진행했습니다. 모든 세력의 루트를 정상 플레이로 끝까지 깨 본 것은 아닙니다.
- 영상 자막은 음성을 듣고 직접 옮긴 것이라 세부 표현이 원래 대본과 다를 수 있습니다.

진행이 멈추거나 글자가 깨지는 곳이 있으면 이슈로 알려 주세요. 스크린샷과 장소를 함께 올려 주시면 빨리 고칠 수 있습니다.

## 재빌드

[docs/BUILD.md](docs/BUILD.md)를 참고하세요.
