以下是完整的README.md文件内容：
# 分数统计系统

![Python](https://img.shields.io/badge/Python-3.7%2B-blue)
![Flask](https://img.shields.io/badge/Flask-2.0%2B-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

一个专为学校活动设计的局域网分数统计系统，支持多班级、多组别同时评分，实时排名显示。

## ✨ 功能特性

- **🎯 多设备评分** - 支持同一局域网内多台设备同时评分
- **📊 实时排名** - 自动计算并实时更新班级和总排名
- **🔒 数据安全** - 双备份系统，防止数据丢失
- **⚙️ 灵活配置** - 自定义班级、组别和评委数量
- **📤 数据导出** - 支持CSV和JSON格式导出
- **🎨 响应式设计** - 适配电脑、平板、手机等多种设备

## 📦 系统要求

- **操作系统**: Windows 7+/macOS 10.12+/Linux
- **Python版本**: 3.7+
- **内存**: 至少512MB可用
- **磁盘空间**: 至少100MB可用
- **网络**: 局域网环境

## 🚀 快速开始

### 方法一：手动安装运行

1. **克隆或下载项目**
   bash
   git clone https://github.com/yourusername/score-system.git
   cd score-system


2. **安装依赖**
   bash
   pip install flask


3. **运行系统**
   bash
   python app.py


4. **访问系统**
   在浏览器中打开：`http://localhost:5000`

### 方法二：使用Docker运行

1. **构建Docker镜像**
   bash
   docker build -t score-system .


2. **运行容器**
   bash
   docker run -d -p 5000:5000 --name score-system score-system


## 📁 项目结构


score-system/
├── app.py                 # 主程序文件
├── requirements.txt       # 依赖包列表
├── Dockerfile            # Docker配置文件
├── data/                 # 数据目录
│   ├── config.json       # 系统配置
│   ├── classes.json      # 班级配置
│   ├── scores.json       # 分数数据
│   └── backups/          # 备份文件
├── templates/            # HTML模板
│   ├── index.html        # 首页
│   ├── judge.html        # 评委评分页
│   ├── ranking.html      # 排名页面
│   ├── admin.html        # 管理页面
│   └── login.html        # 登录页面
├── static/               # 静态资源
│   ├── css/
│   │   └── style.css     # 样式文件
│   ├── js/
│   │   └── main.js       # 主脚本
│   └── images/           # 图片资源
└── README.md             # 说明文档


## 🎯 使用指南

### 评委评分流程

1. **访问评分页面**
   - 打开浏览器访问 `http://服务器IP:5000/judge`
   - 选择评委编号（1-5号）

2. **选择评分对象**
   - 选择班级（如：五甲、五乙）
   - 选择组别（1-8组）

3. **进行评分**
   - 点击0-20分的评分按钮
   - 系统自动保存并跳转到下一组
   - 实时查看当前评分状态

### 查看实时排名

1. **访问排名页面**
   - 打开 `http://服务器IP:5000/ranking`
   - 查看班级内部排名
   - 查看年级排名
   - 查看总排名

2. **排名规则**
   - 按总分从高到低排序
   - 支持并列排名
   - 实时自动更新

### 系统管理

1. **管理员登录**
   - 访问 `http://服务器IP:5000/admin`
   - 默认密码：`admin`

2. **系统配置**
   - 设置评委数量（1-10人）
   - 修改最高分数（默认20分）
   - 配置服务器端口

3. **数据管理**
   - 导出CSV格式数据
   - 创建系统备份
   - 恢复备份数据
   - 重置所有分数

## ⚙️ 配置说明

### 基本配置 (data/config.json)

json
{
    "judges_count": 5,
    "password": "admin",
    "port": 5000,
    "auto_save": true,
    "max_score": 20,
    "max_judges": 10
}


### 班级配置 (data/classes.json)

json
{
    "classes": [
        {
            "name": "五甲",
            "grade": "五年级", 
            "groups": 8
        },
        {
            "name": "五乙",
            "grade": "五年级",
            "groups": 8
        },
        {
            "name": "六甲", 
            "grade": "六年级",
            "groups": 8
        }
    ]
}


## 🔧 API接口文档

### 获取分数数据
http
GET /api/scores
Response: 
{
    "scores": {
        "五甲": {
            "1": [18, 16, 17, null, null],
            "2": [15, 14, 16, 18, 17]
        }
    },
    "last_updated": "2024-01-01T10:00:00"
}


### 提交评分
http
POST /api/scores
Content-Type: application/json

{
    "judge": 0,
    "class": "五甲",
    "group": "1", 
    "score": 18
}

Response: {"status": "success"}


### 导出数据
http
GET /api/export_csv    # 导出CSV格式
GET /api/export_json   # 导出JSON备份


## 🐳 Docker部署

### 构建镜像
bash
docker build -t score-system .


### 运行容器
bash
docker run -d \
  -p 5000:5000 \
  -v $(pwd)/data:/app/data \
  --name score-system \
  score-system


### Docker Compose部署
yaml
version: '3.8'
services:
  score-system:
    build: .
    ports:
      ◦ "5000:5000"

    volumes:
      ◦ ./data:/app/data

    restart: unless-stopped


## ❓ 常见问题

### Q: 如何修改服务器端口？
A: 编辑 `data/config.json` 文件中的 `port` 字段，然后重启服务。

### Q: 忘记管理员密码怎么办？
A: 删除 `data/config.json` 文件，系统将恢复默认密码 `admin`。

### Q: 如何增加评委数量？
A: 在管理页面修改评委数量配置，或直接编辑配置文件。

### Q: 数据如何备份？
A: 使用管理页面的备份功能，或手动复制 `data` 目录。

### Q: 支持多少位评委同时评分？
A: 系统默认支持5位评委，最多可配置10位评委。

## 🐛 故障排除

### 端口被占用错误
bash
查找占用端口的进程

netstat -ano | findstr :5000  # Windows
lsof -i :5000                 # Linux/macOS

修改端口后重启

python app.py --port 5001


### 权限问题
bash
Windows 以管理员身份运行

python app.py

Linux 使用sudo

sudo python app.py


### 依赖安装问题
bash
使用清华镜像源加速

pip install -i https://pypi.tuna.tsinghua.edu.cn/simple flask

或使用conda

conda install flask


## 📊 数据格式说明

### 评分数据结构
json
{
    "五甲": {
        "1": [18, 16, 17, null, null],
        "2": [15, 14, 16, 18, 17],
        "3": [null, null, null, null, null]
    },
    "五乙": {
        "1": [20, 19, 18, 17, 16],
        "2": [15, 14, 13, 12, 11]
    }
}


### 排名计算规则
- **总分计算**: 过滤无效分数后求和
- **并列处理**: 相同分数获得相同名次
- **排序规则**: 按总分降序，总分相同按班级名称升序

### v1.0.0 (2025-12-03)
- 初始版本发布
- 基础评分功能
- 实时排名系统
- 数据管理功能

## 🤝 参与贡献

我们欢迎任何形式的贡献！请参考以下步骤：

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启Pull Request

## 📞 联系我们

- **项目主页**: [GitHub Repository](https://github.com/Stitch62226/-Local_Area_Network_Scoring_system)
- **问题反馈**: [Issues](https://github.com/Stitch62226/-Local_Area_Network_Scoring_system/issues)
- **文档地址**: [Wiki](https://github.com/Stitch62226/-Local_Area_Network_Scoring_system/wiki)

## 🙏 致谢

感谢以下开源项目：
- [Flask](https://github.com/pallets/flask) - Web框架
- 所有贡献者和用户的支持

---

<div align="center">

**如果这个项目对您有帮助，请给个 ⭐️ 支持一下！**

</div>


配套文件

requirements.txt

Flask==2.3.3
Werkzeug==2.3.7


Dockerfile

FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

VOLUME /app/data

EXPOSE 5000

CMD ["python", "app.py"]
