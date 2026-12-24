# MMU 원래 외관 + 구현된 내부

기존 흰색 함선의 실루엣을 Minecraft 블록으로 옮기고, Claude가 만든 29개 방과 가구를 결합합니다. 전면 창은 모드에 이미 있는 `sf_canopy_glass`와 `sf_canopy_glass_curve`를 사용합니다. 외피 전체를 그리는 별도 렌더러는 사용하지 않습니다.

최종 청사진은 320 × 87 × 73 블록(길이 × 높이 × 폭)입니다. 바닥 높이는 G=0, C=26, B=32, A=42, T1=61, T2=74입니다. 가구를 늘리지 않고 방 단위로 옮긴 뒤 복도·계단·승강기로 연결했습니다. 76개 조명, 3개 분전반, 자동문 31개, 6개 층을 잇는 승강기와 화물램프가 포함됩니다.

`build_mmu.py`는 기존 실내 부품 파일을 실행한 뒤 `part_original_exterior.py`로 결합합니다. `original_shell.npz`는 원본 `mmu_ship.blend` 외관을 1블록 간격으로 변환한 캐시입니다. 원본 메시의 내부 창 연결부와 생략된 앞 유리 끝면만 게임용으로 보완했습니다. 원본 모델·캐시 해시와 앞 유리 경계 좌표는 `original_shell.json`에 있습니다. Blender 외관을 변경하면 캐시도 다시 생성해야 합니다.

`make_ship.py`는 방 접근성·조명·장치 자리 및 가구·표지판 보존 검사를 통과한 후 NBT/JSON을 내보냅니다. `preview.py ext|plan|cut|all`은 검토 이미지를 만듭니다.

Python 3, numpy, scipy, Pillow를 사용합니다. `MMU_BLOCK_REPORT`에는 실제 Minecraft 26.2의 `reports/blocks.json` 경로가 필요합니다. `MMU_OUT`은 내보내기 폴더이며 생략하면 인접한 `RampDoor/src/main/resources/data/rampdoor/ships`에 저장합니다. 검증할 때는 TEMP 아래 별도 폴더를 지정하세요. 미리보기에는 `MMU_VANILLA_ASSETS`, `MMU_MOD_ASSETS`, `MMU_PREVIEW_OUT`을 지정합니다. `PYTHONPYCACHEPREFIX`도 TEMP 아래로 지정하세요.

실행: `python make_ship.py`, `python preview.py all`.

과거 `part_ext.py`, `make_assets.py`, `make_glass.py`, `review_*.py`, `run_verify*.py`는 보관된 기존 도구이며 이 결합 과정에서 실행하지 않습니다. 사용자에게 거절된 이전 `part_finish.py` 외관은 이 버전에서 제외했습니다.
