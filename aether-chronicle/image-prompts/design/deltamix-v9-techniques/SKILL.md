---
name: deltamix-v9-techniques
description: DeltaMix 3.8B V9로 그림 주문문을 새로 쓰거나 V9 그래프 값(크기·샘플러·부정·머리말)을 정하기 직전에 쓴다. 모델 제작자 예시 19장의 실제 메타에서 뽑은 표현법 16가지(수위 태그, 태그+자연어 두 문장, 성인 고정, 여럿 배치, 각도·시선 짝, 동작 도중, 빛이 닿는 물건, 환경 속 글자 등)와 제작자 실행 값, 이 PC 기록과 부딪히는 점을 준다. 이 PC에서 재 본 값과 통과 문장은 image-prompt-scene-check·image-run-ops가 맡는다.
---

# DeltaMix V9 표현법·기법 (1208)

사용자 1208: 예시 그림 19장과 함께 "V9모델 참고용이야." → civitai 모델 쪽지에서 "여기 들어가서 돌려가며 다운 받아." → "표현법이나 기법으로 스킬로 등록해둬."

**기준(사용자 1120):** 주문문은 `H-4.6/collaboration/제작가이드_1120/나의_ComfyUI_이미지_제작가이드_20261120.md`의 9절(뜻과 문법 나누기)·8절(장면 설계)·11절(여럿)·4절(실행 프로필)·19절(기록)이 정한다. 이 스킬은 그 아래에서 **V9 제작자가 실제로 쓴 글과 값**을 든다. 이 PC에서 V9로 돌려 본 것은 1208 시험 22장(우리 그래프)뿐이라 아래 표현법과 제작자 값은 **이 PC 미검증**이다. 이 PC에서 재 본 값과 다르면 재 본 값을 따른다. 수위와 판본은 작품에서 정한 대로 두고, 예시의 수위 태그와 내용도 고치지 않고 기록했다.

## 1. 자료

