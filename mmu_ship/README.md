# MMU Ship — STEP 13 / Revision 14

현재는 외형, 외부 기계 구조, 내부 시설과 수직 동선에 문·천장·외피 창문 개구부를 추가한 작업본입니다. 최종 재질·조명까지 완료된 모델은 아닙니다.

## 파일

- output/mmu_ship.blend: 편집 가능한 전체 모델과 검토 Scene.
- output/mmu_ship.glb: 전체 원본의 Modifier 평가 결과. 검사 Scene의 복제 메시와 라벨은 제외.
- output/renders: 외부 7개 뷰, 단면, 데크별 평면, 내부·동선 근접 뷰, window_openings.png.
- output/validation.json / reopen_validation.json: 치수와 저장 파일 재검증.
- output/interior_layout.json / interior_facilities.json / circulation.json / enclosure.json: 단계별 배치와 제한.
- output/archive_v01~v13 / scripts/archive_v01~v13: 이전 단계 보관.

Blender 4.5.12 LTS에서 bpy로 직접 생성·렌더했습니다. 저장 파일 재열기 기준 전체 외곽 320 × 72 × 86m, 주 Scene 메시 969개, 전체 카메라 14개, packed 참조 6장입니다.

## STEP 8 변경

1. 방별 천장 30개(원본 15개+Mirror)를 MMU_INTERIOR_CEILINGS에 분리했습니다. 전체 외부 Scene에는 포함하지만 평면·단면·실내 검토 Scene에는 포함하지 않습니다.
2. 구역 출입문과 세부 방 출입문에 열린 상태의 슬라이딩 문짝과 상부 레일을 넣었습니다. 문 애니메이션은 없습니다.
3. 주선체 안쪽을 Boolean으로 비워 외피를 만들고, 창문 88개 위치를 외피와 프레임까지 관통시켰습니다. 단순 파란 표면만 있는 이전 단계와 달리 실제 구멍이 있습니다.
4. 별도 창유리, 캐노피, 브리지 유리에 Principled transmission 1.0, IOR 1.45, roughness 0.12를 적용했습니다.
5. MMU_WINDOW_OPENINGS 검사 Scene을 추가했습니다. 이 Scene에서만 유리를 제외해 실제 개구부가 보입니다. window_openings.png는 투명 유리 렌더가 아니라 유리를 뺀 개구부 검사 이미지입니다.

검증: 선체 및 프레임 창문 중심 88곳의 관통, 투과 shader 값, 천장 분리, 기존 A/B 승강·계단 구멍, 중앙 통로, 전체 치수. 시설의 선체 내부 위치는 창문 구멍 때문에 원본 외곽 표면을 기준으로 검사합니다. 전체 충돌, 모든 외피 두께나 접합, 최종 조명에서의 유리 품질까지 검증한 것은 아닙니다.

## Blender Scene 선택

- MMU_EXTERIOR: 전체 편집 원본. 내부·천장 포함.
- MMU_CUTAWAY: Y=0에서 자른 평가 메시 복사본. 원본 수정 후 재생성 필요.
- MMU_PLAN_A / B / C: 원본 Object를 공유하는 천장 없는 평면도.
- MMU_INTERIOR_DETAIL: A데크 의료·생활 공간 근접 뷰.
- MMU_CIRCULATION_DETAIL: 계단과 승강 공간.
- MMU_WINDOW_OPENINGS: 유리를 제외한 창문 관통 검사.

기존 MMU_REFERENCE, MMU_HULL, MMU_SUPERSTRUCTURE, MMU_ENGINE, MMU_LANDING_GEAR, MMU_DETAIL Collection을 유지합니다. MMU_INTERIOR_A/B/C/CORE/UPPER와 MMU_INTERIOR_CEILINGS가 추가되어 있습니다.

Workbench 렌더는 투과 재질을 표현하지 않습니다. 저장된 유리 shader는 Material Preview 또는 Cycles/Eevee에서 확인해야 합니다. 현재 출력 PNG는 형상 확인용 Workbench입니다.

## 누적 내부 상태

A데크 연구·의료·승무원, B데크 시스템·공용·생활, C데크 화물·작업장·공학으로 구성합니다. 30개 초기 용도 구역을 세부 방 및 대표 시설로 나눴습니다. 실험대, 병상, 침대, 수납장, 장비 랙, 작업대, 화물 컨테이너가 있습니다.

C–B–A 계단과 정적 승강 공간, 관측실과 상부 연결 통로, 브리지 승강 공간 및 조작대를 만들었습니다. 층 높이는 로컬 좌표 C24/B29.5/A36.5/관측44/상부58/브리지74m입니다. 주 통로 초기 폭은 6m입니다. MMU_ShipRoot의 전체 치수 보정 변환으로 일부 월드 치수에는 작은 차이가 있습니다.

## 실행

```powershell
& 'C:\Users\Administrator\Documents\lp\tools\blender-4.5.12\blender-4.5.12-windows-x64\blender.exe' --background --python 'C:\Users\Administrator\Documents\3D 2\mmu_ship\scripts\01_scene_setup.py'
```

