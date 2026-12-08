# Shockwave (Transformers: Prime) — Orca & Codex Desktop Pet

> *"Your premise is... logical."*

一套面向 **Orca Sidekick** 与 **Codex Desktop** 的《变形金刚：领袖之证》**震荡波（Shockwave）**高帧率机械桌宠素材与全自动构建源码。

包含 **3 款精调金属材质原画版本**（旧化金属 / 深海军蓝 / 深靛蓝），内置 **5 拍刚体铰链变形（人形 ↔ 塞伯坦 H 型坦克）**、**履带减震行驶**、**3D 旋转地球全息投影**、**独眼巡视与机械快门眨眼**等全套动画，并同时提供 **Orca 360px Retina 高清版** 与 **Codex Desktop / `codex-pets.net` 标准 v2 版（含 360° 独眼追踪）**。

---

## 三款材质预览 / Material Variants (V3.6)

| 04 旧化金属 (`Worn Metal`) | 05 深海军蓝 (`Deep Navy`) | 06 深靛蓝 (`Deep Indigo`) |
| :---: | :---: | :---: |
| ![04 Worn Metal](previews/04-worn-metal.png) | ![05 Deep Navy](previews/05-deep-navy.png) | ![06 Deep Indigo](previews/06-deep-indigo.png) |
| 哑光紫缎面拉丝金属 + 细微边缘旧化 | 深海军蓝装甲 + 高对比冷灰倒角 | 深靛蓝烤漆金属 + 柔和蓝紫高光反射 |

---

## 核心动画预览 / Live Animations (06 Deep Indigo)

| 待机巡视 & 机械眨眼 (`idle`) | 悬停 5 拍变形 (`jumping`) | 拖动 H-Tank 行驶 (`running-right`) | 工作中 3D 地球全息 (`running`) |
| :---: | :---: | :---: | :---: |
| ![Idle](previews/06-idle.gif) | ![Transform](previews/06-jumping.gif) | ![Tank Drive](previews/06-running-right.gif) | ![Working Earth](previews/06-running.gif) |

---

## 状态与 Orca / Codex 操作对应表 / State Mapping

| Row | 状态名 | 触发条件（Orca 原生底栏） | 动画表现 |
| :---: | :--- | :--- | :--- |
| R0 | `idle` | 空闲待机（无拖动、无悬停、无活跃 Agent） | 独眼平滑左右巡视 + 双段机械快门眨眼 |
| R1 | `running-right` | 按住桌宠**向右拖动** | 塞伯坦 H 型坦克向右行驶（履带减震 + 粉紫尾焰 + 地面扬尘） |
| R2 | `running-left` | 按住桌宠**向左拖动** | 塞伯坦 H 型坦克向左行驶 |
| R3 | `waving` | 敬礼态（Codex / 备用） | 机械敬礼 + `LOGICAL.` 徽标 |
| R4 | `jumping` | 鼠标**悬停**在桌宠上 | 5 拍机械变形（人形 → H 型坦克 → 保持 → 逆变形回人形） |
| R5 | `failed` | 报错态（Codex / 备用） | 紫红电弧过载 + `ILLOGICAL!` 红色警告徽标 |
| R6 | `waiting` | 任一 Agent 等待确认 / 输入 | 待机姿态 + 呼吸 `?` 提示徽标 |
| R7 | `running` | 任一 Agent 正在工作 | 左臂投射 **3D 旋转地球全息仪** |
| R8 | `review` | Agent 完成任务待查看 | 独眼巡视与待查态 |
| R9–R10 | `look-directions` *(Codex v2)* | 鼠标移动 360° 眼球追踪 | 16 方向独眼透镜大位移追踪 |

---

## 快速安装 / Installation

### 方式 A：Orca 原生 Sidekick（推荐下载 360px Retina 高清版）

