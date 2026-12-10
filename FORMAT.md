# Écrin .ecrin v1｜制作与导入规范

本规范定义 Écrin .ecrin v1 美化包制作与导入格式。只在既有渲染能力内制作新包，无需修改 App 或重新编译。App 只消费本地声明式数据，不执行 CSS、JS、字体、远端资源或代码。Sample A/B 是原创中性工程示例，不代表最终视觉设计。

## 制作入口与文件结构

```
my-theme/
  manifest.json
  assets/bubble.png
  assets/decoration.png
```

`.ecrin`是标准ZIP；manifest在根目录，其余只有`assets/<ASCII文件名>.png|jpg|jpeg`。不加文件夹条目、隐藏文件、__MACOSX、绝对路径或额外文档。仅普通单卷Stored/Deflate、非ZIP64、未加密ZIP；要求中央目录声明数与完整遍历/目录长度一致，本地条目连续、头/名称/CRC/长度/descriptor一致；拒绝早停、畸形尾条、SFX前缀/未编目空洞/尾随垃圾。常规有效extra字段、ZIP注释和普通data descriptor保留；拒绝链接、重复及大小写冲突、穿越、未声明文件。文件名区分大小写、只用英文数字/下划线/连字符（1–64字符），扩展名小写；不允许子目录。所有素材须在assets数组声明，引用通过asset.id，而非路径。

机器字段定义：[manifest.schema.json](manifest.schema.json)。缺省字段按以下规则回退；制作时省略不用的字段，不写null。未知字段/Schema/能力拒绝，不静默忽略。颜色只用`#RRGGBB`，透明度另外指定；数字必须有限。

无需安装依赖、无需联网：

```bash
# 为自己的manifest及PNG素材自动计算SHA256，打包且校验；不改原素材，不覆盖已存在输出
python3 pack_theme.py my-theme new-theme.ecrin
python3 validate_package.py new-theme.ecrin
# 两套原创验证包，从可编辑的sources/*.json重新绘制和打包
python3 build_samples.py
PYTHONDONTWRITEBYTECODE=1 python3 test_packages.py
```

作者工具仅对 PNG 进行格式、头部尺寸、哈希和协议等离线检查，不完整解码图片，也不等价于 App 的 ZIP 结构检查或实际导入/渲染。JPEG 由 App 实际校验；本工具仅支持 PNG，推荐使用标准静态 8bit PNG，保留透明通道。素材来源与创作方式不受本格式限制：用户提供的插画、角色图、照片、截图、现成装饰等可直接使用或裁切、缩放、合成后使用，无需重新绘制。制作过程可以使用 CSS、SVG、脚本、图床参考及其他设计工具；最终包内仅放本规范支持的本地静态图与 manifest，不放 CSS/脚本、远端链接或其他源文件。用户提供的素材按其授权用途处理，不额外要求重复证明。

## 全部字段