현재 Scene/output을 재생성하므로 별도 Blender 프로세스로 실행합니다. 순서는 01 → 02(03~06) → 10 → 11 → 12 → 07 → 14 → 15 → 16 → 08 → 09 → 13 → 17입니다. 이번 단계는 16_enclosure.py입니다. validate_saved.py는 저장된 blend를 대상으로 실행합니다.

## 참조와 다음 단계

명시된 320 × 72 × 86m와 원본 정투상도가 우선입니다. 추가 자료의 248.6m/2기 엔진 제원은 적용하지 않고 삼각형 3기 엔진을 유지합니다. 실내 기능은 A/B/C 원본 구분을 기준으로 해석했습니다. 세부 부품 수나 배관 경로는 시각적 모델링 판단이며 공학적 인증 설계가 아닙니다.

다음은 실제 금속·도장·유리·실내 재질과 조명, 렌더 품질 조정입니다. 현재 창문 높이와 실내 데크/벽의 관계는 초안이므로 최종 공간에서 시야가 막히는 창은 추가 보정이 필요합니다. 캐노피·브리지 유리는 아직 두꺼운 기존 덩어리 형태가 남아 있어 최종 광학 렌더를 보며 두께를 조정해야 합니다. 내부 천장/외피 접합 마감, 표식, 문·승강기·착륙장치 애니메이션도 남아 있습니다.


## STEP 9 재질과 조명 (현재)

기존 Workbench 색 구분에서 실제 Cycles 재질/조명으로 확장했습니다. 외부 및 내부 근접 Scene은 Cycles로 저장되고, 나머지 검사 Scene은 Workbench를 유지합니다.

- 도장 외피, 금속 프레임, 엔진·배관 금속, 실내 벽·가구·쿠션에 서로 다른 금속도와 거칠기를 적용했습니다.
- 유리는 transmission 1, IOR 1.45, roughness 0.16, 청색 base color로 조정했습니다.
- 엔진 코어와 화면에 발광 shader를 적용했습니다.
- 외부 면광원 4개와 내부 면광원 2개를 별도 조명 Collection에 배치했습니다.
- RTX 3060 Laptop GPU / OptiX, Cycles 48 samples + denoise, AgX로 렌더했습니다.
- 첫 렌더에서 밝은 도장 면을 확인하고 외부 노출 -0.8, 내부 -0.45로 조정했습니다.
- 내부와 외부의 일부 box 기본 메시에서 뒤집힌 면 방향을 수정했습니다. Modifier는 유지했습니다.

새 결과: output/renders/beauty_exterior.png, beauty_engines.png, beauty_interior.png. 실제 투과·반사·간접광을 계산한 렌더입니다. 이전 window_openings.png는 계속 유리를 뺀 검사 뷰입니다.

17_lookdev.py는 저장된 blend에 단독 실행할 수 있습니다. 전체 재생성 01_scene_setup.py의 마지막에도 자동 실행됩니다. 재질 설정은 08_materials.py에 있습니다. output/lookdev.json과 lookdev.log에 렌더 정보를 기록했습니다. GLB도 새 재질로 다시 내보냈습니다.

아직 최종 완성본은 아닙니다. 텍스처 페인팅, 표식/로고, 패널 접합과 반복 구조의 정교화, 유리의 광학 두께와 실내 창 시야, 엔진 표면의 각진 부분이 남아 있습니다. 다음 단계는 실제 렌더에서 드러난 곡면·접합부와 참조 대비 실루엣을 다시 정리하는 품질 보정 단계가 적절합니다. 문·승강기·착륙장치 애니메이션도 아직 없습니다.


## STEP 10 表面 보정 (현재)

18_surface_cleanup.py에서 엔진 원통 2개 원본(좌우 Mirror 포함 3기)을 64분할로 재구성했습니다. Object 변환, 기존 Boolean/Bevel, 재질은 유지했습니다. 선미 서비스 패널 8개를 최종 하우징 곡면에 다시 투영하고, 판 두께를 줄였습니다. 지휘탑·선미 지지부·처마 4개는 면 방향과 weighted normal을 정리했습니다.

전체 크기나 캐노피 비례는 이번 단계에서 변경하지 않았습니다. 참조 실루엣에 정밀하게 일치하는 모델이라는 의미는 아닙니다. 이번 결과의 핵심은 Cycles에서 보이던 엔진 각짐과 선미 패널 접합의 1차 보정입니다. 일부 패널 가장자리 음영, 선체/상부 구조 접합과 유리 두께는 추가 개선이 필요합니다.

beauty_exterior.png, beauty_engines.png, beauty_interior.png와 GLB를 다시 생성했습니다. archive_v10/renders에 이전 Cycles 결과를 보관했습니다. surface_cleanup.json에 수정 Object 목록을 기록했습니다. 단면 복제 메시도 수정 대상에 맞춰 갱신했으나 이전 Workbench PNG는 재렌더하지 않았습니다.

