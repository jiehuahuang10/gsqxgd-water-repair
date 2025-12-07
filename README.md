# 💧 供水抢修工程工单系统

广州市增城自来水有限公司供水抢修工程工单自动填表系统

## ✨ 功能特点

- 📝 **智能填表** - 自动填充施工工单、签证记录表、施工图片等多个Word文档
- 📊 **多工程管理** - 支持同时录入多个工程信息
- 🔢 **自动编号** - 根据施工日期自动生成工程编号
- 👁️ **实时预览** - 生成后可直接预览文档内容
- 🖨️ **一键打印** - 支持直接打印各类文档
- 📦 **批量下载** - 一键打包下载所有生成的文档
- 💾 **云端存储** - 支持 Supabase 数据库存储工程数据
- 🔐 **用户登录** - 安全的用户认证系统

## 🚀 快速开始

### 本地运行

1. 克隆仓库
```bash
git clone https://github.com/your-username/gsqxgd-water-repair.git
cd gsqxgd-water-repair
```

2. 安装依赖
```bash
pip install -r requirements.txt
```

3. 运行应用
```bash
streamlit run app.py
```

4. 打开浏览器访问 http://localhost:8501

### 默认登录账号

| 用户名 | 密码 | 角色 |
|--------|------|------|
| admin | admin123 | 管理员 |
| user | user123 | 普通用户 |
| 石滩 | shitan2025 | 用户 |

## 📁 项目结构

```
├── app.py                 # 主应用程序
├── document_generator.py  # Word文档生成器
├── database.py           # 数据库操作模块
├── config.py             # 配置文件
├── requirements.txt      # Python依赖
├── templates/            # Word文档模板
│   ├── 附件2--广州市增城自来水有限公司施工工单.docx
│   ├── 附件6.1--爆漏抢修施工情况及签证记录表.docx
│   └── 附件7--施工图片.doc
└── .streamlit/
    └── config.toml       # Streamlit配置
```

## ☁️ 云端部署 (Streamlit Cloud)

1. Fork 此仓库到您的 GitHub
2. 访问 https://share.streamlit.io
3. 连接您的 GitHub 账号
4. 选择仓库和 `app.py` 文件
5. 在 Settings -> Secrets 中添加：

```toml
SUPABASE_URL = "your-supabase-url"
SUPABASE_KEY = "your-supabase-key"
SUPABASE_ANON_KEY = "your-anon-key"
```

## 🛠️ 技术栈

- **前端框架**: Streamlit
- **文档处理**: python-docx
- **数据库**: Supabase (PostgreSQL)
- **部署**: Streamlit Cloud

## 📝 生成的文档

1. **附件2** - 广州市增城自来水有限公司施工工单
2. **附件6** - 爆漏抢修施工情况及签证记录表（每个工程一份）
3. **附件7** - 施工图片

## 📜 许可证

MIT License

## 👨‍💻 开发者

广州市增城自来水有限公司 供水服务部

---

© 2025 广州市增城自来水有限公司