1. 前往本仓库 [**Releases (`v3.6.0`)**](https://github.com/SHOCKY47/shockwave-tfp-pet/releases/tag/v3.6.0) 下载喜欢的 `.codex-pet` 包：
   - `shockwave-tfp-v36-06-material-360.codex-pet`（06 深靛蓝 · 360px Retina HD）
   - `shockwave-tfp-v36-05-material-360.codex-pet`（05 深海军蓝 · 360px Retina HD）
   - `shockwave-tfp-v36-04-material-360.codex-pet`（04 旧化金属 · 360px Retina HD）
2. 解压得到包含 `pet.json` 和 `spritesheet.png` 的文件夹（或放到 `~/.codex/pets/`）。
3. 在 Orca 底栏点击宠物菜单 → **`导入 .codex-pet 包...`（Import `.codex-pet` bundle…）** → 选中解压后的文件夹即可。

### 方式 B：Codex Desktop / `codex-pets.net`（即装即用 · 标准 v2 `1536×2288` WebP）

已为 Codex Desktop 用户做好 **即装即用** 的标准 v2 精灵包（`1536×2288` 无损 WebP，`spriteVersionNumber: 2`，支持 16 方向 360° 眼球追踪，无需任何编译环境）：

**macOS / Linux 一键安装全部 3 款材质：**
```bash
curl -fsSL https://raw.githubusercontent.com/SHOCKY47/shockwave-tfp-pet/main/install-codex.sh | bash
```

**Windows (PowerShell) 一键安装全部 3 款材质：**
```powershell
irm https://raw.githubusercontent.com/SHOCKY47/shockwave-tfp-pet/main/install-codex.ps1 | iex
```

**或从社区网站一键预览与下载（`codex-pets.net`）：**
- **06 深靛蓝 (`Deep Indigo`)**：https://codex-pets.net/#/pets/shockwave-tfp-06-deep-indigo
- **05 深海军蓝 (`Deep Navy`)**：https://codex-pets.net/#/pets/shockwave-tfp-05-deep-navy
- **04 旧化金属 (`Worn Metal`)**：https://codex-pets.net/#/pets/shockwave-tfp-04-worn-metal

**或手动安装：** 前往 [**Releases (`v3.6.0`)**](https://github.com/SHOCKY47/shockwave-tfp-pet/releases/tag/v3.6.0) 下载任意一款 `shockwave-tfp-0x-*.codex-pet`，解压放入 `~/.codex/pets/` 后刷新 Codex 宠物列表即可启用；也可直接复制本仓库 `pets/codex-v2/` 目录下的文件夹。

---

## 从源码重新构建 / Build from Source

本项目使用纯 Python（Pillow + NumPy）进行确定性位图骨骼绑定、网格形变与无振铃预乘 Alpha 降采样，可 100% 复现全部精灵表与预览动图：

```bash
pip install -r requirements.txt

# 1. 构建 Orca 360px Retina 高清版（可选 04 / 05 / 06）
SHOCKWAVE_MATERIAL=06 python3 scripts/build_native_v36_material.py
SHOCKWAVE_MATERIAL=05 python3 scripts/build_native_v36_material.py
SHOCKWAVE_MATERIAL=04 python3 scripts/build_native_v36_material.py

# 2. 从 V3.6 材质表构建标准 Codex Desktop / codex-pets.net v2 (1536x2288 WebP)
python3 scripts/build_codex_v2_from_v36.py
```

---

## 目录结构 / Repository Layout

```text
shockwave-tfp-pet/
├── pets/codex-v2/              # 标准 Codex v2 (1536x2288 WebP) 成品包（3 款材质）
├── previews/                   # README 静态预览与动作 GIF
├── scripts/
│   ├── build_native_v36_material.py   # V3.6 360px Retina HD 核心构建脚本
│   ├── build_codex_v2_from_v36.py     # 标准 Codex v2 (1536x2288) 导出脚本
│   ├── verify_native_v36_material.py  # 自动化校验脚本
│   └── ...                            # 骨骼切片与 3D 地球渲染辅助模块
├── src/
│   ├── material-v36-04/        # 04 旧化金属原画（robot / tank / salute + prompts）
│   ├── material-v36-05/        # 05 深海军蓝原画
│   └── material-v36-06/        # 06 深靛蓝原画
├── templates/
│   └── v35-timing-template.json       # 帧时长与行映射模板
├── requirements.txt
└── LICENSE
```

---

## 免责声明 / Disclaimer

本项目为粉丝向非商业开源作品，灵感源自《变形金刚：领袖之证》（Transformers: Prime）中的震荡波（Shockwave）角色，所有相关角色版权归原版权方 Hasbro / Takara Tomy 所有。代码与构建脚本基于 MIT 协议开源。
