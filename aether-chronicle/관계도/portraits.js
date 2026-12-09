// 관계도 초상 목록. 번호 = 설정집 v5.2 인물 번호.
// 그림을 바꾸려면: portraits/ 폴더에 그림을 넣고 file을 그 경로로 고친다.
//   얼굴만 자른 정사각 그림이면 zoom 1, fx .5, fy .5
//   서 있는 전신 그림(1208×1520 등)이면 zoom 3.2, fx .5, fy .13 에서 시작해 얼굴이 원 가운데 오게 조금씩 고친다
//   (zoom = 원 지름의 몇 배로 그림을 키울지, fx·fy = 그림에서 원 가운데에 올 점의 가로·세로 비율)
// file이 비어 있거나 그림을 못 읽으면 이름 첫 글자로 그린다.
window.PORTRAITS = {
  "1": {"file": "portraits/01_아우렐리우스.png", "zoom": 1, "fx": 0.5, "fy": 0.5, "src": "임시: design/test/시험22장_1208.png 에서 얼굴만 자름(옛 시험 그림)"},
  "2": {"file": "portraits/02_슈나이젤.png", "zoom": 1, "fx": 0.5, "fy": 0.5, "src": "임시: design/test/시험22장_1208.png 에서 얼굴만 자름(옛 시험 그림)"},
  "3": {"file": "portraits/03_아이젠.png", "zoom": 1, "fx": 0.5, "fy": 0.5, "src": "임시: design/test/시험22장_1208.png 에서 얼굴만 자름(옛 시험 그림)"},
  "4": {"file": "portraits/04_제리에.png", "zoom": 1, "fx": 0.5, "fy": 0.5, "src": "임시: design/test/시험22장_1208.png 에서 얼굴만 자름(옛 시험 그림)"},
  "5": {"file": "portraits/05_코넬리아.png", "zoom": 1, "fx": 0.5, "fy": 0.5, "src": "임시: design/test/시험22장_1208.png 에서 얼굴만 자름(옛 시험 그림)"},
  "6": {"file": "portraits/06_유페미아.png", "zoom": 1, "fx": 0.5, "fy": 0.5, "src": "임시: design/test/시험22장_1208.png 에서 얼굴만 자름(옛 시험 그림)"},
  "7": {"file": "", "zoom": 3.2, "fx": 0.5, "fy": 0.13, "src": "그림 없음 — PC가 고른 그림을 넣을 자리: portraits/07_세베루스.png"},
  "8": {"file": "portraits/08_아글라이아.png", "zoom": 1, "fx": 0.5, "fy": 0.5, "src": "임시: design/test/시험22장_1208.png 에서 얼굴만 자름(옛 시험 그림)"},
  "9": {"file": "portraits/09_바론.png", "zoom": 1, "fx": 0.5, "fy": 0.5, "src": "임시: design/test/시험22장_1208.png 에서 얼굴만 자름(옛 시험 그림)"},
  "10": {"file": "portraits/10_길버트.png", "zoom": 1, "fx": 0.5, "fy": 0.5, "src": "임시: design/test/시험22장_1208.png 에서 얼굴만 자름(옛 시험 그림)"},
  "11": {"file": "portraits/11_리본즈.png", "zoom": 1, "fx": 0.5, "fy": 0.5, "src": "임시: design/test/시험22장_1208.png 에서 얼굴만 자름(옛 시험 그림)"},
  "12": {"file": "portraits/12_헤르타.png", "zoom": 1, "fx": 0.5, "fy": 0.5, "src": "임시: design/test/시험22장_1208.png 에서 얼굴만 자름(옛 시험 그림)"},
  "13": {"file": "portraits/13_타츠야.png", "zoom": 1, "fx": 0.5, "fy": 0.5, "src": "임시: design/test/시험22장_1208.png 에서 얼굴만 자름(옛 시험 그림)"},
  "14": {"file": "portraits/14_미유키.png", "zoom": 1, "fx": 0.5, "fy": 0.5, "src": "임시: design/test/시험22장_1208.png 에서 얼굴만 자름(옛 시험 그림)"},
  "15": {"file": "portraits/15_우르키오라.png", "zoom": 1, "fx": 0.5, "fy": 0.5, "src": "임시: design/test/시험22장_1208.png 에서 얼굴만 자름(옛 시험 그림)"},
  "16": {"file": "portraits/16_렌.png", "zoom": 1, "fx": 0.5, "fy": 0.5, "src": "임시: design/test/시험22장_1208.png 에서 얼굴만 자름(옛 시험 그림)"},
  "17": {"file": "portraits/17_크루제.png", "zoom": 1, "fx": 0.5, "fy": 0.5, "src": "임시: design/test/시험22장_1208.png 에서 얼굴만 자름(옛 시험 그림)"},
  "18": {"file": "", "zoom": 3.2, "fx": 0.5, "fy": 0.13, "src": "그림 없음 — PC가 고른 그림을 넣을 자리: portraits/18_다이카쿠.png"},
  "19": {"file": "portraits/19_시즈카.png", "zoom": 1, "fx": 0.5, "fy": 0.5, "src": "임시: design/test/시험22장_1208.png 에서 얼굴만 자름(옛 시험 그림)"},
  "20": {"file": "portraits/20_아서.png", "zoom": 1, "fx": 0.5, "fy": 0.5, "src": "임시: design/test/시험22장_1208.png 에서 얼굴만 자름(옛 시험 그림)"},
  "21": {"file": "portraits/21_가웨인.png", "zoom": 1, "fx": 0.5, "fy": 0.5, "src": "임시: design/test/시험22장_1208.png 에서 얼굴만 자름(옛 시험 그림)"},
  "22": {"file": "portraits/22_랜슬롯.png", "zoom": 1, "fx": 0.5, "fy": 0.5, "src": "임시: design/test/시험22장_1208.png 에서 얼굴만 자름(옛 시험 그림)"},
  "23": {"file": "portraits/23_레오니다스.png", "zoom": 1, "fx": 0.5, "fy": 0.5, "src": "임시: design/test/시험22장_1208.png 에서 얼굴만 자름(옛 시험 그림)"},
  "24": {"file": "", "zoom": 3.2, "fx": 0.5, "fy": 0.13, "src": "그림 없음 — PC가 고른 그림을 넣을 자리: portraits/24_뱌쿠야.png"},
  "25": {"file": "", "zoom": 3.2, "fx": 0.5, "fy": 0.13, "src": "그림 없음 — PC가 고른 그림을 넣을 자리: portraits/25_세키.png"},
  "26": {"file": "", "zoom": 3.2, "fx": 0.5, "fy": 0.13, "src": "그림 없음 — PC가 고른 그림을 넣을 자리: portraits/26_프론탈.png"},
  "27": {"file": "", "zoom": 3.2, "fx": 0.5, "fy": 0.13, "src": "그림 없음 — PC가 고른 그림을 넣을 자리: portraits/27_히자쿠라.png"},
  "28": {"file": "", "zoom": 3.2, "fx": 0.5, "fy": 0.13, "src": "그림 없음 — PC가 고른 그림을 넣을 자리: portraits/28_엘멜로이_2세.png"}
};
