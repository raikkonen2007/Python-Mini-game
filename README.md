<h1 align="center">Python Mini Games</h1>

<p align="center">Python과 Pygame으로 만든 심심풀이 미니게임 모음<br><i>똥 피하기와 풍선 터트리기를 메뉴 하나로 즐길 수 있습니다.</i></p>

<p align="center">
  <a href="https://raikkonen2007.github.io/Python-Mini-game/"><img src="https://img.shields.io/badge/Play-in%20browser-ff7043?style=flat&logo=googlechrome&logoColor=white" alt="Play in browser"/></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat&logo=python&logoColor=white" alt="Python 3.10+"/>
  <img src="https://img.shields.io/badge/pygame--ce-2.4%2B-4CAF50?style=flat" alt="pygame-ce"/>
  <img src="https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey?style=flat" alt="Platform"/>
</p>

<p align="center"><img src="docs/menu.png" width="560" alt="메인 메뉴"/></p>

---

## 목차

- [게임 소개](#게임-소개)
- [주요 기능](#주요-기능)
- [웹에서 플레이](#웹에서-플레이)
- [설치 및 실행](#설치-및-실행)
- [조작법](#조작법)
- [난이도](#난이도)
- [폴더 구성](#폴더-구성)

## 게임 소개

<table>
  <tr>
    <td align="center" width="50%"><img src="docs/dirty_ddong.png" width="260" alt="Dirty DDong"/></td>
    <td align="center" width="50%"><img src="docs/balloon_pang.png" width="360" alt="Balloon Pang"/></td>
  </tr>
  <tr>
    <td valign="top">
      <b>💩 Dirty DDong</b><br>
      하늘에서 떨어지는 똥을 피하세요. 하나 피할 때마다 점수가 오르고, 10개마다 레벨이 올라 똥이 더 많이, 더 빨리 떨어집니다.
    </td>
    <td valign="top">
      <b>🎈 Balloon Pang</b><br>
      튀어 다니는 풍선을 화살로 맞혀 쪼개세요. 풍선은 맞을 때마다 작게 나뉘고, 제한 시간 안에 모두 터트리면 남은 시간만큼 보너스 점수를 받습니다.
    </td>
  </tr>
</table>

## 주요 기능

- **런처 메뉴**: 게임과 난이도를 고르고 바로 시작, 끝나면 **다시 하기** 또는 메뉴로
- **난이도 3단계** (EASY / NORMAL / HARD): 속도, 개수, 제한 시간, 점수 배율이 달라짐
- **점점 어려워지는 진행**: 똥 피하기는 레벨이 오를수록 빨라지고 개수도 늘어남
- **효과음**: 피하기, 레벨 업, 발사, 풍선 터짐, 게임 오버 등 (코드로 합성해서 별도 파일 없음)
- **연출**: 부딪히면 화면 흔들림, 터질 때 파티클, 떠오르는 점수
- **최고 점수 저장**: 게임·난이도별로 기록하고 새 기록이면 표시
- **일시정지**, 창 크기에 맞춰 화면 확대
- **픽셀 단위 충돌 판정**: 이미지의 투명한 여백에는 부딪히지 않음

<p align="center"><img src="docs/result.png" width="480" alt="결과 화면"/></p>

## 웹에서 플레이

설치 없이 브라우저에서 바로 할 수 있습니다: **[raikkonen2007.github.io/Python-Mini-game](https://raikkonen2007.github.io/Python-Mini-game/)**

- 처음 열면 파이썬 런타임을 받느라 몇 초 걸립니다. 화면을 한 번 클릭하면 시작해요 (브라우저가 소리를 내려면 클릭이 필요합니다).
- 최고 점수는 브라우저에 저장됩니다.
- `main`에 push하면 GitHub Actions가 [pygbag](https://github.com/pygame-web/pygbag)으로 웹 버전을 다시 빌드해서 올립니다.

## 설치 및 실행

Python 3.10 이상이 필요합니다.

```bash
git clone https://github.com/raikkonen2007/Python-Mini-game.git
cd Python-Mini-game
pip install -r requirements.txt
python main.py
```

> **참고:** 예전 `pygame`이 이미 설치되어 있다면 `pygame-ce`와 충돌할 수 있습니다. `pip uninstall pygame` 후 설치하세요.

## 조작법

| 키 | 메뉴 | 게임 중 |
|---|---|---|
| `←` `→` (또는 `A` `D`) | 게임 / 난이도 고르기 | 이동 |
| `↑` `↓` | 게임 줄 ↔ 난이도 줄 이동 | (풍선팡) `↑` 로도 발사 |
| `Space` | 시작 | (풍선팡) 화살 발사 |
| `Enter` | 시작 | 결과 화면에서 다시 하기 |
| `P` / `Esc` | `Esc` 종료 | 일시정지 (일시정지 중 `Esc` → 메뉴) |
| `M` | 효과음 켜기/끄기 | 효과음 켜기/끄기 |

## 난이도

| | EASY | NORMAL | HARD |
|---|---|---|---|
| 속도 | 0.85배 | 1배 | 1.2배 |
| 똥: 처음 동시에 떨어지는 수 | 1 | 2 | 3 |
| 풍선: 처음 큰 풍선 수 | 1 | 2 | 3 |
| 풍선: 제한 시간 | 120초 | 100초 | 90초 |
| 풍선: 동시에 쏠 수 있는 화살 | 3 | 2 | 1 |
| 점수 배율 | 1배 | 1.5배 | 2배 |

최고 점수는 `~/.python-mini-game/scores.json`에 저장됩니다.

## 폴더 구성

```
main.py                 실행 파일
minigames/
├─ app.py               창과 메인 루프, 장면 전환
├─ config.py            화면·난이도 설정
├─ audio.py             효과음 합성
├─ effects.py           흔들림·파티클·떠오르는 글자
├─ storage.py           최고 점수 저장
├─ ui.py                글자 그리기 도우미
├─ scenes/              메뉴, 결과 화면
└─ games/               Dirty DDong, Balloon Pang
assets/                 게임 이미지
docs/                   README 스크린샷
.github/workflows/      웹 버전 자동 빌드·배포
```
