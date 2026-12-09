# <에테르 크로니클> 상황 이미지 1차분 — 프롬프트 작성 스펙

## 0. 목적과 쓰임
- 크랙(crack.wrtn.ai) 스토리 <에테르 크로니클: 패권의 잔향 v5.1>의 **상황 이미지 1차분**(기본 표정 · 포즈 · 전투).
- 작가는 자기 PC의 ComfyUI(SDXL 애니 계열, Illustrious / NoobAI 기준)로 생성한다. 그래서 프롬프트는 **단부루식 영어 태그**다.
- 크랙 미디어는 파일 이름 `분류_상황.png`로 자동 분류한다. 분류 = 인물 이름, 상황 = AI 응답 글이 실제로 쓰는 상태어. **분류 수 + 상황 수 합계가 80칸 상한**이라, 상황어는 아래 고정 목록만 쓴다(새 상황어 만들기 금지).
- 원본 설정 문서: `/root/.claude/uploads/a28513e5-b5a1-5d68-aa61-b52e7b8f46ad/bc496cd2-__________________v5.1____.md`

## 1. 조립 공식 (코드가 조립한다 — 너는 부품만 쓴다)
```
최종 긍정 = [품질 헤더], [gender_tag], [base], [outfit.tags], [cut.tags]
최종 부정 = [공통 부정], [char_negative], [cut.negative]
```
- 품질 헤더(코드가 붙임, 너는 쓰지 마라): `masterpiece, best quality, amazing quality, very aesthetic, absurdres, newest`
- 공통 부정(코드가 붙임, 쓰지 마라): `lowres, worst quality, bad quality, low quality, displeasing, very displeasing, bad anatomy, bad hands, extra fingers, missing fingers, fused fingers, extra arms, extra legs, cropped, jpeg artifacts, signature, watermark, username, artist name, logo, text, speech bubble, blurry, multiple views, comic, 2koma, 4koma, nsfw, nude, loli, child, aged down`
- 해상도: portrait = 832×1216, landscape = 1216×832.

## 2. 태그 문법
- 단부루 태그 위주의 영어, 쉼표 구분, 밑줄 대신 띄어쓰기. **문장 금지**(짧은 구절 태그는 허용: `golden magic circle`, `wind swirling around sword`).
- 괄호 문자 `(` `)`는 가중치 문법에만 쓴다: `(tag:1.2)`. 가중치는 컷당 최대 3개, 1.3 이하.
- 한 컷 안에서 중복 태그·상충 태그 금지(예: `closed eyes` + `looking at viewer`, `smile` + `angry` 동시).
- base 10~25개, outfit 6~18개, cut 15~35개.
- 인물 컷의 cut.tags에는 `solo`를 넣는다. 다른 인물은 얼굴이 보이게 넣지 않는다(배경의 흐린 실루엣·무리는 허용: `soldiers in background, blurry background`).
- 교섭 컷은 유저 시점: `pov, across table, sitting, looking at viewer` 계열. 상대(유저)는 화면에 손 정도만, 혹은 아예 안 나온다.

## 3. 금지 (원작 흔적 0)
- 원작 캐릭터 이름·작품명·고유 기체명·고유 기술명·작가명 태그 금지. 예: gilgamesh, fate, fate/zero, code geass, bleach, gundam, gundam seed, frieren, sousou no frieren, honkai, star rail, mahouka, schneizel, aizen, serie, cornelia, euphemia, iskandar, gilles, durandal, ribbons, herta, tatsuya, miyuki, ulquiorra, shinn, rau le creuset, yamamoto, unohana, artoria, saber, gawain, lancelot, excalibur, ea, gate of babylon, zanpakutou, espada, arrancar, hollow, shinigami, knightmare, gundam 등.
- 이유: 원작 태그는 원작 디자인을 그대로 끌어와 '이 작품의 인물'이 아니게 되고, 크랙 언세이프 주의사항(저작권 위반 금지)과 신고에 걸린다. 외형은 **문서의 묘사를 태그로 옮겨서** 만든다.
- 갑주 이름(데스티니 프레임 등)도 태그로 쓰지 말고 생김새로 묘사한다(`plate armor, crimson energy wings` 식).

## 4. 성인 · 세이프
- 등장인물은 전원 성인. 여성은 성인 체형으로: 필요하면 `mature female`, `adult`. 키가 작은 제리에는 `adult, mature female, short`로 쓰고 `petite`, `flat chest`, `child` 계열은 쓰지 않는다.
- 1차분은 **전 연령(세이프)** 기준. 노출·성적 뉘앙스 태그 금지. 부상 컷은 `blood on face, torn clothes, bruise, dirty face` 수준까지(고어·내장·절단 금지).
- 바론의 괴수·촉수는 공포·괴수물 결로만(`eldritch monster, tentacles from the sea, fog`). 사람이 촉수에 붙잡힌 구도 금지.

