# PandaPlatform · 熊猫监测平台

基于 **Django + Vue 3** 的野生动物监测数据管理与分析平台，集数据管理、任务分析、地图可视化、统计与系统管理于一体。

> 这是整理后的**公开工程快照**，用于展示软件工程与视觉应用集成能力。仓库**不包含任何真实监测数据、个体或设备位置信息、数据库、模型权重或未公开研究结果**；也没有对外宣称任何论文、benchmark 或模型精度指标。

## 主要模块

按当前源码目录可以找到：

- **用户与账户**：注册、登录、个人资料、账户设置
- **数据管理**：媒体上传、数据详情与统计展示
- **任务与分析**：分析任务列表、创建任务、分析结果与检测/分割可视化组件
- **地图可视化**：基于高德地图 JS API 的点位、设备分组、热力图与距离连线（需要自行配置地图 Key）
- **分析与统计**：距离分析、统计接口、系统设置、操作日志

> 说明：分析功能依赖于额外的模型权重与本地数据；本仓库不随附，代码中的存在不代表在本机开箱即可完成推理。

## 技术栈

| 层 | 技术 |
|---|---|
| 后端 | Python、Django 4.2、Django REST Framework、SQLite（默认配置）、`python-dotenv`、Pillow、OpenCV、PyTorch / Ultralytics（分析功能相关依赖） |
| 前端 | Vue 3、Vue CLI、Vue Router、Pinia、Element Plus、ECharts、Leaflet、高德地图 JS API |
| 部署辅助 | Dockerfile、nginx.conf、docker-compose（前端） |
| 测试 | `backend/tests/` 下的开发期 API 检查脚本（需要本地后端运行） |

Celery / Redis 出现在 `backend/requirements.txt` 中，但当前 `settings.py` 对应的配置仍为注释状态；请以你的实际运行环境为准。

## 目录结构

```text
.
├── backend/                    # Django 后端
│   ├── users/                  # 用户与认证
│   ├── media_files/            # 媒体上传、管理、分析结果
│   ├── tasks/                  # 分析任务
│   ├── map_data/               # 地图数据
│   ├── models_api/             # 模型/分析接口
│   ├── statistics_api/         # 统计接口
│   ├── system_settings/        # 系统设置
│   ├── log_management/         # 日志管理
│   ├── tests/                  # 开发期 API 检查脚本
│   ├── settings.py             # Django 配置（从环境变量读取敏感项）
│   ├── requirements.txt
│   ├── .env.example
│   └── manage.py
├── frontend/                   # Vue 3 前端
│   ├── src/
│   │   ├── api/                # 请求封装
│   │   ├── components/         # 业务组件
│   │   ├── router/             # 路由
│   │   ├── store/ stores/      # 状态管理
│   │   └── utils/
│   ├── public/
│   ├── package.json
│   └── .env.example
└── README.md
```

## 快速开始

> 以下步骤是源码层面的运行说明，未在仓库内附带数据或模型权重；**未验证所有依赖版本在每台机器上的组合**。

### 1. 后端

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate            # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env            # Linux/macOS: cp .env.example .env
# 编辑 .env，设置一个长随机值作为 DJANGO_SECRET_KEY
python -c "import secrets; print(secrets.token_urlsafe(48))"
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

后端默认运行在 `http://127.0.0.1:8000`。

### 2. 前端

```powershell
cd frontend
npm install
copy .env.example .env.local
# 如需地图页面，在 .env.local 中填写自己的 VITE_AMAP_KEY
npm run serve
```

开发服务器默认提供前端页面，`vue.config.js` 中已配置把 `/api` 代理到 `http://localhost:8000`。

### 3. 环境变量

后端模板见 `backend/.env.example`，前端模板见 `frontend/.env.example`。关键变量：

- `DJANGO_SECRET_KEY`：**必填**，只放在本地 `backend/.env` 或部署平台的密钥管理中
- `DJANGO_DEBUG`：本地开发可设为 `true`，生产环境应设为 `false`
- `DJANGO_ALLOWED_HOSTS`、`DJANGO_CORS_ALLOWED_ORIGINS`、`DJANGO_CSRF_TRUSTED_ORIGINS`：按部署域名配置
- `VUE_APP_API_BASE_URL` / `VUE_APP_BASE_API` / `VITE_API_BASE_URL`：前端访问后端的地址
- `VITE_AMAP_KEY`：高德地图 Key（只放在本地环境变量中）

## 数据、隐私与保密

本公开仓库**刻意不包含**以下本地私有内容：

- 原始/派生的监测影像、视频、标注图、热力图，以及任何真实点位数据
- `metadata.json`（拍摄元数据）、`backend/media/`、距离分析 CSV、本地 SQLite 数据库
- 运行日志、虚拟环境、`node_modules`、构建产物、本地 `.env` 文件
- 训练好的模型权重（如 `best.pt`）
- 开发期的调试页面、含默认管理员密码的维护脚本，以及其他仅用于本地排查的说明

地图组件中的默认中心点和示例点位均为**中性占位/合成示例**，不代表任何真实调查地点。真实保护区边界、名称或点位不写入公开源码；如需在部署环境显示，请由部署者在自己的私有配置和授权范围内提供。

**请不要在本仓库的 Issue、PR、讨论区或任何公开截图中上传真实保护区位置、相机编号、动物个体信息、原始影像/视频或未公开数据。** 对外再分发任何数据或模型前，请先确认导师、合作方及相关数据许可。

## 已知限制与状态

- 这是清理后的开发快照，不是生产级部署包；上线前应自行完成依赖审计、安全加固、权限测试与性能测试。
- 本次清理未完成可用的前端构建验证：现有旧 `node_modules` 缺少 `vue-template-compiler`，`npm run build` 报错；请重新安装并校正依赖后再验证构建。
- 仓库不包含可复现实验的原始数据与权重，因此不承诺任何可复现指标；测试脚本属于开发期接口检查，尚未整理为 CI 测试集。
- 模型输出、统计结果与页面展示仅用于工程演示，不应直接作为生态保护管理或科学结论的依据。

## 相关研究项目

- [panda-individual-clustering](https://github.com/che-melsm/panda-individual-clustering) — 从本系统中抽离的无标注大熊猫个体候选聚类研究工程：DINOv2 特征、连拍弱监督对比学习与两阶段 HDBSCAN（数据来源说明见该仓库 README）。

## 许可

当前**未附开放源代码许可证**，默认保留所有权利。代码公开可见仅供查看与评估；如需复用、再分发或合作，请通过 GitHub Issues 联系维护者。

Author: [@che-melsm](https://github.com/che-melsm)
