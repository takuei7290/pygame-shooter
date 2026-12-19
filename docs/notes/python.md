# Python 文法メモ

開発中に Python の文法について調べたこと・聞いたことのまとめ。

## 目次

- [複数行のコメントと docstring](#複数行のコメントと-docstring)
- [pathlib.Path（ファイルの場所を扱う）](#pathlibpathファイルの場所を扱う)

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
