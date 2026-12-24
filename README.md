# PandaPlatform

[![CI](https://github.com/che-melsm/PandaPlantform/actions/workflows/ci.yml/badge.svg)](https://github.com/che-melsm/PandaPlantform/actions/workflows/ci.yml)

基于 **Django + Vue 3** 的野生动物监测数据管理与分析平台，提供媒体数据管理、分析任务、地图可视化、统计查询和系统管理等功能。

## 功能模块

- **用户与账户**：注册、登录、个人资料、账户设置
- **数据管理**：媒体上传、数据详情与查询
- **任务与分析**：分析任务、检测/分割结果的数据结构可视化组件
- **地图可视化**：基于高德地图 JS API 的点位、设备分组、热力图和距离连线
- **统计与系统管理**：统计接口、距离分析、系统设置、操作日志

分析任务需要预先准备模型权重与输入数据；仓库只包含应用代码与配置模板。

## 架构概览

```mermaid
flowchart LR
    browser["浏览器：Vue 3 SPA"] -->|"HTTP /api/*"| api["Django + Django REST Framework"]
    browser -.->|"在地图页加载 JS"| amap["高德地图 JS API"]
    subgraph backend["backend/ 应用模块"]
        api --> auth["users · system_settings · log_management"]
        api --> media["media_files · tasks"]
        api --> data["map_data · models_api · statistics_api"]
        auth --> db[("SQLite（默认）")]
        media --> db
        data --> db
        media --> files["本地媒体目录（不提交）"]
    end
```

前端开发服务器通过 `vue.config.js` 将 `/api` 代理到本地后端。上图只表示主要调用与存储关系；Celery / Redis 配置目前为注释状态，不在默认启动链路中。

## 技术栈

| 层 | 技术 |
|---|---|
| 后端 | Python、Django 4.2、Django REST Framework、SQLite（默认）、`python-dotenv`、Pillow、OpenCV、PyTorch / Ultralytics（分析功能） |
| 前端 | Vue 3、Vue CLI、Vue Router、Pinia、Element Plus、ECharts、Leaflet、高德地图 JS API |
| 部署辅助 | Dockerfile、nginx.conf、docker-compose |
| 测试 | `backend/tests/`：针对本地服务的手工 HTTP 探测脚本，不是自动化测试套件 |

Celery / Redis 出现在 `backend/requirements.txt` 中，`settings.py` 中对应配置目前为注释状态，可按需启用。

## 目录结构

```text
.
├── backend/
│   ├── users/                  # 用户与认证
│   ├── media_files/            # 媒体上传、管理和分析结果
│   ├── tasks/                  # 分析任务
│   ├── map_data/               # 地图数据
│   ├── models_api/             # 模型与分析接口
│   ├── statistics_api/         # 统计接口
│   ├── system_settings/        # 系统设置
│   ├── log_management/         # 日志管理
│   ├── tests/                  # 手工 API 探测脚本
│   ├── settings.py             # Django 配置（敏感项从环境变量读取）
│   ├── requirements.txt
│   ├── .env.example
│   └── manage.py
├── frontend/
│   ├── src/
│   │   ├── api/                # 请求封装
│   │   ├── components/         # 业务组件
│   │   ├── router/             # 路由
│   │   ├── store/              # 状态管理
│   │   └── utils/
│   ├── public/
│   ├── package.json
│   └── .env.example
└── README.md
```

## 本地运行

### 后端

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate            # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env            # Linux/macOS: cp .env.example .env
# 在 .env 中设置 DJANGO_SECRET_KEY
python -c "import secrets; print(secrets.token_urlsafe(48))"
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

后端默认运行在 `http://127.0.0.1:8000`。

### 前端

```powershell
cd frontend
npm ci
copy .env.example .env.local
# 地图页面需要在 .env.local 中设置 VUE_APP_AMAP_KEY
npm run serve
```

`vue.config.js` 将 `/api` 代理到 `http://localhost:8000`。

### 环境变量

后端模板：`backend/.env.example`；前端模板：`frontend/.env.example`。

- `DJANGO_SECRET_KEY`：Django 密钥，必填
- `DJANGO_DEBUG`：开发环境可设为 `true`，生产环境设为 `false`
- `DJANGO_ALLOWED_HOSTS`、`DJANGO_CORS_ALLOWED_ORIGINS`、`DJANGO_CSRF_TRUSTED_ORIGINS`
- `VUE_APP_BASE_API` / `VUE_APP_API_BASE_URL`：后端 API 地址
- `VUE_APP_AMAP_KEY`：高德地图 Key，仅地图页面需要
- `VUE_APP_DEFAULT_MAP_LAT` / `VUE_APP_DEFAULT_MAP_LNG`：可选的地图初始中心点

前端使用 Vue CLI（不是 Vite），只会把 `VUE_APP_*` 变量注入客户端；`VITE_*` 变量不会被读取。修改 `.env.local` 后请重启 `npm run serve` 或重新执行构建。请只在自己的本地文件中填写真实 Key，不要提交 `.env.local`。

## 数据与配置

仓库包含应用源代码、前端资源、依赖清单和 `.env.example` 配置模板，不包含：

- 监测影像、视频和派生媒体
- 业务数据库、运行日志
- 模型权重
- 真实调查区域的地图边界或点位数据

地图组件使用中性占位坐标；真实部署数据通过本地配置加载。请将本地数据与密钥保留在仓库之外。

## 当前状态

- 本地开发快照；包含应用代码、依赖清单和配置模板，不包含真实监测数据、模型权重或密钥。
- 前端：在全新检出中使用 Node.js v22.19.0 / npm 10.9.3，依据已提交的 `package-lock.json` 执行 `npm ci` 安装成功，`npm run build` 构建成功。使用仅限本地构建测试的占位 `VUE_APP_AMAP_KEY` 验证了变量注入；未使用真实 Key，也未验证高德地图在线服务。构建仅有 webpack 的资源体积警告（vendor CSS 和 `chunk-vendors` JS）；生成的 `dist/` 不提交。
- 后端：`requirements.txt` 补齐了 Django 应用直接使用的依赖（`django-filter==24.3`、`exifread`、`pandas`、`matplotlib`，以及探测脚本使用的 `requests`）。在克隆内的 Python 3.11.7 虚拟环境（`--system-site-packages`）中安装成功；该 venv 继承的本机 Anaconda `torch` 有 `c10.dll` 初始化故障（`WinError 1114`，基础 Python 也复现），这不是依赖清单缺项。改用依赖已就绪的验证环境（Python 3.11.5、torch 2.12.0+cpu、Django 4.2.30、Django REST Framework 3.17.2、django-filter 24.3、OpenCV 4.11.0.86、EXIFRead 3.5.1）验证：`python manage.py check` 通过（`System check identified no issues (0 silenced)`）；在迁移前的空 SQLite 上执行 `python manage.py migrate --noinput` 全部迁移成功（生成本地忽略的 `backend/db.sqlite3`）；`python manage.py runserver 127.0.0.1:8765 --noreload` 启动后，`GET /api/` 返回 403 JSON `{"detail":"身份认证信息未提供。"}`，确认开发服务器、路由与认证层可响应。这是一套复用现有安装的验证组合，未做全新单 venv 从零安装，未跑真实模型推理、认证后的业务接口或部署验证；测试用本地数据库与运行日志不提交。
- `backend/tests/test_*.py` 是需要手动运行并连接本地服务的 HTTP 探测脚本，不是 `unittest` / `pytest` 测试套件：没有断言，异常通常只打印，部分脚本会创建或修改本地数据，且需要先准备测试账号。请先审阅并在本地开发实例上按需单独运行。`python tests/run_tests.py` 不再导入或执行这些脚本，会明确提示“未运行探测”，并以退出码 2 结束，不再报告虚假的“全部通过”。
- GitHub Actions（[`.github/workflows/ci.yml`](.github/workflows/ci.yml)）包含后端与前端两个 job：后端在 Python 3.11 全新环境（CPU 版 PyTorch）按 `requirements.txt` 安装后运行 `python manage.py check`，并对临时 SQLite 执行 `python manage.py migrate --noinput`；前端在 Node.js 22 上执行 `npm ci` 与 `npm run build`（使用占位 `VUE_APP_AMAP_KEY`）。CI 不运行 `backend/tests/` 的手工探测脚本，不做真实模型推理、地图在线服务或生产环境部署验证。

## 相关项目

- [panda-individual-clustering](https://github.com/che-melsm/panda-individual-clustering) — 从本项目中抽离的个体候选聚类研究工程，包含 DINOv2 特征、连拍弱监督对比学习、两阶段 HDBSCAN 与质心库匹配代码。

## 许可

未附开放源代码许可证（All rights reserved）。如需复用或再分发，请通过 GitHub Issues 联系维护者。

Author: [@che-melsm](https://github.com/che-melsm)