- 원본 PNG 19장(ComfyUI prompt·workflow 메타 포함): `G:\HF_AI\reference\DeltaMixV9_samples_1208\`
- 긍정 전문: [references/v9-sample-prompts-1208.md](references/v9-sample-prompts-1208.md) (G 드라이브 `DeltaMixV9_samples_1208_긍정글.txt`를 글자 그대로 옮김)
- 노드·샘플러 추출: `G:\HF_AI\reference\DeltaMixV9_samples_1208_추출.json`
- 출처: civitai.red 모델 2896329 버전 3496239 예시. 공개 API의 meta는 비어 있고, `original=true` 주소로 받은 PNG에 메타가 남아 있었다.
- V8 기법표 T1~T16: `H-4.6/research/모델5_DeltaMixV8_1108/01_기법추출_PC안전설정_Claude.md`. V8에서 그대로 이어지는 것(자연어 서술, 손 하나하나, 바람·천, 소품 4~6개, 대비색 조명, 재질, 테마 소품, 포스터 겹 구도, 제목 글자, 화풍 접두어, 차량 결합, 이름 태그 금지)은 여기서 다시 적지 않는다.

## 2. 제작자 실행 값

19장 모두 같은 단순 그래프다. LoRA·제어·키우기 노드가 없다.

| | 2단 (01·02·05·10~19, 13장) | 1단 (03·04·06~09, 6장) |
|---|---|---|
| 크기 | 1040×1520으로 처음부터 | 1208×1520 |
| 1차 | 40스텝 CFG 5.0 euler_ancestral simple, 디노이즈 1.0 | 35스텝(09만 25) CFG 5.0 euler_ancestral simple |
| 2차 | 같은 크기 20스텝 CFG 3.1(13~19는 3.0) euler_ancestral normal, 디노이즈 0.3 | 없음 |
| seed | 1차와 2차가 서로 다른 무작위 | — |

- 로더: 체크포인트 `DeltaMix 3.8B V9`, CLIP `qwen_3_06b_base`(type `qwen_image`), VAE `qwen_image_vae`. 우리 그래프와 같다.
- 부정은 19장 모두 품질·손 한 줄이다: `worst quality, low quality, score_1, score_2, score_3, blurry, jpeg artifacts, sepia, signature, artist name, bad hands, fused hands,`
- 우리 그래프(1208 시험)와 다른 점: 832×1216 → 1.25배 키우기 → 1040×1520, dpmpp_2m sgm_uniform, 1차 CFG 4.5, 2차 디노이즈 0.45, 2차 seed=seed+1. 옮길 때는 한 판에 하나씩 같은 seed로 비교한다(가이드 9·19절). 이 PC의 시간·메모리는 재지 않았으니 가이드 5절대로 잰 뒤 `tools/image_run_ops/pc_profile.json`에 적는다.
- 품질 머리말: 모델 설명은 `anime, masterpiece, best quality, ultra detailed, absurdres, sharp focus, intricate details, cinematic dramatic lighting, strong chiaroscuro,`로 시작하라고 한다. 그런데 예시 19장의 긍정에는 이 머리말이 없다(글 칸이 하나뿐이고 이어 붙이는 노드도 없다). 머리말 없이도 역광·테두리 빛·강한 대비가 나왔다. 뺄지는 같은 seed 한 쌍으로 재고 정한다.

## 3. 표현법

번호는 V8의 T와 겹치지 않게 W로 단다. 괄호 안 숫자는 예시 번호다.

**W1 수위 태그를 맨 앞에.** `safe,` `sensitive,` `explicit,` 중 하나를 첫 낱말로 둔다(12장). 판본에 맞춰 고른다. S의 경계는 crack-safety-line, U는 작품에서 정한 대로 두고, 내용을 순하게 하려고 태그를 바꾸지 않는다. 같은 인물의 판본 쌍은 외형 블록을 그대로 두고 수위 태그·옷·자세만 바꿨다(12↔14 늑대 인물, 16↔17 용과 여인).

**W2 태그 묶음 + ` . ` + 자연어 두 문장.** 태그(인원 → 인물 고정 특징 → 옷 → 행동 → 구도·각도 → 장소 → 빛) 뒤에 마침표 하나로 끊고 같은 장면을 두 문장으로 다시 쓴다. 첫 문장은 누가(성인 + 외형 열쇠 셋) 무엇을 어디서 하는지와 손 하나하나, 둘째 문장은 옷·소품이 빛을 받는 모습과 배경이다. 태그는 무엇이 있는지를, 문장은 어디에 어떻게 놓였는지를 맡는다. 길이는 1인 70~220단어, 3인 370단어였다. 11만 태그 대신 긴 묘사 구절을 쉼표로 이었다.

**W3 성인 고정.** `adult` 태그 + 문장의 `An adult woman`, `A 25 years old adult woman`, 체형 `tall`. 우리 작품 인물은 전원 성인이니 디자인·장면 컷에 같은 꼴로 쓴다(남자는 `adult man`).

**W4 외형 블록을 글자 그대로 재사용.** 12·13·14가 같은 늑대 인물 태그 줄과 같은 문장 구절(`her goggles pushed down between her wolf ears and a single fluffy gray-black wolf tail`)을 복사해 썼다. image-prompt-scene-check 1절 1번(통과 문장은 글자 그대로 복사)과 같은 방향이다.

**W5 여럿 장면.** `3girls, group shot`을 맨 앞에 두고 인물 블록을 하나씩 차례로 적는다(블록마다 `standing, looking at viewer`로 끝냄). 공통 구도·장소는 마지막에 한 번만. 자리는 문장에서 정한다: `in front`, `stands to the left`, `stands to the right`. 13에서 세 인물이 가운데·왼쪽·오른쪽으로 섞이지 않고 나왔다. 가이드 11절.

**W6 각도와 시선을 짝으로.** 각도 태그만 두지 않고 시선과 카메라와의 관계를 문장으로 붙인다. `from above` + "looking down with a flushed smirk"(05), `from below, looking down at viewer`(16), `from above, looking up at viewer`(17), `extreme low angle, from below, worm's eye view, full body` + "stands over the camera", "throw her shadow forward over the lens"(14).

**W7 동작 도중의 순간.** 서 있는 자세 대신 바뀌는 중인 동작을 쓴다. `rising from squat`("begins to rise from her squat"), `turning, looking back`("turns mid-step"), `standing up, leaning on table`("rises from her chair"), "shifts into a combat stance". `dynamic pose`, `motion`을 곁들인다. V8의 손·바람에 더해 몸 전체가 움직이는 순간을 잡는다.

**W8 빛이 닿는 물건을 정한다.** 광원 → 방향 → 그 빛이 닿는 재질 순으로 쓴다. "daylight comes through the pale green curtains on the right and falls across the navy pleated skirt"(05), "warm light catching the gold buttons and the lace tops of her stockings"(07), 사슬과 귀걸이가 "catch the magenta neon of the shopfronts"(15).

**W9 공기 속 빛.** `god rays`, `dust in the light`, `dappled light, sunlight through leaves`, `volumetric fog`, `backlight, lens flare`, `strong pink and cyan rim lighting`. 장소 명사 3~4개(주차장이면 `concrete pillar, fluorescent lights, cars, wet floor`) 뒤에 한두 개 붙인다.

**W10 배경 떼어 내기.** `blurred background`, `out of focus, bokeh`, `depth of field`. 얼굴 컷은 문장에 "fills the frame".

**W11 단색 배경 + 떠다니는 것 하나.** `plain background`(+ 받침대, 01), `pink background, sparkles`(03), `dark background, butterflies`(04), `black background` + 위로 떠오르는 리본(16). 인물만 보여 주는 디자인·소개 컷에 맞는 꼴이다.

