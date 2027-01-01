# pygame メモ

開発中に pygame・ゲーム開発の仕組みについて調べたこと・聞いたことのまとめ。
書き方・引数・返り値だけをさっと引きたいときは [pygame 逆引きリファレンス](pygame-reference.md)。

## 目次

- [ゲームループの順番（入力 → 更新 → 描画）](#ゲームループの順番入力--更新--描画)
- [dt（デルタタイム）](#dtデルタタイム)
- [pygame.display.set_mode と Surface](#pygamedisplayset_mode-と-surface)
- [Rect（四角形の位置と大きさ）](#rect四角形の位置と大きさ)
- [文字を描く（Font と render）](#文字を描くfont-と-render)
- [描画まわりのメソッドの整理](#描画まわりのメソッドの整理)
- [Surface の作り方いろいろ（画像ファイル・図形）](#surface-の作り方いろいろ画像ファイル図形)
- [Sprite Group（キャラをまとめる箱）](#sprite-groupキャラをまとめる箱)
- [斜め移動が速くなる問題と Vector2](#斜め移動が速くなる問題と-vector2)
- [8 方向移動とスティック（アナログ）移動](#8-方向移動とスティックアナログ移動)
- [Rect は整数しか持てない（小数の移動がズレる）](#rect-は整数しか持てない小数の移動がズレる)
- [当たり判定の形（四角・円・マスク）](#当たり判定の形四角円マスク)
- [当たり判定の関数の使い分け（spritecollideany / spritecollide / groupcollide）](#当たり判定の関数の使い分けspritecollideany--spritecollide--groupcollide)
- [連射間隔（押しっぱなしで撃ち続ける）](#連射間隔押しっぱなしで撃ち続ける)
- [画面のちらつきと vsync](#画面のちらつきと-vsync)
- [ホーミング（少しずつ曲がって追いかける）](#ホーミング少しずつ曲がって追いかける)
- [日本語入力にキーを取られないようにする](#日本語入力にキーを取られないようにする)
- [背景に奥行きを出す（近い物ほど速く流す）](#背景に奥行きを出す近い物ほど速く流す)
- [色の表し方（赤・緑・青）](#色の表し方赤緑青)

---

## ゲームループの順番（入力 → 更新 → 描画）

**1 フレームは「入力 → 更新 → 描画」の順。描画を最後にすると、そのフレームで起きたことがすぐ画面に出る。**

### 描画を更新の前にすると 1 フレーム遅れる

右キーを押したフレームで比べる（自機は x=100 にいて、1 フレームで 5 動く）：

| 順番 | 入力 | 1 つ目 | 2 つ目 | 画面に出る位置 |
|---|---|---|---|---|
| 入力 → 更新 → 描画 | 右を押す | 更新：x=105 | 描画：105 を描く | **105（押したらすぐ動く）** |
| 入力 → 描画 → 更新 | 右を押す | 描画：100 を描く | 更新：x=105 | 100（動いて見えるのは次のフレーム） |

- 描画を先にすると、画面はいつも「1 つ前のフレームの状態」になる（60 FPS で約 0.017 秒の遅れ）
- 当たり判定も同じ。ぶつかったことは更新でわかるので、更新の後に描けば、ぶつかったフレームで GAME OVER が出る

### たとえ

| 順番 | たとえ |
|---|---|
| 入力 → 更新 → 描画 | 注文を聞く → 料理を作る → 出す |
| 入力 → 描画 → 更新 | 注文を聞く → 前の料理を出す → 作る |

```python
while self.running:
    dt = self.clock.tick(FPS) / 1000
    self.handle_events()          # 入力
    self.scene.update(dt)         # 更新：動かす・当たり判定
    self.scene.draw(self.screen)  # 描画：最新の状態を描く
    pygame.display.flip()         # 表に出す
```

---

## dt（デルタタイム）

**前のフレームから今までに経過した時間（秒）。**

### なぜ必要か

FPS は目標値で、実際の 1 秒あたりの更新回数は PC の性能や処理の重さで変わる。
「1 フレームに 5px 進む」と書くと、更新回数が少ない PC ではゲーム全体が遅くなる（処理落ち）。

| 書き方 | 速い PC（60 回/秒） | 遅い PC（30 回/秒） |
|---|---|---|
| `x += 5`（1 フレームあたり） | 300px/秒 | 150px/秒 ← 遅くなる |
| `x += 300 * dt`（1 秒あたり） | 300px/秒 | 300px/秒 ← 同じ |

dt を掛けると、更新回数が少ないときは 1 回に大きく進むので、1 秒あたりの距離が揃う。

### pygame での取り方

```python
dt = self.clock.tick(FPS) / 1000   # tick() はミリ秒を返すので秒に直す
```

`clock.tick(FPS)` は「FPS を超えないように待つ」と「前回からの経過ミリ秒を返す」を同時にやってくれる。

---

## pygame.display.set_mode と Surface

**ウィンドウを作り、そこに描くための画用紙（Surface）を返す。描いたものは `flip()` で初めて画面に出る。**

```python
self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))  # タプル 1 つで渡す
```

- `pygame.init()` の後に 1 回だけ呼び、戻り値を使い回す
- `set_mode(600, 800)` はエラー。`set_mode((600, 800))` とカッコが二重になる

### Surface（画用紙）

- 絵を描ける板。画面も自機の `image` も同じ Surface
- 自機の小さい画用紙を、画面の大きい画用紙に貼り付けて描いている

### 描く → flip で見せる

| 処理 | たとえ |
|---|---|
| `fill` / `draw` | 舞台裏で準備する |
| `pygame.display.flip()` | 幕を開けて見せる |

描きかけの絵が見えないので、チラつかない。

### 座標

左上が (0, 0)。x は右、**y は下**に行くほど大きい。上に動く = y を減らす。

---

## Rect（四角形の位置と大きさ）

**位置と大きさを持った四角形。四角形のいろいろな場所を名前で読み書きでき、代入すると四角形ごと動く。**

- `surface.get_rect()` で、その Surface と同じ大きさの Rect が取れる（画面なら `self.screen.get_rect()`）
- Sprite の `self.rect` も Rect

### image と rect の分担

**Rect は「画面のどこからどこまで」という範囲。四角形を画面の上に描き表すには、大きさだけでなく位置も必要なので、4 つの数字 (x, y, 幅, 高さ) で持つ。**

| | image（Surface） | rect（Rect） |
|---|---|---|
| 持っているもの | 絵の中身（色の点の集まり）と大きさ | 位置と大きさ（数字 4 つ） |
| たとえ | 車 | 駐車場の白線の枠 |
| 使う場面 | 描くとき（何を描くか） | 描くとき（どこに描くか）・動かすとき・当たり判定 |

- 分けておくと、動かすときや当たり判定は数字 4 つの rect だけで済み、重い絵には触らなくていい
- 大きさは普通 `image.get_rect()` で image に合わせるが、別物なので位置は rect にしかない

**image を rect に貼るのではない。** rect は絵を持てない（ただの数字）。`screen.blit(image, rect)` は、image を**画面に直接**貼り、貼る位置として rect の左上だけを使う。rect の大きさは描画では使われない（わざと 5×5 の Rect を渡しても、40×30 の絵がそのまま描かれる。pygame 2.6.1 で確認）。

```
screen（画用紙） ← image（シール）を貼る
                    ↑ 貼る場所は rect の左上 (x, y) を見て決める
```

### よく使う名前（600×800 の画面の場合）

| 名前 | 意味 | 値 |
|---|---|---|
| `left` / `right` | 左端 / 右端の x | 0 / 600 |
| `top` / `bottom` | 上端 / 下端の y | 0 / 800 |
| `centerx` / `centery` | 真ん中の x / y | 300 / 400 |
| `center` | 真ん中 `(x, y)` | (300, 400) |
| `midbottom` | 下辺の真ん中 `(x, y)` | (300, 800) |
| `width` / `height` | 幅 / 高さ | 600 / 800 |

### 代入すると動く

```python
self.rect = self.image.get_rect(midbottom=(300, 760))  # 作るときに位置を指定
self.rect.left = 0                                      # 左端が 0 になるように移動（大きさはそのまま）
```

### get_rect() で位置を指定する

`surface.get_rect(場所の名前=値)` で、「四角形のその場所」を「その値」に合わせて作る。大きさは画像から自動で決まるので、書くのは位置だけ。何も書かないと左上 (0, 0) に置かれる。

**get_rect は「情報を取るだけ」ではなく、呼ぶたびに新しい Rect を作って返す。** Surface 自体は位置を持っていない。位置を持つのは返ってきた Rect なので、`self.rect` に入れて覚えておく（pygame 2.6.1 で確認）：

```python
a = img.get_rect(left=100, bottom=0)  # (100, -30, 40, 30)  新しい Rect
a.x = 500                             # a だけが動く
img.get_rect()                        # (0, 0, 40, 30)  img は何も覚えていない
```

| 場所の名前 | 種類 | 渡す値 |
|---|---|---|
| `left` `right` `centerx` | 縦の線（x だけ） | 数字 1 つ |
| `top` `bottom` `centery` | 横の線（y だけ） | 数字 1 つ |
| `center` `midtop` `midbottom` `topleft` など | 点 | `(x, y)` のタプル |

- 点：四角形の 1 か所（角・辺の真ん中・中心）。縦横両方が要るので `(x, y)`
- 線：辺 1 本。`bottom` は横に伸びた辺なので y だけ、`left` は縦に伸びた辺なので x だけで決まる

```
  topleft     midtop     topright
     ●──────────●──────────●   ← top
     │                     │
 left│        center       │right
     ●          ●          ●
     │                     │
     ●──────────●──────────●   ← bottom
 bottomleft  midbottom  bottomright
```

x を決める名前と y を決める名前を 1 つずつ書けば組み合わせられる。40×30 の画像の場合（pygame 2.6.1 で確認）：

```python
image.get_rect()                       # (0, 0, 40, 30)
image.get_rect(center=(100, 100))      # (80, 85, 40, 30)
image.get_rect(left=50, bottom=0)      # (50, -30, 40, 30)  画面の上の外に置ける
```

**Rect を表示すると `(left, top, width, height)` の順で出る。** 下端（bottom）を指定しても、表示されるのは上端（top）。`bottom=0` で高さ 30 なら、top = 0 − 30 = **−30**。y は上に行くほど小さいので、マイナスは画面より上（外）を意味する。

### `center=screen_rect.center` のように名前が 2 回出てくる理由

**`=` の左は「新しく作る四角形のどこを」、右は「どこに合わせるか（値）」。同じ名前になるのは「自分の真ん中を、画面の真ん中に」と同じ場所どうしを合わせたいときだけ。**

```python
text.get_rect(center=self.screen.get_rect().center)
#             ~~~~~~ ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
#             文字の真ん中を   画面の真ん中 (300, 400) に合わせる
```

| 書き方 | 左（自分のどこ） | 右（どこに） | 結果 |
|---|---|---|---|
| `text.get_rect(center=screen_rect.center)` | 文字の真ん中 | 画面の真ん中 | 画面の中央に置く |
| `image.get_rect(bottom=bounds.top)`（敵） | 敵の下端 | 画面の上端 | 画面のすぐ上の外に置く |

- 左はキーワード引数の名前（決まった名前しか書けない）、右はただの値。`center=(300, 400)` と数字で書いても同じ
- 名前が同じなのはたまたま。敵のように左右で違う名前になることも多い

**Surface が決めるのは大きさだけで、位置は決めない。** だから登場人物が 2 人いる。

| 登場人物 | 決めること |
|---|---|
| `text`（文字の Surface） | 四角形の大きさ（303×49） |
| `self.screen`（画面） | 四角形を置く場所（真ん中 = (300, 400)） |

1 行の書き方は、次の 2 行をまとめたもの（pygame 2.6.1 で同じ結果を確認）：

```python
text_rect = text.get_rect()                       # (0, 0, 303, 49)    大きさだけ決まる。位置は左上
text_rect.center = self.screen.get_rect().center  # (149, 376, 303, 49) 真ん中へ動かす
```

---

## 文字を描く（Font と render）

**`font.render(...)` は、文字を描いた Surface（画像）を返す。あとは自機の image と同じように blit する。**

| 書き方 | 返すもの | たとえ |
|---|---|---|
| `pygame.font.Font(None, 72)` | `Font` | はんこ（文字の形と大きさ） |
| `font.render("GAME OVER", True, 色)` | `Surface`（大きさは文字に合わせて自動。72 なら 303×49） | はんこを押した紙 |

```python
text = self.game_over_font.render("GAME OVER", True, GAME_OVER_COLOR)  # この時点で text は Surface
self.screen.blit(text, text_rect)
```

- 2 つ目の `True` はアンチエイリアス（文字のふちをなめらかにする）
- Font は `__init__` で 1 回作る。render は文字が変わるなら毎フレーム呼ぶ（スコアなど）

### `Font(None, 36)` の None

**1 つ目の引数はフォントファイルの場所。`None` は「ファイルは指定しない。pygame に入っている標準フォント（freesansbold.ttf）を使う」という意味。** 2 つ目は文字の大きさ。

| 書き方 | 使うフォント |
|---|---|
| `pygame.font.Font(None, 36)` | pygame の標準フォント |
| `pygame.font.Font("assets/xxx.ttf", 36)` | 自分で用意したフォントファイル |
| `pygame.font.SysFont("meiryo", 36)` | PC に入っているフォントを名前で探す |

- 標準フォントは英数字だけ。**日本語は表示できない**（「あ」を render すると幅 10 の小さな絵になり、文字にならない。pygame 2.6.1 で確認）
- 日本語を出したいときは、日本語の入ったフォントファイルか SysFont を使う

---

## 描画まわりのメソッドの整理

**描画は「絵を作る → 塗る → 画面に貼る → 見せる」の 4 段階。メソッドが多いのは、段階ごとに担当が分かれているから。**

| 段階 | メソッド | 誰のメソッド | やること |
|---|---|---|---|
| 作る | `pygame.Surface((幅, 高さ))` | pygame | 白紙の絵を作る |
| 作る | `font.render(文字, True, 色)` | Font | 文字を描いた絵を作る |
| 塗る | `surface.fill(色)` | Surface | 絵全体を 1 色で塗る（画面なら背景を塗って前のフレームを消す） |
| 場所 | `surface.get_rect(...)` | Surface | 貼る場所と大きさの Rect を作る |
| 貼る | `screen.blit(絵, 場所)` | Surface | 絵を 1 枚、画面に貼る |
| 貼る | `group.draw(screen)` | Group | 中の全員を blit する（for で blit を回すのと同じ） |
| 見せる | `pygame.display.flip()` | pygame | 裏で描いた画面を、まとめて表に出す |

```python
def draw(self):
    self.screen.fill(BG_COLOR)                 # 塗る：前のフレームを消す
    self.all_sprites.draw(self.screen)         # 貼る：キャラ全員
    score_image = self.font.render(...)        # 作る：文字の絵
    self.screen.blit(score_image, SCORE_POS)   # 貼る：文字
    pygame.display.flip()                      # 見せる
```

- Game の `draw()`（自分で作ったメソッド）と Group の `draw()`（pygame のメソッド）は、名前が同じだけの別物
- 後から貼ったものが上に重なる。だから 背景 → キャラ → 文字 の順

### flip と display.update のちがい

**引数なしの `pygame.display.update()` は `flip()` と同じで、画面全体を表に出す。Rect を渡すと、その部分だけを表に出す。**

| 書き方 | 表に出す範囲 |
|---|---|
| `pygame.display.flip()` | 画面全体 |
| `pygame.display.update()` | 画面全体（flip と同じ） |
| `pygame.display.update(rect)` / `update([rect, ...])` | 渡した四角の部分だけ |

- 一部だけ出すのは、変わったところだけを書き直して速くするための工夫（昔の遅い PC 向け）
- 毎フレーム `fill` で画面全体を塗り直すゲームでは、全体が変わるので `flip()` で十分
- `Group.update()` や `scene.update()` とは名前が同じだけの別物。こちらは「キャラを動かす」、display.update は「画面を表に出す」

---

## Surface の作り方いろいろ（画像ファイル・図形）

**image は Surface でさえあればよい。白紙を塗る以外に、画像ファイルを読み込んだり、図形を描いたりして作れる。rect・blit・当たり判定はそのまま使える。**

| 作り方 | 書き方 | 大きさ |
|---|---|---|
| 白紙を 1 色で塗る（今のやり方） | `pygame.Surface((40, 40))` → `.fill(色)` | 自分で指定 |
| 画像ファイルを読む | `pygame.image.load("assets/player.png").convert_alpha()` | 画像ファイルの大きさ |
| 図形を描く | 透明な Surface に `pygame.draw.circle(surface, 色, 中心, 半径)` など | 自分で指定 |
| 文字 | `font.render(...)` | 文字に合わせて自動 |

```python
self.image = pygame.image.load("assets/player.png").convert_alpha()
self.image = pygame.transform.scale(self.image, (PLAYER_WIDTH, PLAYER_HEIGHT))  # 大きさをそろえる
self.rect = self.image.get_rect(midbottom=...)   # ここから下は今までと同じ
```

- `convert_alpha()` は、画面に貼りやすい形に変換して描画を速くする（透明も保つ）。**`set_mode` の後でないとエラー**（`No video mode has been set`。pygame 2.6.1 で確認）
- 読み込みは `__init__` で 1 回。毎フレーム load すると重い。同じ絵の敵がたくさん出るなら、1 回読んだ絵を使い回すとよい
- `transform.scale` で大きさを変えられる（64×48 の画像 → 40×30 を確認）

---

## Sprite Group（キャラをまとめる箱）

**Sprite をまとめて入れる箱。中の全員に update や描画を 1 行でやらせられる。**

```python
self.all_sprites = pygame.sprite.Group()   # 空の箱
self.all_sprites.add(self.player)          # 入れる
self.all_sprites.update(dt)                # 全員の update(dt) を呼ぶ
self.all_sprites.draw(self.screen)         # 全員の image を rect の位置に描く
```

たとえ：Group はクラス、Sprite は生徒。先生（Game）が「みんな動いて」と言えば、生徒は自分のやり方で動く。先生は動き方を知らなくていい。

### よく使うもの

| 書き方 | やること |
|---|---|
| `group.add(sprite)` | 箱に入れる |
| `group.update(dt)` | 全員の `update(dt)` を呼ぶ |
| `group.draw(surface)` | 全員を描く（`image` と `rect` を使うので名前は変えない） |
| `sprite.kill()` | 入っている**全部の**箱から取り出す |
| `len(group)` | 何個入っているか |

### 1 つの Sprite を複数の箱に入れられる

敵は「全員用の箱」と「敵だけの箱」の両方に入れておくと、まとめて描きつつ、当たり判定では敵だけを調べられる。`kill()` で両方から一度に消える。

---

## 斜め移動が速くなる問題と Vector2

**縦横の向きをそのまま足すと、斜めは √2 倍（約 1.41 倍）速くなる。向きの長さを 1 にそろえる（正規化する）と直る。**

### なぜ √2 倍か

→↑ で `dx = 1, dy = -1`。進む距離は三角形の斜辺なので √(1² + 1²) = √2。

| キー | 向き | 長さ | 正規化後 |
|---|---|---|---|
| → | (1, 0) | 1 | (1, 0) |
| →↑ | (1, -1) | √2 | (0.707, -0.707) |

### pygame.math.Vector2

| 書き方 | 意味 |
|---|---|
| `pygame.math.Vector2(dx, dy)` | 向きをまとめる |
| `v.length()` | 長さ |
| `v.normalize()` | 長さを 1 にした新しいベクトルを返す |
| `v.x` / `v.y` | 中身 |

- `pygame.math` は pygame に入っているベクトル用のモジュール（`Vector2`, `Vector3`）
- `pygame.Vector2` と書いても同じもの（近道）
- Python 標準の `import math`（`sqrt`, `pi` など）とは別物

**長さ 0 のベクトルは normalize できない**（`ValueError`）。何も押していないときは正規化しない。

```python
direction = pygame.math.Vector2(1, -1)
if direction.length() > 0:
    direction = direction.normalize()   # (0.707, -0.707)
```

---

## 8 方向移動とスティック（アナログ）移動

**矢印キーの移動は「8 方向」。横と縦をそれぞれ -1・0・+1 の 3 通りで決めるので、3 × 3 = 9 通りから「止まっている」を引いて 8 つの向きになる。スティックの値をそのまま使うと、どの角度（360 度）にも動ける。**

```
  ↖  ↑  ↗
  ←  ・  →
  ↙  ↓  ↘
```

| | 8 方向 | どの角度にも（アナログ） |
|---|---|---|
| x・y の値 | -1・0・+1 だけ | -1.0〜+1.0 の細かい数（0.37 など） |
| 動ける向き | 上下左右と斜めの 8 つ | 360 度どこでも |
| 速さ | いつも同じ（normalize するので） | 倒した深さで変えることもできる |

スティックでもキーボードと同じ操作感にしたいときは、値を -1・0・+1 に丸めて「矢印キーを押した」とみなす。真ん中付近を 0 とみなす範囲は **遊び（デッドゾーン）** と呼ぶ。手を離してもスティックはぴったり 0.0 に戻らないことがあるので、遊びがないと勝手にじわじわ動く。

```python
x = joystick.get_axis(0)          # 左スティックの左右（-1.0〜+1.0）
if x < -0.5:
    direction.x -= 1              # ← キーと同じ
if x > 0.5:
    direction.x += 1              # → キーと同じ
```

- スティックの上下は、画面と同じく下がプラス
- アナログのまま使うときは、斜めに倒すと長さが 1 を超えることがあるので、1 に切りそろえる

---

## Rect は整数しか持てない（小数の移動がズレる）

**`rect.x += 小数` は毎回四捨五入される（pygame 2.6.1）。端数が積み重なって速さがズレる。位置は小数で別に持ち、rect には写すだけにする。**

### 何が起きるか

1 フレームの移動量 = 速さ × dt（60 FPS で dt ≒ 0.016〜0.017）。1 秒動かした実測：

| 速さ | 本当は | 実際 |
|---|---|---|
| 300 | 300 | 300 |
| 100 | 100 | 120 |
| 20 | 20 | 0（0.33 px が毎回 0 に丸められて動かない） |

正規化した斜め移動のように、1 フレームの移動量が小数になるとズレやすい。

### 直し方：小数の位置を別に持つ

| 役割 | 使うもの |
|---|---|
| 本当の位置（計算用、小数） | `self.pos`（`Vector2`） |
| 描画・当たり判定用（整数） | `self.rect` |

```python
# __init__（rect を作った後）
self.pos = pygame.math.Vector2(self.rect.center)

# update
self.pos += direction * SPEED * dt
self.rect.center = self.pos           # ここで初めて丸められる
before = self.rect.center
self.rect.clamp_ip(self.bounds)
if self.rect.center != before:        # 押し戻されたときだけ
    self.pos = pygame.math.Vector2(self.rect.center)
```

- 押し戻したのに pos を直さないと、pos だけ画面外へ進み続け、反対のキーを押してもしばらく戻らない
- 逆に、**毎フレーム** pos を rect から作り直すと、小数が毎回捨てられて元の問題に戻る（実測：速さ 100 で 120px/秒、速さ 20 で動かない）

---

## 当たり判定の形（四角・円・マスク）

**`spritecollideany` や `groupcollide` は、ふつう rect（四角）どうしが重なったかで判定する。絵が丸や変な形でも、当たり判定は四角になる。**

透明な部分（絵のすき間）に触れただけでも当たりになる。形に合わせたいときは、関数の最後に判定のしかたを渡す。

| 渡すもの | 判定の形 | 特徴 |
|---|---|---|
| なし（ふつう） | rect の四角 | 速い。今の色付き四角ならこれで十分 |
| `pygame.sprite.collide_circle` | 円 | 両方を円とみなす（rect から半径を決める）。丸いキャラ向け |
| `pygame.sprite.collide_mask` | 絵の形そのもの | 透明でない点が重なったときだけ当たり。正確だが重い |

```python
pygame.sprite.spritecollideany(self.player, self.enemies, pygame.sprite.collide_mask)
```

丸い敵（40×40 の円）と四角い自機の角だけが重なる配置で試した結果（pygame 2.6.1）：rect → 当たり、collide_mask → 当たらない。

- collide_mask を使うには、image を透明が使える形（`pygame.Surface(大きさ, pygame.SRCALPHA)`）で作る
- 四角から画像に差し替えても、判定のコード（`groupcollide` など）は書き直さなくてよい。判定は rect を見ていて、rect は `image.get_rect()` で作り直されるだけだから。ただし画像の周りに透明な余白があると、その余白も四角に含まれ「見た目は離れているのに当たる」ことがある。そのときは上の円・マスクや、rect を縮める方法で調整する
- シューティングでは、わざと当たり判定を絵より小さくすることも多い（自機がぎりぎりで避けられて気持ちいい）。`rect.inflate(-10, -10)` で上下左右を 5 ずつ縮めた四角が作れる

**指定しなければ四角のまま。** `spritecollide` も `groupcollide` も、最後に `pygame.sprite.collide_mask` を渡した所だけが絵の形になる。2 体だけを調べるときは `collide_mask(a, b)` を直接呼べる（重なっていなければ `None`）。

```python
pygame.sprite.spritecollide(self.boss, self.bullets, True, pygame.sprite.collide_mask)
```

このゲームの絵が四角の中で占める割合と、四角なら当たるのに絵は重なっていない位置の割合（2027-01-01 に計算）：

| 絵 | 四角の中で絵がある割合 |
|---|---|
| 自機 | 49% |
| 敵・ボス | 61% |
| 自機の弾・敵の通常弾 | 96% |
| 狙い弾 | 45% |
| 反射弾 | 43% |

| 組み合わせ | 四角だけ当たる位置 |
|---|---|
| 自機 と 通常弾 | 27% |
| 自機 と 狙い弾 | 38% |
| 自機 と 敵 | 25% |
| 敵 と 自機の弾 | 18% |

- 自分が当たる判定は、見た目より広いと「当たっていないのに減った」と感じる。敵に当てる判定は、少し広いほうが気持ちよく当たる

---

## 当たり判定の関数の使い分け（spritecollideany / spritecollide / groupcollide）

**当たったかどうかを知りたいだけなら `spritecollideany`。当たったものを消したい、または数えたいなら `spritecollide`。グループ同士なら `groupcollide`。**

| 関数 | 調べる組み合わせ | 返すもの | 当たったものを消す |
|---|---|---|---|
| `spritecollideany(sprite, group)` | 1 つ と グループ | 最初に当たった 1 つ（なければ `None`） | できない |
| `spritecollide(sprite, group, dokill)` | 1 つ と グループ | 当たったものの **リスト**（なければ `[]`） | `dokill=True` で消える |
| `groupcollide(g1, g2, kill1, kill2)` | グループ と グループ | `{g1 のもの: [当たった g2 のもの]}` の辞書 | それぞれ True/False で選ぶ |

ライフ制では、当たった弾を消す必要がある。消さないと、無敵が切れた瞬間に同じ弾にまた当たってしまう。だから `spritecollide(..., True)` を使う。

```python
if not self.player.is_invincible():          # 無敵中は判定しない
    hit = pygame.sprite.spritecollide(self.player, self.enemy_bullets, True)
    if hit:                                   # 空のリスト [] は False 扱い
        self.player.hit()
```

---

## 連射間隔（押しっぱなしで撃ち続ける）

**連射間隔は「次の弾を撃てるようになるまでの時間」。押しっぱなしで一定間隔ごとに撃つには、KEYDOWN イベントではなく `key.get_pressed()` で毎フレーム押されているかを見て、タイマーで間隔を空ける。**

| 撃ち方 | 仕組み | 結果 |
|---|---|---|
| KEYDOWN で撃つ | キーを押した瞬間に 1 回だけイベントが来る | 押しっぱなしでは 1 発だけ。連打すればいくらでも撃てる |
| get_pressed で毎フレーム撃つ | 押している間ずっと True | 1 秒に 60 発出て、弾がつながって線になる |
| get_pressed ＋ タイマー | 押している間、間隔が空いたら撃つ | 一定のテンポで撃ち続ける（シューティングでよくある形） |

タイマーは敵の出現（`spawn_timer`）と同じ考え方で、dt を足したり引いたりして時間を測る。

```python
self.cooldown -= dt                       # 待ち時間を減らす
if 押されている and self.cooldown <= 0:
    撃つ
    self.cooldown = 間隔                   # 撃ったら待ち時間をセット
```

- 間隔は秒で持つ（例：0.15 秒 → 1 秒に約 6〜7 発）。FPS が変わってもテンポが変わらない
- 間隔が短いほど簡単になり、長いほど難しくなる。ゲームの難しさを決める数字の 1 つ

---

## 画面のちらつきと vsync

**fps が足りていても、画面を差し替えるタイミングがモニターの表示とずれていると、チラついたりカクついたりして見える。`vsync`（モニターの表示に合わせて差し替える）をオンにすると直ることが多い。pygame では `pygame.SCALED` と一緒に使う。**

モニターは決まった間隔（60Hz なら約 16.7 ミリ秒ごと）で、上から順に表示し直している。

| | 絵を差し替えるタイミング | 見え方 |
|---|---|---|
| vsync オフ | ゲームの都合（`clock.tick` 任せ）。モニターとずれる | 表示の途中で差し替わり、上下で絵がずれる（ティアリング）。同じ絵が 2 回出たり 1 枚飛んだりして、チラつく・カクつく |
| vsync オン | モニターが次に表示し直す瞬間まで `flip` が待つ | 1 回の表示に 1 枚の絵がそろい、なめらか |

```python
screen = pygame.display.set_mode((600, 800), pygame.SCALED, vsync=1)
```

- `SCALED` をつけると、画面を出すのに GPU を使うようになる。vsync はその仕組みを使うので、`SCALED`（か OpenGL）なしでは効かない
- 測ってみると（M1 MacBook Air、60Hz）、vsync オフでも 59fps・1 フレームの処理は約 3 ミリ秒で余裕があった。ちらつきの原因は「重さ」ではなく「タイミング」だった
- 速い物（1 フレームで 10 ピクセル動く弾など）が飛び飛びに見えるのは、vsync とは別の話。60fps ならどのゲームでも起きる

---

## ホーミング（少しずつ曲がって追いかける）

**毎フレーム「今の進む向き」と「ねらう相手への向き」の角度の差を求め、1 フレームに曲がれる上限までだけ向きを回す。上限があるので、カクッと曲がらずにカーブを描いて追いかける。**

```python
to_target = pygame.Vector2(target.rect.center) - self.pos   # 相手への向き
angle = self.velocity.angle_to(to_target)                    # 何度回せばいいか
angle = (angle + 180) % 360 - 180                            # -180〜180 にそろえる
max_turn = TURN_SPEED * dt                                   # 1 フレームに曲がれる上限
angle = max(-max_turn, min(angle, max_turn))                 # 上限で切りそろえる
self.velocity = self.velocity.rotate(angle)                  # 向きを回す（速さは変わらない）
```

| 書き方 | 意味 |
|---|---|
| `a.angle_to(b)` | 向き a から b まで何度回せばいいか。270 や -348 のような値も返す（pygame 2.6.1 で確認） |
| `(angle + 180) % 360 - 180` | 270 → -90 のように、遠回りしない角度（-180〜180）にそろえる |
| `v.rotate(角度)` | v を回した新しい向き。長さ（速さ）はそのまま |

- 曲がる上限（1 秒に何度）がホーミングの強さ。小さいと大きくカーブして外れやすく、大きいとほぼ必ず当たる
- 相手が倒れたあとも追いかけないように、毎フレーム `target.alive()`（まだグループに入っているか）を確かめる

---

## 日本語入力にキーを取られないようにする

**文字を入力する場面がないゲームでは、`pygame.key.stop_text_input()` で文字入力を止める。**

pygame は、起動すると文字入力を受け付ける状態になる（名前の入力などのため）。
そのため Mac が「かな」だと、ゲーム中に押したキーが日本語入力にも渡ってしまう。

```python
self.screen = pygame.display.set_mode(...)
pygame.key.stop_text_input()  # ウィンドウを作った後に呼ぶ
```

- `KEYDOWN` や `pygame.key.get_pressed()` は「どのキーを押したか」を見るので、止めても使える
- 止まるのはゲームへの文字入力だけ。Mac の入力が英数に切り替わるわけではない
- 名前の入力画面などを作るときは、その間だけ `pygame.key.start_text_input()` で戻す

---

## 背景に奥行きを出す（近い物ほど速く流す）

**遠い物はゆっくり、近い物は速く流すと、平らな画面でも奥行きが見える。**（多重スクロール、パララックスと呼ばれる）

電車の窓から見ると、遠くの山はゆっくり、近くの電柱は速く通りすぎる。それと同じ見え方を作る。

| 物 | 速さ | 作り方 |
|---|---|---|
| 星雲（遠い） | ゆっくり | 1 枚の画像を流す |
| 星（近い） | 速い | 画像は使わず、短い線をたくさん描く |

```python
pygame.draw.line(screen, color, (x, y), (x, y + length))  # 星 1 つ ＝ 短い縦の線
```

- 星ごとに「近さ」をランダムに決め、近い星ほど速く・長く・明るくすると、星の中でも奥行きが出る

---

## 色の表し方（赤・緑・青）

**色は `(赤, 緑, 青)` の 3 つの数字で表す。それぞれ 0〜255 の整数で、大きいほどその色の光が強い。**

画面は赤・緑・青の光を混ぜて色を作っている。絵の具と違い、足すほど明るくなる。

| 色 | 見え方 |
|---|---|
| `(0, 0, 0)` | 黒（光なし） |
| `(255, 255, 255)` | 白（全部いっぱい） |
| `(255, 0, 0)` | 赤 |
| `(110, 110, 110)` | 灰色（3 つが同じだと、白〜灰色〜黒になる） |
| `(110, 110, 140)` | 少し青っぽい灰色 |

- 3 つを同じだけ増やすと、色味は変えずに明るくできる
- 255 を超えるとエラーになる（`ValueError: invalid color argument`）