| 层级 | 字段／类型 | 规则 |
|---|---|---|
| 根必填 | schema:number | 固定整数1 |
| 根必填 | id:string | 1–64字符，首位小写英文/数字，其余小写英文、数字、`.`、`-`；同ID拒绝重复导入；更新可使用新ID，或明确删除旧包后重新导入 |
| 根必填 | name:string | 非空显示名，最多40字符，不含控制符/换行；不是昵称/聊天标题 |
| 根必填 | capabilities:string[] | 不重复的已知需求能力：bubble、typography、avatar、header、composer、icons、copy、wallpaper、waiting；未知值拒绝；schema1不支持任意扩展 |
| 根必填 | assets:Asset[] | 最多23项；每项id、path、kind、sha256必填。id为1–48位ASCII字母/数字/下划线/连字符；path见上；sha256为实际文件64位小写hex；id和path均唯一 |
| 根 | pax、vivian:Role | 双方独立；pax 为 AI 方，vivian 为用户方，均为固定协议键而非显示昵称；Role仅bubble、avatar。未指定角色保持现有角色外观 |
| 根 | header、composer:Region | `header` 作用于展开的固定顶栏。Build21 的 `composer` 背景覆盖输入区。Build22 候选将 `header` 背景下沿渐隐，并将 `composer` 的填充、图像和装饰裁在悬浮输入框轮廓内。悬浮顶栏按钮、胶囊、Search 和 Select 延续原生外观 |
| 根 | input:Input | 输入容器样式，不改键盘、引用/附件、面板、发送动作或居中行为 |
| 根 | palette:Palette | 辅助配色，字段见下 |
| 根 | copy:Copy | 有限本地显示槽位，字段见下 |
| 根 | icons:object | 有限槽位→icon素材id；未指定使用原SF Symbol及无障碍名称 |
| 根 | wallpaper:string | kind=wallpaper的asset.id；自选聊天壁纸优先，即使其暂不可读也不以包壁纸冒充 |
| 根 | waitingImage:string | kind=waiting；优先于waitingText；两者均缺省使用原三点呼吸 |
| 根 | bubbleSpacing:number | 同轮间距 0–12pt（17pt 基准）。省略时 Build21 使用 4pt，Build22 候选使用 2pt。显式设置优先 |
| 根 | turnSpacing:number | 轮次间距8–24pt（17pt基准），缺省原18pt |
| Bubble | text:string | 该角色正文色；不改原文、literal或链接语义，缺省原primary |
| Bubble | fill:Fill | colors为1–3个颜色；opacity为0–1（缺省1），direction为horizontal/vertical/diagonal（缺省diagonal）；1色是纯色；多色等距线性渐变 |
| Bubble | corners:number[4] | 左上、右上、右下、左下，各0–24pt；实际半径不得超过实际矩形短边一半；缺省普通气泡原轮廓，九宫格缺省0 |
| Bubble | stroke、strokeWidth | 描边颜色、0–2pt；缺省无描边 |
| Bubble | shadow:Shadow | 仅一层：color、radius(0–8)、x/y(−4…4)必填；固定0.25 alpha，不提供多层/实时模糊 |
| Bubble | highlight:string | 顶部向中心衰减的静态高光颜色，固定最大0.5 alpha；不是动态光照 |
| Bubble | slice:Slice | asset(kind=bubble)、caps:[top,left,bottom,right]源像素；中心/边伸缩、不平铺；竖向caps合计≤24，横向≤32，且均须小于源图相应边；保证最短气泡仍能容纳固定角 |
| Bubble | tail:string | current（现有尾巴）、none、triangle；只在末条文本气泡画尾巴；九宫格自身包含边框/尾巴，优先使用图片，不另叠程序尾巴 |
| Bubble | firstDecoration、nextDecoration | kind=decoration；本轮首条文本与后续文本各自24×12pt固定带，位于气泡上沿独立空间，不盖文字/触控 |
| Bubble | kerning:number | −0.3…1.5pt；应用聊天富文本正文，保留搜索高亮和原文投影 |
| Bubble | lineSpacing:number | 额外行距0–8pt；不设置时保留原字号联动 |
| Bubble | horizontalPadding、verticalPadding | 8–20pt、4–14pt；只改文本气泡，照片/表情/文件不套用 |
| Avatar | shape、frame | circle/roundedSquare（圆角8pt）；frame引用kind=frame。框在现有28pt头像区内，素材透明中间须自行留空；不改头像图片/位置/开关 |
| Region | fill、image、decoration | Fill同上；image(kind=background)居中铺满裁至原容器；decoration(kind=decoration)右上32×16pt。只做背景层、不命中、不参与动作 |
| Input | fill、text、corner、stroke、strokeWidth | Fill、输入文字色、0–24pt圆角、描边颜色及0–2pt线宽；缺省原glass/24pt，不改个人字号与输入内容 |
| Palette | thought、usage、quote、timestamp、waiting、icons | `thought` 在 Build21 可为 Thought 入口和阅读正文着色。Build22 候选将它用于入口和阅读页标题，阅读正文跟随原生日夜主文字色。其余颜色依次用于用量摘要、引用、聊天日期、等待点或文字、有限图标 |
| Copy | thinkingTitle | 最多24字符，省略时保留 App 默认标题；只替换Thought展示标题 |
| Copy | composerPlaceholder | 最多48字符，省略时保留 App 默认占位文案；跟随个人字体 |
| Copy | waitingText | 最多32字符，可选；无waitingImage时显示；不伪造状态/进度 |

Copy须非空、无控制符/换行；只存手机包，绝不进入请求、Prompt、正文、Memory或费用。真实昵称、错误、功能名称、系统状态、记忆来源均不能在manifest改名。

图标槽位完整名单：`copy save share sources more previous next send generate stop regenerate delete`。只覆盖聊天整轮工具栏、版本箭头和发送主按钮，**不覆盖悬浮顶栏、公共页面、系统菜单或容量百分比**。图标按透明alpha模板染palette.icons色，显示18×18pt；默认仍SF Symbol、原字体/名称及44pt按钮。版本箭头保留原居中；整轮工具栏图标局部顶部对齐，热区完整不重叠。

