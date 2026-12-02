# 직접 빌드하기

## 준비물
- 원본 디스크 이미지 (README의 해시와 일치), 저장소의 상위 폴더에 `Rebus (Japan).bin` / `.cue`
- Python 3.12 이상, `pip install pillow numpy scipy`
- 글꼴: `docs/FONT_CREDITS.md` 참고
- 번역 대본 `work/tr/*.json` (저장소 미포함)

## 순서
1. 파일 추출: `python tools/extract.py "../Rebus (Japan).bin" work/orig`
2. 번역 대본을 `work/tr/` 에 작성
3. 빌드: `python tools/build.py`
   - 글꼴 교체, 시나리오·일기·이름 풀·실행 파일 문자열, 안내·타이틀·오프닝·지명 라벨 그림을 처리하고 `Rebus (Korean).bin/.cue` 를 만듭니다.
4. 장 타이틀 영상(처음 한 번): `python tools/chtitle.py` 후 `python tools/movcache.py`. 이후 빌드는 캐시를 다시 적용합니다.
5. xdelta: `xdelta3 -e -0 -S none -s 원본.bin 결과.bin 패치.xdelta`

## 검수 도구
- `tools/host.py` — 헤드리스 libretro(mednafen PSX) 호스트. `GAME` 환경 변수, BIOS는 `work/system/`
- `tools/emu.py`, `tools/e.py` — 버튼 입력·스크린샷·상태저장
- `tools/auto2.py` — 디버그 강제 클리어를 이용한 자동 진행
- `tools/gallery.py`, `tools/tim.py`, `tools/vram.py` — 이미지 추출·전수 검사