전체 재생성에서는 16_enclosure 이후 18_surface_cleanup을 실행하고, 17_lookdev에서 최종 Cycles 렌더와 저장을 수행합니다. 단독 실행은 현재 blend에 --python scripts/18_surface_cleanup.py --python scripts/17_lookdev.py를 순서대로 적용합니다.


## STEP 11 유리 외피와 패널 보정 (현재)

19_glazing_cleanup.py에서 MMU_Canopy, MMU_CommandBridge, MMU_PassengerRoof의 두꺼운 유리 덩어리를 측면 외피로 바꿨습니다. Solidify 0.08m(로컬), offset -1로 안쪽 두께를 유지합니다. 기존 방 체적을 자르는 유리 Object의 Boolean은 제거하고, Mirror는 유지했습니다. 지붕과 하단 마감부가 맡을 면은 유리에서 제외했으며 접합 트림은 후속 정리가 필요합니다.

선미 서비스 패널과 안쪽 면 8개를 12×12 곡면 그리드로 다시 투영했습니다. 외부·엔진·내부 Cycles 렌더, GLB와 blend를 갱신했습니다. 단면 복제 메시도 갱신했고 기존 Workbench PNG는 다시 렌더하지 않았습니다. 이전 렌더는 archive_v11/renders에 보관했습니다.

저장 파일 재열기에서 전체 320 × 72 × 86m, 창문 88개 관통과 기존 내부 검증을 통과했습니다. 세 유리 Object의 80mm Solidify도 확인했습니다. 이 두께는 시각 모델 설정이며 구조 설계 제원이 아닙니다. glazing_cleanup.json에 변경 목록을 기록했습니다.

전체 재생성은 18 다음에 19를 실행합니다. 단독 보정은 현재 blend에 --python scripts/19_glazing_cleanup.py --python scripts/17_lookdev.py 순서입니다. 현재도 최종 완성본은 아니며 유리 끝단 트림, 일부 패널 음영, 참조 대비 형상 정밀도 및 표식/텍스처 작업이 남아 있습니다.


## STEP 12 유리 경계 마감과 식별 표기 (현재)

20_trim_markings.py에서 캐노피·지휘 브리지·승객 브리지 유리의 실제 boundary edge를 추출해 어두운 원형 단면 마감 프레임 3개 Object를 생성했습니다. 중심 대칭축의 경계는 제외하고 Mirror로 반대편을 생성합니다. 프레임 반경은 캐노피 0.13m, 브리지 0.09m(로컬)입니다.

선미 지지부 좌우에 MMU 및 NMIXX / 01 표기를 추가했습니다. 이는 읽을 수 있는 입체 문자이며 원본 그래픽 로고를 정밀 트레이싱한 결과는 아닙니다. 문자 Object는 GLB 출력을 위해 메시이며 label 속성에 원문을 남겼습니다.

blend, GLB 및 Cycles 렌더 3장을 갱신했습니다. 이전 결과는 archive_v12에 있습니다. trim_markings.json에 변경 목록을 저장했습니다. 전체 재생성은 19 다음에 20을 실행합니다. 단독 실행은 현재 blend에 --python scripts/20_trim_markings.py --python scripts/17_lookdev.py 순서입니다.

현재 남은 작업: 참조 대비 큰 형상 비례의 최종 검토, 일부 패널 접합 음영, 내부 시설의 상세화, 전체 표면 텍스처와 최종 발표용 뷰 구성. 이번 단계는 표면 마감 추가이며 전체 모델 완성 선언은 아닙니다.


## STEP 13 표면 질감과 정투상 Cycles 검토 (현재)

21_surface_finish.py에서 도장·금속·직물 재질에 물체 좌표 기반 미세 Noise, 거칠기 범위, 미세 Bump를 연결했습니다. 실제 메시 변위는 없으며 기존 외곽과 Modifier는 유지합니다. 별도 UV 텍스처를 그리거나 베이크한 결과가 아닙니다.

Cycles 96 samples + denoise로 beauty_exterior, beauty_engines, beauty_interior를 갱신하고 beauty_side.png와 beauty_rear.png를 추가했습니다. 이전 렌더는 archive_v13/renders에 있습니다. surface_finish.json에 재질별 범위와 렌더 목록을 기록했습니다.

GLB는 Blender의 임의 절차적 shader를 그대로 보존하지 못합니다. 내보낼 때 평균 거칠기 PBR 값으로 대체하고 미세 bump는 제외했습니다. blend에는 원래 node 연결을 복원해 저장했습니다. 따라서 GLB와 Blender에서 미세 질감 표현은 동일하지 않습니다.

전체 재생성 마지막에 21을 실행합니다. 단독 실행은 저장된 mmu_ship.blend에 --python scripts/21_surface_finish.py를 적용합니다.

새 정투상 렌더에서 확인한 잔여 문제: 브리지 유리의 앞뒤 끝단이 완전히 닫히지 않은 부분, 선미 상부 일부 면의 각짐, 참조와 다른 긴 선체 측면의 단조로운 형상. 다음 우선순위는 이 형상 문제 보정입니다. 질감을 적용했다는 이유로 최종 완성본으로 간주하지 않습니다.
