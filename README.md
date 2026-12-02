# 레부스 (PS1) 비공식 한글패치

PS1 일본판 **レブス (Rebus, SLPS-01343)** 비공식 한국어 패치입니다. 이 저장소에는 제작 도구와 기술 문서만 있고, 패치 파일(xdelta)은 [Releases](../../releases)에서 받을 수 있습니다. 게임 원본·일본어 원문·번역 대본은 포함하지 않습니다.

![타이틀](docs/images/01_title.png)

## 게임 소개

『레부스』는 아틀라스가 1998년에 낸 PS1용 시뮬레이션 RPG입니다. 만물을 만들어 내는 신대의 문자 「카르티아」가 문명을 떠받치는 세계 레부스를 무대로, 자유기사 **토키사**와 신관전사 **라크리마** 두 주인공의 이야기가 장마다 번갈아 펼쳐집니다. 전투에서는 카르티아(텍스트)를 조합해 법술을 만들고 환수를 소환하며 싸웁니다.

## 적용 방법
1. 아래 해시와 일치하는 **원본 `.bin`/`.cue`** (데이터 트랙 1개, MODE2/2352)를 준비합니다. (CHD·PBP·ECM 등으로 변환한 이미지에는 적용할 수 없습니다.)
   - PowerShell: `Get-FileHash -Algorithm MD5 -LiteralPath '.\Rebus (Japan).bin'`
2. xdeltaUI 같은 도구로 xdelta를 적용합니다. (Patch = xdelta, Source File = 원본 BIN, Output File = 새 파일명)
   - 명령줄:
     ```
     xdelta3 -d -s "Rebus (Japan).bin" Rebus_KO_v1.0.xdelta "Rebus (Korean).bin"
     ```
3. 원본 `.cue` 를 복사해 이름을 바꾸고 `FILE "..."` 줄을 새 `.bin` 파일명으로 고칩니다.
4. 만들어진 `.cue` 를 DuckStation 등 PS1 에뮬레이터나 ODE 장치에서 실행합니다.

| 항목 | 값 |
| --- | --- |
| 원본 BIN 크기 | 533,294,832 바이트 |
| 원본 BIN MD5 | `6e748915b032d95906378979d639b36c` |
| 원본 BIN SHA-1 | `a833cab3b66bbc9b3e7ebdfdb595206ceef7bfbe` |
| xdelta 크기 | 34,183,796 바이트 |
| xdelta SHA-256 | `4740ac4e16a402eb81611e40bc001df22458062bc0668f4919222f285a5807c4` |
| 결과 BIN MD5 | `2e66b34b5ba5830cbfdb64bbbe8e1ef6` |
| 결과 BIN SHA-256 | `bc14ef660ade625a333788340c5830a328f2ffb07672810ff20cbf0c791acc32` |

## 주의
- 원본에서 만든 **상태저장(세이브 스테이트)** 은 불러오지 마세요. 글꼴과 문자열 배치가 달라 글자가 깨집니다. 메모리 카드 세이브는 그대로 쓸 수 있습니다.
- xdelta는 압축하지 않은 형식입니다. 장 타이틀 영상을 다시 인코딩했기 때문에 파일이 큽니다.

## 한글화 내용
- 이벤트·전투 대사 약 12,900줄 전체 직접 번역 (토키사 편·라크리마 편)
- 메뉴·명령·아이템·카르티아·법술·환수·인물 이름, 전투 결과(클리어 보너스), 무구 상조·장비·세이브·아카이브 화면 등 시스템 문자열 약 3,000개
- 일기·막간 일러스트 내레이션, 엔딩 문구
- 그림 글자: 시작 전 헤드폰 안내 화면, 오프닝 내레이션(24줄), 장 타이틀 영상 36개(장 번호·제목), 전투 지명 라벨 36종, 타이틀 로고 아래 작은 「레부스」 표기
- 그림 글자는 원본 글자의 위치·높이·폭을 픽셀 단위로 재서 그 자리에 맞춰 다시 그렸습니다.
- 글꼴: 갈무리11(대사·메뉴, 원래 크기 12px) 한글 1,041자, 갈무리9·갈무리11(안내·지명 라벨), 나눔스퀘어 네오(내레이션·안내 제목), 서울한강체(장 타이틀·로고 표기)

## 그대로 둔 것
- 원래 영문인 그래픽(Press any button, Start/Continue, STAGE CLEAR, Turn, Which story do you read?, 장 끝 메뉴 To the next chapter/Save/Load/Archives/Arena, Episode 표기, 스태프 롤)
- 음성·음악, 디버그 메뉴

## 검증 범위
mednafen PSX 코어에서 타이틀, 오프닝, 토키사 편 첫 장부터 엔딩(Fin)까지 대사·장 타이틀·배치 메뉴·전투·결과 화면·지명 라벨, 장 끝 메뉴의 세이브·아카이브·아레나 화면을 확인했습니다. 전투는 게임 내장 디버그 기능(강제 클리어)으로 넘기며 진행해, 몇 장면 간격으로 찍은 화면만 봤습니다. 라크리마 편 후반과 일부 전투 중 대사는 화면으로 직접 보지 못했습니다. 문제를 발견하면 Issues에 알려 주세요.

## 스크린샷
| | |
| --- | --- |
| ![안내](docs/images/02_notice.png) | ![오프닝](docs/images/03_intro.png) |
| ![장 타이틀](docs/images/04_chapter.png) | ![대사](docs/images/05_dialogue.png) |
| ![지명](docs/images/06_maplabel.png) | ![배치 메뉴](docs/images/07_deploy.png) |
| ![전투](docs/images/08_battle.png) | ![클리어 보너스](docs/images/09_stageclear.png) |
| ![내레이션](docs/images/10_narration.png) | ![대사](docs/images/11_boss.png) |

## 문서
- [CHANGELOG.md](CHANGELOG.md) — 변경 기록
- [docs/TECHNICAL.md](docs/TECHNICAL.md) — 파일 형식과 한글화 방법
- [docs/BUILD.md](docs/BUILD.md) — 직접 빌드하는 방법
- [docs/FONT_CREDITS.md](docs/FONT_CREDITS.md) — 글꼴
- [RIGHTS.md](RIGHTS.md) — 권리 및 외부 자료
