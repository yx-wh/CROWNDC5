# 克劳恩德汉词典 第5版（语模试作版）

据《克劳恩德日词典 第5版》的日文释义，经腾讯Hy-MT3-30B-A3B模型译为简体中文，
HTML 结构（标签树 / class / 层级 / 例句德语原文）100% 保留。

- 词条 **115283** 条，德语词头保持原样，日语语法附录词头改为汉文（`文法2 格目的語` → `语法2格宾语`）
- 内部交叉引用 `bword://` 与 `@@@LINK=` 词头已同步改名，无一断链
- 单个 mdx 约 13 MB

## 仓库结构

```text
parts/part-000.txt … part-115.txt   词典源文本，每片 1000 条（1MB 左右）
tools/parts.py                      切分 / 拼接 / 结构校验
build/build_mdx.py                  打包成 mdx + mdd + 松散 css
assets/                             排版 CSS 与 8 个图标（63 KB）
.github/workflows/build.yml         CI：校验 → 拼接 → 打包 → 发布
```

源文本是纯文本，可以直接在 GitHub 上改、可以 review diff。之所以分片：整本
132MB 超过 GitHub 单文件 100MB 上限，而且改一个词条不该在 diff 里翻整本书。

## 每条记录的格式

```text
词头
HTML 正文
</>
```

记录之间以 `\r\n</>\r\n` 分隔，**不要手工增删这个分隔符**，否则 CI 的结构校验会拦下。
`@@@LINK=词头` 表示这是别名条目，跳转到目标词条。

## 本地构建

```bash
pip install mdict-utils
python3 tools/parts.py join --dir parts --out dist/book.txt
python3 build/build_mdx.py dist/book.txt dist/CROWNDC5.mdx
```

可选：设置 `CROWNDJ5_DIR` 指向原词典目录，打包时会顺带生成一个小 mdd（喇叭图标 + CSS）；
找不到就只出 mdx，不会报错。

## 使用说明

发布包含三个文件：

```text
CROWNDC5.mdx     13 MB   词典本体
CROWNDC5.mdd     24 KB   排版 CSS + 8 个高频图标（対義語/類義語/分離動詞…）
CROWNDJ5.css     43 KB   松散样式表，含性标记配色
```

三个放同一目录即可查词，排版、图标、配色都正常。

### 要附录彩图和发音

原词典的 `CROWNDJ5.mdd`（51 MB，306 个图像资源，含 161 张附录彩图）和
`CROWNDJ5.1.mdd`（241 MB，14763 个发音 mp3）不会随本仓库分发。想要的话
从原词典帖子下载，让文件基名与本词典一致即可——两个程序都只按基名配对，
不存在“扫描同目录所有 mdd”这种机制：

```bash
# Linux / macOS 硬链接，零拷贝
ln CROWNDJ5.mdd   CROWNDC5.mdd
ln CROWNDJ5.1.mdd CROWNDC5.1.mdd
```

```bat
:: Windows，硬链接不需要管理员权限
mklink /H CROWNDC5.mdd CROWNDJ5.mdd
mklink /H CROWNDC5.1.mdd CROWNDJ5.1.mdd
```

覆盖掉那个 24 KB 的小 mdd 不影响排版：`CROWNDJ5.css` 是松散文件，在
GoldenDict-ng（`mdx.cc` 里 "local file takes precedence"）和词悦
（`readExternalResourceOverride`）中都优先于 mdd 内的副本。

## 校改流程

1. 改 `parts/part-NNN.txt` 里对应的那条记录
2. 提 PR，CI 自动跑结构校验（记录数、三段式、词头集合）
3. 合并后 CI 重新打包 mdx，并上传到 Actions artifacts
4. 打 `v*` 标签则额外发布到 Release

## 版权

本仓库仅收录机器译文及其人工校改。仅供个人学习研究使用。
