# GeneCraft

本项目是一个使用遗传算法 (Genetic Algorithm, GA) 在 Minecraft Java版中进行过程化内容生成 (Procedural Content Generation, PCG) 的实验性项目。

算法会通过模拟“优胜劣汰”的进化过程，不断迭代和优化房屋的设计蓝图 (DNA)，以生成符合预设评价标准（如空间利用率、结构复杂度、材料搭配等）的建筑。

## 核心功能

- **多样化的建筑基因 (DNA)**:
  - **几何尺寸**: 房屋的宽度、深度和高度均可变。
  - **地基形状**: 支持 `矩形 (RECTANGLE)` 和 `L形 (L_SHAPE)` 两种基本地基。
  - **屋顶样式**: 支持 `平顶 (flat)` 和不同坡度的 `人字顶 (gable)`。
  - **门窗布局**: 门的朝向、窗户的类型 (`阵列小窗` 或 `大片玻璃`)、高度、间距等均可作为基因进行进化。
  - **材质组合**: 建筑的地基、墙体、柱子、屋顶等部分的材质都可以在预设的材料库中随机组合和变异。

- **完整的遗传算法流程**:
  - **评估 (Evaluation)**: 使用一个灵活的适应度函数 (`fitness/fitness.py`) 对每个房屋设计进行打分。
  - **选择 (Selection)**: 采用轮盘赌选择法，并结合精英主义 (Elitism)，确保最优的个体能直接进入下一代。
  - **交叉 (Crossover)**: 通过均匀交叉，子代可以从两个父代处随机继承基因片段。
  - **变异 (Mutation)**: 为防止算法过早收敛，新生成的个体会以一定概率发生基因突变，引入新的多样性。

## 环境准备

1.  **Minecraft Java 版**: 需要一个正在运行的 Minecraft Java Edition 客户端。
2.  **Spigot / Paper 服务器**: 推荐使用 Spigot 或 PaperMC 服务端，因为需要安装插件。
3.  **RaspberryJuice 插件**: 确保您的 Minecraft 服务器上已经安装了 [RaspberryJuice 插件](https://dev.bukkit.org/projects/raspberryjuice)，这是Python与游戏通信的桥梁。
4. 开发使用版本为Minecraft1.16.5 + raspberryjuice-1.11.jar

## 安装与部署

1.  **克隆项目**:
    ```bash
    git clone <your-repository-url>
    cd House_Generatot_v1
    ```

2.  **创建并激活虚拟环境**:
    ```bash
    python -m venv .venv
    # Windows
    .\.venv\Scripts\activate
    # macOS / Linux
    source .venv/bin/activate
    ```

3.  **安装依赖**:
    项目依赖 `numpy` 和 `mcpi`。通过以下命令一键安装：
    ```bash
    pip install -r requirements.txt
    ```

## 如何使用

### 1. 运行进化算法

要开始进化过程，请运行 `run_evolution.py` 脚本。

```bash
python run_evolution.py
```

- 程序启动后，您将在控制台中看到一个动态更新的表格，实时显示每一代的**最高分**和**平均分**。
- 进化完成后（默认为50代），脚本会自动生成两个文件：
  - `best_house_dna.json`: 保存了整个进化过程中找到的适应度**最高的**那个房屋的DNA。
  - `final_population.json`: 保存了**最后一代**所有个体的DNA列表。

### 2. 在 Minecraft 中建造房屋

使用 `tools/show.py` 脚本可以将 `.json` 文件中定义的房屋建造到游戏中。

- **建造最好的房屋**:
  默认情况下，脚本会加载 `best_house_dna.json`。
  ```bash
  python tools/show.py best_house_dna.json
  ```

- **从最终种群中选择一个建造**:
  使用 `-i` 或 `--index` 参数可以指定加载 `final_population.json`（默认文件名）中的某一个体。

  例如，建造索引为 5 的房屋：
  ```bash
  python tools/show.py --index 5
  # 或者
  python tools/show.py -i 5
  ```

- **前提**: 运行此脚本前，请确保您已进入 Minecraft 游戏世界。脚本会自动清理并建造在玩家附近的指定区域。


## 自定义与扩展

### 调整进化参数

您可以在 `config.py` 文件的开头轻松调整以下参数：

- `POPULATION_SIZE`: 种群大小。
- `NUM_GENERATIONS`: 进化代数。
- `ELITE_PERCENT`: 精英保留比例。
- `MUTATION_RATE`: 变异率。
- `FITNESS_WEIGHTS`: **非常重要**，这个字典定义了适应度函数的权重，直接决定了进化的方向。您可以调整各项评分的权重，例如增加 `space_volume` 的权重会让算法更倾向于生成空间利用率高的房屋。

### 扩展适应度函数

如果您想添加新的评价指标（例如，“对称性”、“是否有后院”等），可以：

1.  打开 `fitness/fitness.py` 文件。
2.  在 `Fitness` 类中，添加一个新的方法，并确保方法名以 `_evaluate_` 开头，例如 `_evaluate_symmetry`。
3.  实现您的评分逻辑，并返回一个浮点数分数。
4.  最后，在 `run_evolution.py` 的 `FITNESS_WEIGHTS` 字典中添加您新定义的指标的权重（键名为去掉前缀的 `symmetry`）。

## 项目结构

```
.
├── config.py             # 配置文件 (方块ID, 材料库, 稀有度)
├── evolution.py          # 遗传算法核心逻辑 (运行单代进化)
├── run_evolution.py      # **主程序**: 运行完整的GA流程
├── requirements.txt      # 项目依赖
├── README_CN.md             # 项目说明文档
│
├── fitness/
│   └── fitness.py        # 适应度函数定义
│
├── models/
│   └── dna.py            # 定义房屋的基因 (HouseDNA 类)
│
├── renderer/
│   ├── builder.py        # 将DNA转换为体素模型 (VoxelHouse)
│   └── mc_builder.py     # 将体素模型建造到Minecraft中
│
└── tools/
    ├── show.py           # **工具**: 在MC中显示一个DNA设计
    └── clear.py          # 工具: 清理MC中的建筑区域
```

## 结果
### 初始种群

<img src="./readme.assets/LF.png" width="300">
<img src="./readme.assets/LG.png" width="300">
<img src="./readme.assets/RF.png" width="300">
<img src="./readme.assets/RG.png" width="300">

### 最佳房屋
<img src="./readme.assets/best.png" width="300">

