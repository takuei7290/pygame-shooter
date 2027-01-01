# Python 文法メモ

開発中に Python の文法について調べたこと・聞いたことのまとめ。

## 目次

- [複数行のコメントと docstring](#複数行のコメントと-docstring)
- [pathlib.Path（ファイルの場所を扱う）](#pathlibpathファイルの場所を扱う)
- [functools.cache（同じ引数なら前の結果を返す）](#functoolscache同じ引数なら前の結果を返す)
- [比較の式はそのまま True / False になる](#比較の式はそのまま-true--false-になる)
- [クラスから物を作る・リスト内包表記でまとめて作る](#クラスから物を作るリスト内包表記でまとめて作る)

---

## 複数行のコメントと docstring

**Python に複数行コメント専用の書き方はない。各行に `#` を付ける。ファイル・クラス・関数の先頭の説明は `"""` の docstring で書く。**

| | `#` | `"""` （docstring） |
|---|---|---|
| 正体 | コメント（読み飛ばされる） | 文字列（説明書として残る） |
| 使いどころ | 途中の補足、一時的な無効化 | ファイル・クラス・関数の一番最初 |

- VS Code では行を選んで `Ctrl + /` で `#` をまとめて付け外しできる
- docstring は import した先でマウスを乗せると説明として表示される
- コードの途中に `"""` を置いてコメント代わりにはしない（使われない文字列になるだけ）

```python
"""定数置き場。

数字はここにだけ書く。
"""

# 画面の大きさ
SCREEN_WIDTH = 600
```

---

## pathlib.Path（ファイルの場所を扱う）

**`Path("...")` でファイルの場所をオブジェクトにする。`/` でフォルダ名をつなぎ、`.parent` で 1 つ上のフォルダに上がる。**

| 書き方 | 意味 | `/a/b/settings.py` の場合 |
|---|---|---|
| `Path(__file__)` | このファイル自身の場所 | `/a/b/settings.py` |
| `.parent` | 入っているフォルダ（1 つ上） | `/a/b` |
| `.name` | ファイル名だけ | `settings.py` |
| `p / "assets"` | 下のフォルダ・ファイルをつなぐ | `/a/b/assets` |

```python
from pathlib import Path

ASSETS_DIR = Path(__file__).parent / "assets"   # settings.py の隣の assets フォルダ
pygame.image.load(ASSETS_DIR / "player.png")    # pygame は Path をそのまま受け取れる
```

- `__file__` は Python が自動で用意する変数で、今のファイルの場所が入っている
- `"assets/player.png"` のような文字列だけの指定（相対パス）は、**起動したフォルダ**（`Path.cwd()`）から探す。別のフォルダで起動すると見つからない。`__file__` を基準にすれば、どこで起動しても同じ場所を指す
- `/` は割り算ではなく、Path 用に「つなぐ」意味が決められている。Mac と Windows で区切り文字が違っても自動で合わせてくれる
- 2 つ上がりたいときは `.parent.parent`

---

## functools.cache（同じ引数なら前の結果を返す）

**関数の上に `@cache` と書くと、同じ引数で 2 回目以降に呼ばれたとき、中身を実行せずに前回の結果をそのまま返す。**

```python
from functools import cache

@cache
def load_image(name, size):
    ...  # 重い処理（ファイルを読むなど）

load_image("enemy.png", (44, 40))  # 1 回目：中身を実行して結果を覚える
load_image("enemy.png", (44, 40))  # 2 回目：覚えた結果を返す（中身は動かない）
load_image("bullet.png", (5, 32))  # 引数が違う：中身を実行
```

- `@○○` を関数の上に書く書き方を **デコレーター** という。関数に機能を足す「飾り」
- 返ってくるのは 1 回目と **同じもの**（コピーではない）。`is` で比べると `True`
- 引数はタプル・文字列・数字のような「変わらない値」にする。リスト `[44, 40]` を渡すと `TypeError: unhashable type: 'list'`（タプル `(44, 40)` なら OK）
- 結果を覚えるので、毎回違う結果がほしい関数（乱数など）には使わない

---

## 比較の式はそのまま True / False になる

**`x <= 0` のような比較は、それ自体が `True` か `False` という値になる。True / False を返す関数は、`if` で分けずに `return 比較` と 1 行で書ける。**

```python
# 長い書き方
def can_fire(self):
    if self.fire_timer <= 0:
        return True
    else:
        return False

# 短い書き方（同じ意味）
def can_fire(self):
    return self.fire_timer <= 0
```

- `if` の行の最後には `:` が必要。忘れると `Expected ':'` のエラーになる
- `if ...: return True` だけで `else` を書かないと、条件が外れたときは何も返さず `None` になる。`if` で調べると `None` は False 扱いなので動いてしまうが、読む人が混乱するので避ける

---

## クラスから物を作る・リスト内包表記でまとめて作る

**クラスは設計図。`Star()` とかっこを付けて呼ぶと、設計図から星が 1 つできる。**

呼ぶたびに `__init__` が動くので、`random` を使っていれば、1 つずつ違う星になる。

```python
star = Star()                                     # 星を 1 つ作る
self.stars = [Star() for _ in range(STAR_COUNT)]  # 45 回作ってリストに入れる
```

| 書き方 | できるもの |
|---|---|
| `Star` | 設計図そのもの（星はできない） |
| `Star()` | 星 1 つ |
| `[Star() for _ in range(45)]` | 別々の星 45 個のリスト |
| `[Star()] * 45` | **同じ 1 つの星**が 45 回並んだリスト（まちがい） |
