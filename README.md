<div align="center">

# 🚀 HTTPForge

**Lightweight Configuration-Driven HTTP API Testing CLI**

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-brightgreen)](https://github.com/gitstq/HTTPForge)
[![Code Style](https://img.shields.io/badge/Code%20Style-Black-black)](https://github.com/psf/black)

[English](#english) | [简体中文](#简体中文) | [繁體中文](#繁體中文)

</div>

---

<a name="english"></a>
## 🎉 English

### ✨ Features

- 🎯 **Zero Dependencies** - Pure Python implementation using only standard library
- 📝 **YAML Configuration** - Define API requests as reusable configurations
- 🔄 **Multi-Environment** - Switch between dev/staging/prod with one command
- 🔗 **Request Chaining** - Pass data between requests with JSONPath extraction
- 📊 **Multiple Output Formats** - JSON, Table, and Raw output modes
- 🎨 **Colorized Output** - Beautiful terminal formatting for better readability
- 🔐 **SSL Support** - Configurable SSL verification
- ⚡ **Fast & Lightweight** - Minimal overhead, maximum performance

### 🚀 Quick Start

#### Installation

```bash
# Clone the repository
git clone https://github.com/gitstq/HTTPForge.git
cd HTTPForge

# Install HTTPForge
pip install -e .

# Or run directly without installation
python httpforge.py
```

#### Initialize Configuration

```bash
# Create default configuration file
httpforge init
```

This creates `httpforge.yaml` with sample configurations.

#### Define Your API Requests

Edit `httpforge.yaml`:

```yaml
# Global settings
global:
  base_url: https://api.example.com
  headers:
    Content-Type: application/json

# Environment configurations
environments:
  dev:
    base_url: http://localhost:3000
  prod:
    base_url: https://api.example.com

# Request definitions
requests:
  get-users:
    method: GET
    url: /users
    description: Get all users

  create-user:
    method: POST
    url: /users
    description: Create a new user
    body:
      name: John Doe
      email: john@example.com
```

#### Execute Requests

```bash
# List all available requests
httpforge list

# Execute a request
httpforge run get-users

# Execute with specific environment
httpforge run get-users -e prod

# Execute with parameters
httpforge run get-user -p id=123

# Verbose output
httpforge run create-user -v
```

#### Quick HTTP Requests

```bash
# Quick GET request
httpforge quick https://api.example.com/users

# Quick POST request
httpforge quick https://api.example.com/users -X POST -d '{"name":"John"}'

# With custom headers
httpforge quick https://api.example.com/users -H "Authorization: Bearer token"
```

### 📖 Advanced Usage

#### Request Chaining

Chain requests to pass data between them:

```yaml
requests:
  create-and-verify:
    method: POST
    url: /users
    body:
      name: Test User
    chain:
      - extract: $.id
        as: user_id
      - request: get-user
        params:
          id: "{{user_id}}"
```

#### Variable Substitution

Use Mustache-style templates:

```yaml
requests:
  get-user:
    method: GET
    url: /users/{{id}}
    params:
      id: 1
```

#### JSONPath Extraction

Extract values from responses:

```yaml
chain:
  - extract: $.data[0].id
    as: first_item_id
```

### 📦 Project Structure

```
HTTPForge/
├── httpforge.py          # Main CLI application
├── setup.py              # Package setup
├── pyproject.toml        # Project configuration
├── Makefile              # Build automation
├── LICENSE               # MIT License
├── README.md             # Documentation
├── examples/
│   └── httpforge.yaml    # Example configuration
└── tests/
    └── test_httpforge.py # Test suite
```

### 💡 Design Philosophy

HTTPForge was designed with these principles:

1. **Simplicity** - Easy to learn, easy to use
2. **Zero Dependencies** - No external packages required
3. **Configuration-Driven** - Version control your API tests
4. **Developer-Friendly** - Beautiful output, intuitive commands

### 📋 Requirements

- Python 3.8 or higher
- No additional dependencies required

### 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

<a name="简体中文"></a>
## 🎉 简体中文

### ✨ 核心特性

- 🎯 **零依赖** - 纯Python实现，仅使用标准库
- 📝 **YAML配置驱动** - 将API请求定义为可复用的配置
- 🔄 **多环境支持** - 一键切换 dev/staging/prod 环境
- 🔗 **请求链式调用** - 通过JSONPath提取在请求间传递数据
- 📊 **多种输出格式** - 支持 JSON、表格和原始输出模式
- 🎨 **彩色终端输出** - 美观的格式化输出，提升可读性
- 🔐 **SSL支持** - 可配置的SSL验证
- ⚡ **快速轻量** - 最小开销，最大性能

### 🚀 快速开始

#### 安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/HTTPForge.git
cd HTTPForge

# 安装 HTTPForge
pip install -e .

# 或直接运行，无需安装
python httpforge.py
```

#### 初始化配置

```bash
# 创建默认配置文件
httpforge init
```

这将创建包含示例配置的 `httpforge.yaml` 文件。

#### 定义API请求

编辑 `httpforge.yaml`：

```yaml
# 全局设置
global:
  base_url: https://api.example.com
  headers:
    Content-Type: application/json

# 环境配置
environments:
  dev:
    base_url: http://localhost:3000
  prod:
    base_url: https://api.example.com

# 请求定义
requests:
  get-users:
    method: GET
    url: /users
    description: 获取所有用户

  create-user:
    method: POST
    url: /users
    description: 创建新用户
    body:
      name: John Doe
      email: john@example.com
```

#### 执行请求

```bash
# 列出所有可用请求
httpforge list

# 执行请求
httpforge run get-users

# 使用特定环境执行
httpforge run get-users -e prod

# 带参数执行
httpforge run get-user -p id=123

# 详细输出
httpforge run create-user -v
```

#### 快速HTTP请求

```bash
# 快速GET请求
httpforge quick https://api.example.com/users

# 快速POST请求
httpforge quick https://api.example.com/users -X POST -d '{"name":"John"}'

# 自定义请求头
httpforge quick https://api.example.com/users -H "Authorization: Bearer token"
```

### 📖 高级用法

#### 请求链式调用

链式请求以在请求间传递数据：

```yaml
requests:
  create-and-verify:
    method: POST
    url: /users
    body:
      name: Test User
    chain:
      - extract: $.id
        as: user_id
      - request: get-user
        params:
          id: "{{user_id}}"
```

#### 变量替换

使用Mustache风格模板：

```yaml
requests:
  get-user:
    method: GET
    url: /users/{{id}}
    params:
      id: 1
```

#### JSONPath提取

从响应中提取值：

```yaml
chain:
  - extract: $.data[0].id
    as: first_item_id
```

### 📦 项目结构

```
HTTPForge/
├── httpforge.py          # 主CLI应用程序
├── setup.py              # 包设置
├── pyproject.toml        # 项目配置
├── Makefile              # 构建自动化
├── LICENSE               # MIT许可证
├── README.md             # 文档
├── examples/
│   └── httpforge.yaml    # 示例配置
└── tests/
    └── test_httpforge.py # 测试套件
```

### 💡 设计理念

HTTPForge遵循以下设计原则：

1. **简洁性** - 易学易用
2. **零依赖** - 无需外部包
3. **配置驱动** - 版本控制你的API测试
4. **开发者友好** - 美观的输出，直观的命令

### 📋 环境要求

- Python 3.8 或更高版本
- 无需额外依赖

### 🤝 贡献指南

欢迎贡献！请随时提交Pull Request。

1. Fork 仓库
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

### 📄 开源协议

本项目采用 MIT 许可证 - 详情请参阅 [LICENSE](LICENSE) 文件。

---

<a name="繁體中文"></a>
## 🎉 繁體中文

### ✨ 核心特性

- 🎯 **零依賴** - 純Python實現，僅使用標準庫
- 📝 **YAML配置驅動** - 將API請求定義為可複用的配置
- 🔄 **多環境支援** - 一鍵切換 dev/staging/prod 環境
- 🔗 **請求鏈式調用** - 通過JSONPath提取在請求間傳遞數據
- 📊 **多種輸出格式** - 支援 JSON、表格和原始輸出模式
- 🎨 **彩色終端輸出** - 美觀的格式化輸出，提升可讀性
- 🔐 **SSL支援** - 可配置的SSL驗證
- ⚡ **快速輕量** - 最小開銷，最大性能

### 🚀 快速開始

#### 安裝

```bash
# 克隆倉庫
git clone https://github.com/gitstq/HTTPForge.git
cd HTTPForge

# 安裝 HTTPForge
pip install -e .

# 或直接運行，無需安裝
python httpforge.py
```

#### 初始化配置

```bash
# 創建默認配置文件
httpforge init
```

這將創建包含示例配置的 `httpforge.yaml` 文件。

#### 定義API請求

編輯 `httpforge.yaml`：

```yaml
# 全局設置
global:
  base_url: https://api.example.com
  headers:
    Content-Type: application/json

# 環境配置
environments:
  dev:
    base_url: http://localhost:3000
  prod:
    base_url: https://api.example.com

# 請求定義
requests:
  get-users:
    method: GET
    url: /users
    description: 獲取所有用戶

  create-user:
    method: POST
    url: /users
    description: 創建新用戶
    body:
      name: John Doe
      email: john@example.com
```

#### 執行請求

```bash
# 列出所有可用請求
httpforge list

# 執行請求
httpforge run get-users

# 使用特定環境執行
httpforge run get-users -e prod

# 帶參數執行
httpforge run get-user -p id=123

# 詳細輸出
httpforge run create-user -v
```

#### 快速HTTP請求

```bash
# 快速GET請求
httpforge quick https://api.example.com/users

# 快速POST請求
httpforge quick https://api.example.com/users -X POST -d '{"name":"John"}'

# 自定義請求頭
httpforge quick https://api.example.com/users -H "Authorization: Bearer token"
```

### 📖 高級用法

#### 請求鏈式調用

鏈式請求以在請求間傳遞數據：

```yaml
requests:
  create-and-verify:
    method: POST
    url: /users
    body:
      name: Test User
    chain:
      - extract: $.id
        as: user_id
      - request: get-user
        params:
          id: "{{user_id}}"
```

#### 變量替換

使用Mustache風格模板：

```yaml
requests:
  get-user:
    method: GET
    url: /users/{{id}}
    params:
      id: 1
```

#### JSONPath提取

從響應中提取值：

```yaml
chain:
  - extract: $.data[0].id
    as: first_item_id
```

### 📦 項目結構

```
HTTPForge/
├── httpforge.py          # 主CLI應用程序
├── setup.py              # 包設置
├── pyproject.toml        # 項目配置
├── Makefile              # 構建自動化
├── LICENSE               # MIT許可證
├── README.md             # 文檔
├── examples/
│   └── httpforge.yaml    # 示例配置
└── tests/
    └── test_httpforge.py # 測試套件
```

### 💡 設計理念

HTTPForge遵循以下設計原則：

1. **簡潔性** - 易學易用
2. **零依賴** - 無需外部包
3. **配置驅動** - 版本控制你的API測試
4. **開發者友好** - 美觀的輸出，直觀的命令

### 📋 環境要求

- Python 3.8 或更高版本
- 無需額外依賴

### 🤝 貢獻指南

歡迎貢獻！請隨時提交Pull Request。

1. Fork 倉庫
2. 創建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打開 Pull Request

### 📄 開源協議

本項目採用 MIT 許可證 - 詳情請參閱 [LICENSE](LICENSE) 文件。

---

## 🔗 Links

- **Repository**: https://github.com/gitstq/HTTPForge
- **Issues**: https://github.com/gitstq/HTTPForge/issues
- **Documentation**: https://github.com/gitstq/HTTPForge#readme

## 🙏 Acknowledgments

- Inspired by HTTPie, curl, and Postman
- Built with ❤️ for the developer community

---

<div align="center">

**Made with 💻 and ☕ by HTTPForge Team**

</div>