**W12 장신구와 무늬를 겹겹이.** 15는 귀걸이·피어싱·초커·머리핀·머리 사슬·목걸이 둘·반지·진주 팔찌·별 버클·사슬에 화장(`eyeliner, false eyelashes, pink nails`)과 옷 무늬(`flame pattern`, `pink plaid shirt`, `lace trim`)를 더했다. 화려함은 장신구 수와 무늬에서 나왔다. 옷은 무늬·재질 낱말을 옷 이름 앞에 둔다(`floral pantyhose, lily pattern`, `metallic skirt`, `sheer floral blouse`, `fur cuffs`, `black gold cutout top`).

**W13 환경 속 글자.** 글자를 그 장소의 물건에 싣는다. 낙서 "a huge bold graffiti piece spelling DeltaMix in dripping orange and teal paint"(12), 간판 "a broken billboard still shows half of the painted word DeltaMix"(13), 전광판 "a huge LED board flashes the word DeltaMix in cold white letters"(14), 태그 `lettering`. 세 장 모두 영문 철자가 맞게 나왔다(13은 반쪽이 아니라 온 낱말로 나옴). 다만 12에서 시키지 않은 나무 상자에도 엉터리 글자가 생겼고, 일본어 간판(10·11·15)과 한자풍 그림(19)은 읽히는 글자가 아니라 글자꼴로 나왔다. 짧은 영문 낱말만 믿고, 한글은 재지 않았다.

**W14 큰 것은 화면 차지와 거리로.** "the black dragon looming behind her, its fangs a hand's width from her cheek and its violet-lit scales swallowing the frame"(16). 화면을 삼키는 크기와 얼굴과의 거리를 함께 쓴다. motif-ability-scale 3절의 비교 크기·화면 차지와 같은 원리다.

**W15 거울과 반사.** `mirror, reflection` + "A full-length mirror behind her on the left holds her blurred reflection"(05). 자리(화면 왼쪽)와 상태(흐림)까지 적는다. 바닥은 `reflective ground`, `wet floor`.

**W16 짐승 귀 계열이 강하다.** 모델 설명대로 kemonomimi가 강하다. 여우·늑대·고양이 귀, 뾰족한 귀, 뿔, 깃털 귀가 모두 또렷이 나왔다. 반대로 원하지 않는 짐승 낱말도 귀를 부른다(1123 `feline`이 백서월에 동물 귀를 그린 일). 사람 인물 글에는 짐승 낱말을 쓰지 않는다.

## 4. 이 PC 기록과 부딪히는 것

- 손 문장: 예시는 "near her chin", "beside her cheek", "lifts two fingers"를 썼다. image-prompt-scene-check 5절에는 모델3·5에서 뺨·턱·손가락 수 낱말이 손을 엉뚱한 데 붙였다고 적혀 있다. V9에서 같은 seed로 재기 전까지 우리 기록을 따른다.
- 이름 태그(`Hoshimi Miyabi`, `Perlica (Arknights: Endfield)`): 모델이 안다. 우리 작품에는 쓰지 않는다(오리지널 원칙, V8 T16과 같음).
- 부정 최소화: 예시는 품질·손 한 줄뿐이다. 우리 고정 부정에서 줄일지는 장면마다 충돌 검사와 같은 seed 비교로 정한다. 기본 초상의 부정14·seed 고정은 그대로다(CLAUDE.md의 기본13 기준).
- 2차 디노이즈: 제작자 0.3, 우리 0.45. 우리 값이 그림을 더 많이 다시 그리므로 1차 구도가 바뀔 수 있다. 같은 seed로 둘을 견주기 전에는 바꾸지 않는다.

## 5. V9 새 주문문을 쓰는 순서

1. 설계를 가이드 9절의 다섯 칸(인물 고정 특징 / 이번 표정·행동 / 배치·카메라 / 장소·빛 / 재질·표현)으로 적는다.
2. 태그: 수위 태그(W1) → 인원 → 인물 블록(W3·W4) → 옷(W12) → 행동(W7) → 각도(W6) → 장소·빛(W8~W11).
3. ` . ` 뒤 두 문장(W2): 첫째 누가·무엇을·어디서·손, 둘째 빛이 닿는 옷·소품과 배경.
4. 여럿이면 W5, 글자를 넣으면 W13, 큰 것이 있으면 W14.
5. job을 만든 직후 image-prompt-scene-check 7절의 검사 둘과 역번역 비교(같은 스킬 1절 9번)를 한다.
6. 고친 판마다 바꾼 것 하나를 `notes_ko`에 적고, 결과가 나오면 6절에 더한다.

## 6. 이 PC에서 재 본 V9 기록

- 1208 시험 22장(우리 그래프, 품질 머리말 포함, 장당 약 4분 14초): 성인 체형, 전신 안 잘림, 머리·눈·옷 색이 메모와 대체로 맞음. 그림자가 진하지 않아 머리말의 조명 두 구절은 유지.
- 아직 재지 않은 것: 제작자 그래프(1040×1520 직접, euler_ancestral, 2차 디노이즈 0.3)의 한 장 시간과 같은 seed 비교, 머리말을 뺀 판, W1 수위 태그의 효과, W13 한글 글자.
