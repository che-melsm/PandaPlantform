# PandaPlatform

基于 **Django + Vue 3** 的野生动物监测数据管理与分析平台，提供媒体数据管理、分析任务、地图可视化、统计查询和系统管理等功能。

## 功能模块

- **用户与账户**：注册、登录、个人资料、账户设置
- **数据管理**：媒体上传、数据详情与查询
- **任务与分析**：分析任务、检测/分割结果的数据结构可视化组件
- **地图可视化**：基于高德地图 JS API 的点位、设备分组、热力图和距离连线
- **统计与系统管理**：统计接口、距离分析、系统设置、操作日志

分析任务需要预先准备模型权重与输入数据；仓库只包含应用代码与配置模板。

## 技术栈

| 层 | 技术 |
|---|---|
| 后端 | Python、Django 4.2、Django REST Framework、SQLite（默认）、`python-dotenv`、Pillow、OpenCV、PyTorch / Ultralytics（分析功能） |
| 前端 | Vue 3、Vue CLI、Vue Router、Pinia、Element Plus、ECharts、Leaflet、高德地图 JS API |
| 部署辅助 | Dockerfile、nginx.conf、docker-compose |
| 测试 | `backend/tests/`：针对本地服务的 API 检查脚本 |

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
│   ├── tests/                  # API 检查脚本
│   ├── settings.py             # Django 配置（敏感项从环境变量读取）
│   ├── requirements.txt
│   ├── .env.example
│   └── manage.py
├── frontend/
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
npm install
copy .env.example .env.local
# 地图页面需要设置 VITE_AMAP_KEY
npm run serve
```

`vue.config.js` 将 `/api` 代理到 `http://localhost:8000`。

### 环境变量

后端模板：`backend/.env.example`；前端模板：`frontend/.env.example`。

- `DJANGO_SECRET_KEY`：Django 密钥，必填
- `DJANGO_DEBUG`：开发环境可设为 `true`，生产环境设为 `false`
- `DJANGO_ALLOWED_HOSTS`、`DJANGO_CORS_ALLOWED_ORIGINS`、`DJANGO_CSRF_TRUSTED_ORIGINS`
- `VUE_APP_API_BASE_URL` / `VUE_APP_BASE_API` / `VITE_API_BASE_URL`：后端 API 地址
- `VITE_AMAP_KEY`：高德地图 Key

## 数据与配置

仓库包含应用源代码、前端资源、依赖清单和 `.env.example` 配置模板，不包含：

- 监测影像、视频和派生媒体
- 业务数据库、运行日志
- 模型权重
- 真实调查区域的地图边界或点位数据

地图组件使用中性占位坐标；真实部署数据通过本地配置加载。请将本地数据与密钥保留在仓库之外。

## 当前状态

- 本地开发快照；已验证 Python 配置语法与后端/前端目录结构。
- 前端构建尚未验证通过：当前本地 `node_modules` 缺少 `vue-template-compiler`，需重新安装完整依赖后运行 `npm run build`。
- `backend/tests/` 中的脚本通过 HTTP 访问本地服务，需先启动后端并准备测试账号。
- 暂无 CI 配置，未做生产环境部署验证。

## 相关项目

- [panda-individual-clustering](https://github.com/che-melsm/panda-individual-clustering) — 从本项目中抽离的个体候选聚类研究工程，包含 DINOv2 特征、连拍弱监督对比学习、两阶段 HDBSCAN 与质心库匹配代码。

## 许可

未附开放源代码许可证（All rights reserved）。如需复用或再分发，请通过 GitHub Issues 联系维护者。

Author: [@che-melsm](https://github.com/che-melsm)
