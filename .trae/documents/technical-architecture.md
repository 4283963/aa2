## 1. 架构设计

本项目采用双模块架构：Electron + Next.js 桌面客户端（bamboo-ui）负责界面与数据采集，Python 计算服务（bamboo-solver）负责数学建模与韧性评级计算，两模块通过标准输入输出（stdin/stdout）JSON 协议通信。

```mermaid
flowchart LR
    subgraph "bamboo-ui  Electron + Next.js"
        A["Next.js 渲染层 React 组件"] --> B["Electron 主进程 IPC 桥接"]
        B --> C["子进程管理 spawn Python"]
    end
    subgraph "bamboo-solver  Python"
        D["标准输入读取 JSON"] --> E["厚度数据预处理"]
        E --> F["韧性评级算法"]
        F --> G["标准输出 JSON 结果"]
    end
    C -->|stdin JSON| D
    G -->|stdout JSON| B
```

## 2. 技术说明

### bamboo-ui 前端
- 框架：Next.js 14（App Router） + React 18 + TypeScript
- 桌面容器：Electron 28
- 构建工具：Next.js 内置构建
- 样式：Tailwind CSS 3
- 图表：自研 SVG 折线图组件（轻量、可控性强）
- 状态管理：Zustand
- 图标：lucide-react
- IPC：Electron 内置 ipcMain / ipcRenderer
- Python 进程管理：child_process.spawn

### bamboo-solver 后端
- 语言：Python 3.10+
- 依赖：numpy（数值计算）、无外部服务依赖
- 通信方式：标准输入输出 JSON 协议
- 入口：solver.py 主脚本

## 3. 路由定义
| 路由 | 用途 |
|------|------|
| / | 主工作台（数据采集 + 曲线 + 评级） |
| /history | 历史记录列表 |
| /history/[id] | 历史记录详情 |

## 4. API 定义（IPC 协议）

### 请求协议（Electron → Python）
```typescript
interface SolverRequest {
  thickness_data: number[];   // 厚度采样数组，单位微米
  sample_interval: number;    // 采样间隔，单位毫米
}
```

### 响应协议（Python → Electron）
```typescript
interface SolverResponse {
  grade: 'S' | 'A' | 'B' | 'C' | 'D';
  grade_description: string;
  statistics: {
    mean: number;
    std: number;
    max_deviation: number;
    min_deviation: number;
    fluctuation_count: number;
  };
  smoothed_curve: number[];    // 平滑处理后的曲线数据
  peaks: Array<{
    index: number;
    value: number;
    type: 'peak' | 'valley';
  }>;
}
```

## 5. Python 计算模块架构

```mermaid
flowchart TD
    A["solver.py 主入口"] --> B["读取 stdin JSON"]
    B --> C["preprocess.py 数据预处理"]
    C --> D["平滑滤波 移动平均"]
    D --> E["statistics.py 统计指标计算"]
    E --> F["grade.py 评级算法"]
    F --> G["综合评分 加权公式"]
    G --> H["输出 stdout JSON"]
```

### 评级算法核心公式
```
韧性得分 = w1 × (1 / 标准差) + w2 × (1 / 波动次数) + w3 × (1 / 最大偏差)
其中 w1=0.4, w2=0.3, w3=0.3
等级划分：
  S: 得分 >= 0.85
  A: 0.70 <= 得分 < 0.85
  B: 0.55 <= 得分 < 0.70
  C: 0.40 <= 得分 < 0.55
  D: 得分 < 0.40
```

## 6. 数据模型

### 测量记录（LocalStorage / JSON 文件存储）
```typescript
interface MeasurementRecord {
  id: string;
  timestamp: number;
  thickness_data: number[];
  sample_interval: number;
  grade: 'S' | 'A' | 'B' | 'C' | 'D';
  statistics: {
    mean: number;
    std: number;
    max_deviation: number;
    min_deviation: number;
    fluctuation_count: number;
  };
  smoothed_curve: number[];
  peaks: Array<{ index: number; value: number; type: 'peak' | 'valley' }>;
}
```

## 7. 项目目录结构
```
aa2/
├── bamboo-ui/                    # Electron + Next.js 桌面客户端
│   ├── src/
│   │   ├── app/                  # Next.js App Router
│   │   │   ├── page.tsx          # 主工作台
│   │   │   ├── layout.tsx
│   │   │   ├── history/
│   │   │   │   ├── page.tsx      # 历史记录列表
│   │   │   │   └── [id]/page.tsx # 历史详情
│   │   │   └── globals.css
│   │   ├── components/
│   │   │   ├── ThicknessChart.tsx    # 厚度曲线 SVG 图表
│   │   │   ├── GradeCard.tsx         # 韧性评级卡片
│   │   │   ├── DataPanel.tsx         # 数据采集面板
│   │   │   ├── StatsBar.tsx          # 统计数据栏
│   │   │   └── HistoryList.tsx       # 历史记录列表
│   │   ├── hooks/
│   │   │   ├── useSolver.ts          # Python 求解器调用 hook
│   │   │   └── useMeasurement.ts     # 测量流程管理 hook
│   │   ├── store/
│   │   │   └── measurementStore.ts   # Zustand 状态管理
│   │   ├── lib/
│   │   │   ├── storage.ts            # 本地存储工具
│   │   │   └── types.ts              # 类型定义
│   │   └── electron/
│   │       ├── main.ts               # Electron 主进程
│   │       └── preload.ts            # 预加载脚本
│   ├── package.json
│   ├── next.config.js
│   ├── tailwind.config.js
│   └── tsconfig.json
└── bamboo-solver/               # Python 数学计算模块
    ├── solver.py                # 主入口
    ├── preprocess.py            # 数据预处理
    ├── statistics.py            # 统计指标
    ├── grade.py                 # 评级算法
    ├── requirements.txt
    └── tests/
        └── test_solver.py
```
