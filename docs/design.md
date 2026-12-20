# 設計メモ

縦スクロールシューティングを pygame で作る。
学習しながら作るので、この設計は「たたき台」。作りながら見直していく。

## 1. 仕様（何を作るか）

| 項目 | 内容 |
|---|---|
| 画面 | 縦長 600×800 |
| 自機 | 矢印キーで移動、スペース押しっぱなしで一定間隔（`FIRE_INTERVAL`）ごとに弾を撃つ |
| 敵 | 上から出てきて下に進む。弾が当たると消えてスコア加算 |
| 終了条件 | 敵にぶつかったらゲームオーバー。R キーで最初からやり直す |
| 見た目 | 画像（`assets/`）。読み込みは `load_image` で 1 回だけ |

## 2. ゲームループ

1秒に60回、次を繰り返す。**更新と描画は分ける。**

```
while 実行中:
    dt = 前フレームからの経過秒数
    1. 入力を受け取る   (handle_events)  … 終了は Game、それ以外は今の場面へ
    2. 状態を更新する   (scene.update)   … 移動・当たり判定・スコア
    3. 画面に描く       (scene.draw)     … 背景 → キャラ → UI
    4. 画面に出す       (flip)           … Game が 1 回だけ
```

中身（2・3）は今の場面（シーン）に任せる。Game は今どの場面かを知らない。

## 3. ファイル構成とクラス

```
src/shooter/
├─ __init__.py   … 入口。Game を作って run() するだけ
├─ settings.py   … 定数（数字）置き場
├─ game.py       … Game：ゲームループと全体の管理（監督）
├─ scenes.py     … Scene / TitleScene / PlayScene / GameOverScene：場面
├─ player.py     … Player：自機
├─ bullet.py     … Bullet：弾
├─ enemy.py      … Enemy：敵
├─ image.py      … load_image()：画像を読む（同じ画像は 1 回だけ読む）
└─ assets/       … 画像素材（Kenney「Space Shooter Redux」、CC0）
```

- Player / Bullet / Enemy は `pygame.sprite.Sprite` を継承し、
  `__init__`（image と rect を用意）と `update(dt)`（自分で動く）を持つ
- image は `load_image(ファイル名, 大きさ)` で用意する。`functools.cache` で、同じ画像は最初の 1 回だけ読んで全員で使い回す
- PlayScene は全員に `update(dt)` を呼び、全員を描くだけ。キャラの動き方は知らない

### シーン（場面）

画面の種類ごとに、入力・更新・描画のルールをクラスにまとめる。
劇場（Game）と演目（Scene）の関係。劇場は今の演目に「入力を渡して・進めて・描かせる」だけ。

| 担当 | 持つもの |
|---|---|
| Game | 画面・時計・ゲームループ・終了（QUIT / ESC）・`flip`・今の場面 `scene`・`change_scene()` |
| 各場面 | その場面で使うデータ（自機・グループ・スコア・フォントなど） |

親クラス `Scene` は、場面が必ず持つ 3 つのメソッドを決める。中身は全部「何もしない」。
子クラスで書かなかったメソッドは、親の「何もしない」が使われる。

| メソッド | 役目 |
|---|---|
| `handle_event(event)` | イベントを 1 つ受け取る |
| `update(dt)` | 1 フレームぶん進める |
| `draw(screen)` | 描く（`flip` はしない） |

| 場面 | 何をする | 次の場面へ |
|---|---|---|
| `TitleScene` | ゲーム名と PRESS SPACE を出す。`update` は書かない。ゲームはここから始まる | スペース → 新しい `PlayScene` |
| `PlayScene` | 遊ぶ。スペース押しっぱなしで撃つ（`update` で見るので `handle_event` は書かない） | 敵にぶつかる → `GameOverScene` |
| `GameOverScene` | 止まった遊ぶ画面の上に GAME OVER。`update` は書かない（止まる） | R キー → 新しい `PlayScene` |

```
TitleScene ──（スペース）──▶ PlayScene ──（敵にぶつかる）──▶ GameOverScene ──（R）──▶ 新しい PlayScene
```

- `TitleScene` は自分で背景を塗る。`GameOverScene` は `PlayScene` の絵の上に重ねるので塗らないが、タイトルは下に何もないため

- 場面を切りかえるのは、その場面自身（いつ終わるかを一番よく知っているから）
- リトライは新しい `PlayScene` を作るだけ。`__init__` で全部が最初の状態になるので、`reset()` はいらない
- `GameOverScene` は止まった `PlayScene` を覚えておき、その `draw` を呼んでから GAME OVER を重ねる
- `flip` は Game で 1 回だけ。場面の `draw` に書くと、重ねて描く途中の画面が見えてチカチカする
- 場面のクラスは `scenes.py` 1 つにまとめる。お互いを使うので、ファイルを分けると循環 import になる

### キャラの管理（Sprite Group）

グループは `PlayScene` が持つ。

| グループ | 用途 |
|---|---|
| `all_sprites` | 全キャラ。まとめて update・描画する |
| `bullets` | 弾だけ。当たり判定用 |
| `enemies` | 敵だけ。当たり判定用 |

## 4. ルール

- 数字は `settings.py` にだけ書く（コードに直接書かない）
- 移動は「1秒あたりの速さ × dt」で計算する（PCの性能で速さが変わらないように）
  - `dt = clock.tick(FPS) / 1000`
- キャラは自分の動きだけを担当し、他のキャラのことは知らない
- キャラ同士の関係（当たり判定・スコア）は PlayScene が担当する
- 画面の種類ごとの違いは `if` で分けずに、シーンのクラスで分ける
- 1 回押したときの入力は `handle_event`（KEYDOWN）、押している間ずっと続く入力は `update` で `key.get_pressed()` を見る

## 5. 作る順番

1. ウィンドウを出して、自機を動かす
2. 弾を撃てるようにする
3. 敵を出す
4. 当たり判定とスコア
5. ゲームオーバーとリトライ（ここでシーン管理を導入）
6. タイトル画面（`TitleScene` を足す）
7. 画像に差し替える（`image.py` を足す）
8. 押しっぱなしで連射する（連射間隔）

## 6. 後で決めること

- 敵の出現パターン・速さ・数
- スコアの点数
- 音
- ゲームオーバーの後にタイトルへ戻すか（今は R で `PlayScene` に戻る）
- ゲームオーバー画面の見た目（今は GAME OVER の文字だけ。最終スコアや「R でリトライ」の案内を出すか）
