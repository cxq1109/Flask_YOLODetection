# 缺陷检测平台

一个基于Flask框架的缺陷检测系统，提供用户登录、注册和功能模块管理。

## 功能特性

- ✅ 用户注册和登录
- ✅ 密码加密存储
- ✅ 基于Session的用户认证
- ✅ 图片上传功能（支持拖拽上传）
- ✅ 文件格式验证（PNG, JPG, JPEG, GIF, BMP, WEBP）
- ✅ 上传历史记录
- ✅ 检测结果查看
- ✅ 响应式UI设计
- ✅ 现代化界面风格

## 技术栈

- **后端**: Flask 3.0.0
- **数据库**: MySQL 8.0+
- **前端**: Bootstrap 5.3, Bootstrap Icons
- **密码加密**: Werkzeug
- **数据库驱动**: PyMySQL

## 快速开始

### 1. 安装MySQL

确保已安装MySQL 8.0+，并启动MySQL服务。

### 2. 创建数据库

```sql
-- 登录MySQL
mysql -u root -p

-- 执行初始化脚本
source mysql_setup.sql
```

### 3. 配置数据库连接

修改 `app.py` 中的MySQL配置：

```python
MYSQL_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'your_password',  # 修改为您的MySQL密码
    'database': 'defect_detection',
    'charset': 'utf8mb4',
    'autocommit': True
}
```

### 4. 安装依赖

```bash
pip install -r requirements.txt
```

### 5. 运行应用

```bash
python app.py
```

### 6. 访问系统

打开浏览器访问: http://localhost:5000

### 默认账户

- 用户名: `admin`
- 密码: `admin123`

## 项目结构

```
FLask_YOLODetection/
├── app.py                 # Flask主应用
├── config.py             # 配置文件
├── requirements.txt       # Python依赖
├── mysql_setup.sql       # MySQL初始化脚本
├── uploads/              # 上传的图片文件夹（自动生成）
└── templates/            # HTML模板
    ├── base.html         # 基础模板
    ├── login.html        # 登录页面
    ├── register.html     # 注册页面
    ├── dashboard.html    # 控制台页面
    ├── upload.html       # 图片上传页面
    ├── detect.html       # 检测结果页面
    └── results.html      # 检测历史页面
```

## 后续开发计划

- [x] 图片上传功能
- [ ] YOLO模型集成
- [ ] 缺陷检测算法
- [ ] 检测结果可视化
- [ ] 报告生成功能
- [ ] 用户权限管理

## 许可证

MIT License