## 5. 세력 시각 언어 (작품 전체의 통일감 — 인기 포인트)
| 세력 | 색 | 의상 | 술식·갑주의 빛 |
|---|---|---|---|
| 아스카론 제국 (순수마법) | 금 · 진홍 · 황실 보라 · 흰색 | 바로크풍 장식 군복·예복, 금장, 견장, 망토 | 금빛·진홍빛 룬 마법진, 영창의 빛 글자. 나이트 프레임 = 사람이 입는 장식적인 마도 갑주, 어깨에 가문 문장 |
| 아크디아 연합 (마공학 · CAD) | 흰색 · 남색 · 청록(시안) · 검정 | 각진 하이칼라 제복, 밀착 전투복, 기능적 라인 | 시안빛 육각형 홀로그램 인터페이스, 디지털 마법진, 기계적 발광선. 게일 프레임 = 사람이 입는 매끈한 비행 갑주 |
| 오르비스 자유연방 (하이브리드) | 은 · 흰색 · 짙은 청록 · 남색 | 기사 갑주 + 해군풍, 전통 예복 | 청록빛 고대 문양이 떠오르는 장갑, 등불, 해협의 안개 |
| 흑마법 | 검정 · 핏빛 붉음 | 어두운 로브 | 검붉은 룬, 안개, 촉수형 심해 괴수 |

- 각 인물의 술식에는 **고유 색**을 하나 정해 전투·술식 컷에서 일관되게 쓴다(design_note에 적는다).

## 6. 상황어 (고정 15 + 전장 3)
인물 컷 15개. 각 인물마다 15개 모두 항목을 만들되, 성격·설정상 성립하지 않는 것만 `include:false` + 이유. **표정 8개는 원칙적으로 전부 만든다**(그 인물다운 방식으로 해석).

| 상황 | 무엇을 그리나 | 구도 기본값 |
|---|---|---|
| 기본 | 평소 차림의 대화 컷. 가장 자주 뜨는 칸. 그 인물의 '평소 얼굴'(슈나이젤=여유로운 미소, 우르키오라=무표정). 프로필 카드처럼 전신 정면 차렷 구도 금지 | upper body, looking at viewer, portrait |
| 미소 | 그 인물다운 웃음(호탕·오만·다정·섬뜩 중 그 사람 것) | upper body / portrait |
| 분노 | 그 인물다운 분노(폭발형인지, 조용히 식는 형인지) | upper body |
| 슬픔 | 눈물 또는 억누른 슬픔. 격은 유지 | upper body |
| 놀람 | 허를 찔린 순간 | upper body |
| 당황 | 동요·홍조·식은땀 — 갭이 매력이 되는 컷 | upper body |
| 진지 | 결단·긴장·각오. 상황을 무겁게 보는 얼굴 | upper body / cowboy shot |
| 냉소 | 비웃음·조소·위협적인 미소. 흑막은 본색 컷(아이젠 = 안경을 벗고 머리를 쓸어 넘김) | upper body |
| 지휘 | 명령·작전회의·연설·포고·의전. 그 인물의 '자리'가 보이게 | cowboy shot, 무대 배경 |
| 교섭 | 교섭 테이블·심문실에서 유저 맞은편. 인질 교섭과 썰전의 얼굴 | pov, across table |
| 휴식 | 비번·술자리·식사·차·정비 등 사적인 얼굴 | cowboy shot / upper body |
| 전투 | 무기·CAD·술식을 든 교전 자세, 전장 배경 | full body or cowboy shot, dynamic angle |
| 술식 | 프로필의 고유 술식(또는 결정타)이 터지는 클라이맥스 | dynamic, dramatic lighting, effects |
| 부상 | 피격·부상 상태. 무너지지 않고 버티는 얼굴, 다음 수를 노리는 눈. 신음·고통 과장 금지 | cowboy shot |
| 갑주 | 갑주를 입고 선 전신 컷. 전용 마공학 갑주를 입는 사람만(코넬리아, 렌, 우르키오라, 크루제, 랜슬롯, 리본즈 등). 나머지는 include:false | full body, standing, landscape 가능 |

전장 분류(인물 없음, 대규모 풍경)만 쓰는 상황어: `지상전`, `공중전`, `해전`.

## 7. 비전투 인물 처리
- 유페미아: 전투 = 호신 결계로 피난민을 감싸는 컷이면 성립. 술식·부상·갑주는 판단.
- 길버트: 직접 싸우지 않는다 → 전투·술식·부상·갑주 include:false 가능. 대신 지휘(연설)·교섭(체스판)에 힘을 준다.
- 시즈카: 평시 컷(기본~휴식)에는 검을 들지 않는다. 전투·술식·부상은 땋은 머리를 푼 발도 모습.
- 헤르타: 본체 컷 위주. 전투는 본체+작은 구체관절 자동 인형 연출 가능.

## 8. 출력 필드
- name: 분류 이름(문서의 짧은 이름. 렌 아스카는 `렌`). 
- faction, gender_tag(`1boy`/`1girl`/전장은 `no humans` 또는 비움), base(얼굴·머리·눈·체격·표식 — 의상 빼고), outfits(키 + 태그; 보통 `평상`·`전투` 2벌, 필요하면 3벌), char_negative(그 인물에게 자주 새는 오류 막기: 예 아글라이아 `glowing eyes, looking at viewer` 같은 것은 상황 따라), design_note(한국어 1~3문장: 실루엣 포인트, 고유 색).
- cuts: situation, include, skip_reason, outfit(키), ratio(portrait|landscape), desc(한국어 한 줄: 화면에 무엇이 보이고 왜 이 인물다운지), tags, negative(그 컷만의 추가 부정, 없으면 빈 문자열).