## 素材与缩放

| kind | 源图限制 | 使用方式 |
|---|---|---|
| wallpaper | ≤2MP，各边≤4096 | scaledToFill，背景；个人自选优先 |
| bubble | 各边≤512 | PNG透明推荐；caps为源像素，1px=固定1pt；外侧仍保留原6×scale gutter，内侧九宫格伸缩，corners可进一步裁边 |
| background | 各边≤512 | 顶/输入区固定背景，保持原控件布局 |
| decoration、frame、waiting | 各边≤256 | 静态图、透明推荐，按固定槽位fit；不做动画 |
| icon | 各边≤128 | 单色alpha模板，不能替换动作/语义 |

只接受实际静态PNG/JPEG，深度≤8bit/通道；拒绝APNG/多帧、GIF/WebP/SVG、HEIC、脚本及伪装格式。作者预先归一方向与sRGB。安装验证真实格式、像素与哈希，使用 App 支持的静态位图。九宫格保持角/边caps；中心与边缘会伸缩。若希望图案或文字保持原比例，建议把它安排到合适的独立装饰槽位，而不是可伸缩区域。这是渲染效果建议，不是素材内容拒绝规则。无需CSS伪元素；用上述固定贴图槽位。

个人字号继续12–28，比例scale=clamp(size/17,0.8,1.35)。包内排版按17pt设计：横pad缩放后限制8–27，竖pad4–19，kerning−0.4…2，额外行距≤11，气泡gap≤16.2，turn gap8–32；corner随比例再受实际短边约束。未指定值使用原个人参数；stroke仍0–2pt。82%/72%最大宽度、短句自然收缩、72pt照片/96pt表情、宫格/行身份/44pt热区不动。极端字号、窄屏和多行仍需 App 实际导入及视觉验收。

## 安全、存储与失败

压缩≤8MiB、解压≤16MiB、单素材≤4MiB、manifest≤64KiB、文件总数≤24；累计≤4,000,000解码像素。边界在读取/解压/解码前逐步检查，实际输出量和CRC再次核验；不依赖压缩比猜测炸弹。所有素材均验证，即使该样式未引用；不接受ZIP目录条目、符号链接、大小写重复路径/资产ID冲突、未声明文件、HTTP地址或可执行文件。解码失败整包拒绝。

Theme唯一入口：Appearance → Theme。Light/Dark分别选择，库共用；System只跟随系统模式。导入准备完成并原子提交后，应用到当时有效的Light或Dark，另一模式不变。相同ID拒绝，不在安装过程中修改既有包；删除会先原子撤销两种模式引用，再清理自己的资源。支持各模式恢复默认；损坏素材下次启动/选择核验失败时使用默认，保留原记录，不回写历史。目录无法完整读取则停新安装/清理，防止误删；需重开后重新读取，不做通用修复系统。

本地美化包库最多 8 包 / 96 MiB（包括尚未清理的残留）；仅管理自身素材，不影响聊天媒体或个人字体、壁纸。实际安装、资源清理、解码与渲染以 App 为准。

## 两套实际验证包

[Sample A](samples/Sample-A.ecrin)：1294B，SHA256 `bcc6abc498408c320bc0c326da6def9af02e23d1f2f7e10ccb546d15e3e24841`。3文件、解压4048B、284096像素。浅色纯色/渐变、高光/描边/一层阴影、current尾巴、另一方九宫格、字距/行距/pad/gap、默认壁纸。

[Sample B](samples/Sample-B.ecrin)：4073B，SHA256 `bb70f10919d2928b9caf820c6c01c3502a8fc64d197841ebb1d43a4f3e29b40d`。10文件、解压5639B、61440像素。深色三色渐变、none/triangle尾巴、双方头像形状/框、首/后文本带、展开顶栏/输入区素材及输入框、图标、辅助色/氛围文案/静态等待图形。waitingText同时给出，优先级由waitingImage覆盖；移除该字段可单独检查文字路径，两个均省略检查三点。

素材源为各包`sources/*.json`（几何指令），`manifest.source.json`和完整`manifest.json`均提供；stdlib栅格脚本原创、确定性ZIP时间/权限；样包可逐字重建。无第三方 CSS 或素材，未访问图床，不含私人头像或个人主题。样包不是最终视觉作品。
