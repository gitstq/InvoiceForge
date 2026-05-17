<div align="center">

# InvoiceForge

**轻量级开源发票与账单管理引擎**

[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Tests: 170](https://img.shields.io/badge/Tests-170%20passed-brightgreen.svg)]()
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-success.svg)]()
[![PRs Welcome](https://img.shields.io/badge/PRs-Welcome-yellow.svg)]()

[简体中文](#简体中文) | [繁體中文](#繁體中文) | [English](#english)

</div>

---

<a id="简体中文"></a>

## 简体中文

### 🎉 项目介绍

InvoiceForge 是一款轻量级的开源发票与账单管理引擎，专为个人开发者、自由职业者和小型团队设计。它的核心理念是：**自托管、零依赖、隐私优先**，作为 SaaS 账单工具的完美替代方案。

**解决的核心痛点：**

- **SaaS 订阅费用高昂**：DocuSign 每用户每月 $25，FreshBooks 每月 $17 —— 对于个人开发者和小团队来说，这些费用长期累积是一笔不小的开销。
- **数据隐私隐患**：将财务数据交给第三方平台，存在数据泄露和被滥用的风险。
- **供应商锁定**：一旦深度使用某个 SaaS 平台，数据和业务流程就被绑定，迁移成本极高。

**我们的差异化优势：**

- **零外部依赖** —— 仅需 Python 3.8+ 标准库，无需安装任何第三方包
- **纯 Python 实现** —— 包括 PDF 生成引擎，完全不依赖 ReportLab、WeasyPrint 等库
- **内置 Web 仪表盘** —— 现代化响应式 SPA 仪表盘，无需 Node.js 构建工具
- **隐私至上** —— 所有数据存储在本地 SQLite 数据库，不依赖任何云服务

> 💡 本项目受到 [vibebooks](https://github.com/nickarora/vibebooks) 等开源账单工具的启发，但以零依赖的理念从零重新构建。

---

### ✨ 核心特性

- 💰 **完整的发票管理** —— 创建、发送、追踪发票，支持完整的状态工作流（草稿 → 已发送 → 已付款 → 已逾期 → 已取消）
- 🌍 **多币种支持** —— 支持 50+ 种货币，具备规范的格式化显示，支持手动设置汇率
- 🧾 **税务计算引擎** —— 支持复合税、含税/不含税定价，内置 20+ 预定义税务配置（美国销售税、欧盟 VAT、中国增值税、日本消费税等）
- 📄 **纯 Python PDF 生成** —— 无需任何外部库即可生成专业级 PDF 发票
- 🖥️ **内置 Web 仪表盘** —— 现代化响应式 SPA 仪表盘，无需 Node.js
- 🔌 **RESTful API** —— 完整的 CRUD API，方便与其他工具集成
- 📊 **营收分析** —— 营收统计、逾期追踪、客户分布分析
- 📤 **数据导出** —— 支持导出为 JSON / CSV 格式
- 🔒 **隐私优先** —— 所有数据存储在本地 SQLite，无云端依赖
- 🚀 **零依赖** —— 仅需 Python 3.8+ 标准库
- 🛠️ **CLI 工具** —— 8 个强大的命令行指令，满足终端用户需求
- ✅ **170 个单元测试** —— 经过充分测试，代码可靠稳定

---

### 🚀 快速开始

**环境要求：**

- Python 3.8 或更高版本
- 无需其他任何依赖

**安装：**

```bash
git clone https://github.com/gitstq/InvoiceForge.git
cd InvoiceForge
pip install -e .
```

**快速启动（三种方式）：**

1. **Web 仪表盘：**
```bash
invoiceforge serve
# 在浏览器中打开 http://localhost:8080
```

2. **CLI - 设置向导：**
```bash
invoiceforge setup
```

3. **CLI - 创建发票：**
```bash
invoiceforge create-invoice
```

---

### 📖 详细使用指南

#### CLI 命令

```bash
invoiceforge serve              # 启动 Web 服务器（默认端口 8080）
invoiceforge serve --port 3000  # 自定义端口
invoiceforge setup              # 组织信息设置向导
invoiceforge create-invoice     # 创建新发票
invoiceforge list invoices      # 列出所有发票
invoiceforge list clients       # 列出所有客户
invoiceforge pdf <id>           # 为指定发票生成 PDF
invoiceforge stats              # 显示营收统计
invoiceforge export json        # 导出为 JSON 格式
invoiceforge export csv         # 导出为 CSV 格式
invoiceforge import data.json   # 从 JSON 文件导入
```

#### API 接口

| 方法 | 端点 | 说明 |
|------|------|------|
| GET | /api/clients | 获取客户列表 |
| POST | /api/clients | 创建客户 |
| GET | /api/invoices | 获取发票列表 |
| POST | /api/invoices | 创建发票 |
| GET | /api/invoices/{id} | 获取发票详情 |
| PUT | /api/invoices/{id} | 更新发票 |
| DELETE | /api/invoices/{id} | 删除发票 |
| POST | /api/invoices/{id}/send | 标记为已发送 |
| POST | /api/invoices/{id}/pay | 记录付款 |
| GET | /api/invoices/{id}/pdf | 下载 PDF |
| GET | /api/stats/revenue | 营收统计 |
| GET | /api/stats/overview | 仪表盘概览 |
| GET | /api/organization | 获取组织信息 |
| PUT | /api/organization | 更新组织信息 |

#### Web 仪表盘功能

- 📊 仪表盘概览，展示关键指标
- 📋 发票列表，支持按状态筛选
- 👥 客户管理
- ⚙️ 组织设置
- 📄 一键下载 PDF

---

### 💡 设计思路与迭代规划

#### 设计理念

- **零依赖优先**：除项目本身外，不需要 `pip install` 任何第三方包
- **隐私即设计**：所有数据始终保存在本地
- **简洁胜于复杂**：易于部署，易于使用
- **可扩展性**：提供清晰的 API 接口，方便与其他系统集成

#### 开发路线图

- [ ] 邮件发送集成（SMTP）
- [ ] 周期性重复发票
- [ ] 支付网关集成（Stripe、PayPal）
- [ ] 多用户支持与身份认证
- [ ] 发票模板自定义
- [ ] 移动端响应式优化
- [ ] Docker 部署支持
- [ ] 插件系统

---

### 📦 打包与部署指南

#### 直接运行

```bash
python -m invoiceforge serve
```

#### 安装为 CLI 工具

```bash
pip install -e .
invoiceforge serve
```

#### 配置文件

配置文件路径：`~/.invoiceforge/config.json`

```json
{
  "database_path": "~/.invoiceforge/invoices.db",
  "server_port": 8080,
  "default_currency": "USD",
  "default_tax_rate": 0.10
}
```

#### 兼容环境

- ✅ Linux（Ubuntu 18+、Debian 10+、CentOS 7+）
- ✅ macOS 10.15+
- ✅ Windows 10+
- ✅ Python 3.8、3.9、3.10、3.11、3.12

---

### 🤝 贡献指南

我们欢迎并感谢所有形式的贡献！参与方式如下：

1. Fork 本仓库
2. 创建功能分支（`git checkout -b feature/amazing-feature`）
3. 提交你的更改（`git commit -m 'feat: add amazing feature'`）
4. 推送到分支（`git push origin feature/amazing-feature`）
5. 发起 Pull Request

**提交信息规范（Angular Convention）：**

- `feat:` 新功能
- `fix:` Bug 修复
- `docs:` 文档更新
- `refactor:` 代码重构
- `test:` 测试新增或修改
- `chore:` 构建/工具链变更

---

### 📄 开源协议

本项目基于 [MIT 协议](LICENSE) 开源。

---

<a id="繁體中文"></a>

## 繁體中文

### 🎉 專案介紹

InvoiceForge 是一款輕量級的開源發票與帳單管理引擎，專為個人開發者、自由工作者和小型團隊設計。它的核心理念是：**自託管、零依賴、隱私優先**，作為 SaaS 帳單工具的完美替代方案。

**解決的核心痛點：**

- **SaaS 訂閱費用高昂**：DocuSign 每位使用者每月 $25，FreshBooks 每月 $17 —— 對個人開發者和小團隊來說，長期累積下來是一筆可觀的開銷。
- **資料隱私隱患**：將財務資料交給第三方平台，存在資料外洩和被濫用的風險。
- **供應商鎖定**：一旦深度使用某個 SaaS 平台，資料和業務流程就被綁定，遷移成本極高。

**我們的差異化優勢：**

- **零外部依賴** —— 僅需 Python 3.8+ 標準函式庫，無需安裝任何第三方套件
- **純 Python 實作** —— 包含 PDF 生成引擎，完全不依賴 ReportLab、WeasyPrint 等函式庫
- **內建 Web 儀表板** —— 現代化響應式 SPA 儀表板，無需 Node.js 建置工具
- **隱私至上** —— 所有資料儲存在本地 SQLite 資料庫，不依賴任何雲端服務

> 💡 本專案受到 [vibebooks](https://github.com/nickarora/vibebooks) 等開源帳單工具的啟發，但以零依賴的理念從零重新建構。

---

### ✨ 核心特性

- 💰 **完整的發票管理** —— 建立發票、發送發票、追蹤發票，支援完整的狀態工作流（草稿 → 已發送 → 已付款 → 已逾期 → 已取消）
- 🌍 **多幣種支援** —— 支援 50+ 種貨幣，具備規範的格式化顯示，支援手動設定匯率
- 🧾 **稅務計算引擎** —— 支援複合稅、含稅/不含稅定價，內建 20+ 預定義稅務設定（美國銷售稅、歐盟 VAT、中國增值稅、日本消費稅等）
- 📄 **純 Python PDF 生成** —— 無需任何外部函式庫即可生成專業級 PDF 發票
- 🖥️ **內建 Web 儀表板** —— 現代化響應式 SPA 儀表板，無需 Node.js
- 🔌 **RESTful API** —— 完整的 CRUD API，方便與其他工具整合
- 📊 **營收分析** —— 營收統計、逾期追蹤、客戶分布分析
- 📤 **資料匯出** —— 支援匯出為 JSON / CSV 格式
- 🔒 **隱私優先** —— 所有資料儲存在本地 SQLite，無雲端依賴
- 🚀 **零依賴** —— 僅需 Python 3.8+ 標準函式庫
- 🛠️ **CLI 工具** —— 8 個強大的命令列指令，滿足終端使用者需求
- ✅ **170 個單元測試** —— 經過充分測試，程式碼可靠穩定

---

### 🚀 快速開始

**環境需求：**

- Python 3.8 或更高版本
- 無需其他任何依賴

**安裝：**

```bash
git clone https://github.com/gitstq/InvoiceForge.git
cd InvoiceForge
pip install -e .
```

**快速啟動（三種方式）：**

1. **Web 儀表板：**
```bash
invoiceforge serve
# 在瀏覽器中開啟 http://localhost:8080
```

2. **CLI - 設定精靈：**
```bash
invoiceforge setup
```

3. **CLI - 建立發票：**
```bash
invoiceforge create-invoice
```

---

### 📖 詳細使用指南

#### CLI 指令

```bash
invoiceforge serve              # 啟動 Web 伺服器（預設連接埠 8080）
invoiceforge serve --port 3000  # 自訂連接埠
invoiceforge setup              # 組織資訊設定精靈
invoiceforge create-invoice     # 建立新發票
invoiceforge list invoices      # 列出所有發票
invoiceforge list clients       # 列出所有客戶
invoiceforge pdf <id>           # 為指定發票生成 PDF
invoiceforge stats              # 顯示營收統計
invoiceforge export json        # 匯出為 JSON 格式
invoiceforge export csv         # 匯出為 CSV 格式
invoiceforge import data.json   # 從 JSON 檔案匯入
```

#### API 介面

| 方法 | 端點 | 說明 |
|------|------|------|
| GET | /api/clients | 取得客戶列表 |
| POST | /api/clients | 建立客戶 |
| GET | /api/invoices | 取得發票列表 |
| POST | /api/invoices | 建立發票 |
| GET | /api/invoices/{id} | 取得發票詳情 |
| PUT | /api/invoices/{id} | 更新發票 |
| DELETE | /api/invoices/{id} | 刪除發票 |
| POST | /api/invoices/{id}/send | 標記為已發送 |
| POST | /api/invoices/{id}/pay | 記錄付款 |
| GET | /api/invoices/{id}/pdf | 下載 PDF |
| GET | /api/stats/revenue | 營收統計 |
| GET | /api/stats/overview | 儀表板概覽 |
| GET | /api/organization | 取得組織資訊 |
| PUT | /api/organization | 更新組織資訊 |

#### Web 儀表板功能

- 📊 儀表板概覽，展示關鍵指標
- 📋 發票列表，支援按狀態篩選
- 👥 客戶管理
- ⚙️ 組織設定
- 📄 一鍵下載 PDF

---

### 💡 設計思路與迭代規劃

#### 設計理念

- **零依賴優先**：除專案本身外，不需要 `pip install` 任何第三方套件
- **隱私即設計**：所有資料始終儲存在本地
- **簡潔勝於複雜**：易於部署，易於使用
- **可擴充性**：提供清晰的 API 介面，方便與其他系統整合

#### 開發路線圖

- [ ] 郵件發送整合（SMTP）
- [ ] 週期性重複發票
- [ ] 支付閘道整合（Stripe、PayPal）
- [ ] 多使用者支援與身份驗證
- [ ] 發票範本自訂
- [ ] 行動裝置響應式優化
- [ ] Docker 部署支援
- [ ] 外掛系統

---

### 📦 打包與部署指南

#### 直接執行

```bash
python -m invoiceforge serve
```

#### 安裝為 CLI 工具

```bash
pip install -e .
invoiceforge serve
```

#### 設定檔

設定檔路徑：`~/.invoiceforge/config.json`

```json
{
  "database_path": "~/.invoiceforge/invoices.db",
  "server_port": 8080,
  "default_currency": "USD",
  "default_tax_rate": 0.10
}
```

#### 相容環境

- ✅ Linux（Ubuntu 18+、Debian 10+、CentOS 7+）
- ✅ macOS 10.15+
- ✅ Windows 10+
- ✅ Python 3.8、3.9、3.10、3.11、3.12

---

### 🤝 貢獻指南

我們歡迎並感謝所有形式的貢獻！參與方式如下：

1. Fork 本儲存庫
2. 建立功能分支（`git checkout -b feature/amazing-feature`）
3. 提交你的變更（`git commit -m 'feat: add amazing feature'`）
4. 推送到分支（`git push origin feature/amazing-feature`）
5. 發起 Pull Request

**提交訊息規範（Angular Convention）：**

- `feat:` 新功能
- `fix:` Bug 修復
- `docs:` 文件更新
- `refactor:` 程式碼重構
- `test:` 測試新增或修改
- `chore:` 建置/工具鏈變更

---

### 📄 開源協議

本專案基於 [MIT 協議](LICENSE) 開源。

---

<a id="english"></a>

## English

### 🎉 Project Introduction

InvoiceForge is a lightweight, open-source invoice and billing management engine designed for indie developers, freelancers, and small teams. Its core philosophy: **self-hosted, zero dependencies, privacy-first** — a compelling alternative to SaaS billing tools.

**Pain Points We Solve:**

- **Expensive SaaS subscriptions**: DocuSign at $25/user/month, FreshBooks at $17/month — these costs add up quickly for individuals and small teams.
- **Data privacy concerns**: Entrusting your financial data to third-party platforms introduces risks of data breaches and misuse.
- **Vendor lock-in**: Deep integration with a SaaS platform binds your data and workflows, making migration prohibitively expensive.

**What Sets Us Apart:**

- **Zero external dependencies** — only Python 3.8+ standard library required, no third-party packages
- **Pure Python implementation** — including the PDF generation engine, with no reliance on ReportLab, WeasyPrint, or similar libraries
- **Built-in web dashboard** — modern responsive SPA dashboard, no Node.js build toolchain needed
- **Privacy by design** — all data stored locally in SQLite, no cloud dependency whatsoever

> 💡 Inspired by open-source billing tools like [vibebooks](https://github.com/nickarora/vibebooks), but rebuilt from the ground up with a zero-dependency philosophy.

---

### ✨ Core Features

- 💰 **Complete Invoice Management** — Create, send, and track invoices with a full status workflow (Draft → Sent → Paid → Overdue → Cancelled)
- 🌍 **Multi-Currency Support** — 50+ currencies with proper formatting and manual exchange rate configuration
- 🧾 **Tax Calculation Engine** — Compound tax, tax-inclusive/exclusive pricing, 20+ predefined tax profiles (US Sales Tax, EU VAT, China VAT, Japan Consumption Tax, etc.)
- 📄 **Pure Python PDF Generation** — Generate professional PDF invoices without any external library
- 🖥️ **Built-in Web Dashboard** — Modern responsive SPA dashboard, no Node.js required
- 🔌 **RESTful API** — Full CRUD API for seamless integration with other tools
- 📊 **Revenue Analytics** — Revenue statistics, overdue tracking, and client breakdown analysis
- 📤 **Data Export** — Export to JSON and CSV formats
- 🔒 **Privacy-First** — All data stored locally in SQLite, zero cloud dependency
- 🚀 **Zero Dependencies** — Only Python 3.8+ standard library required
- 🛠️ **CLI Tool** — 8 powerful commands for terminal users
- ✅ **170 Unit Tests** — Thoroughly tested and reliable codebase

---

### 🚀 Quick Start

**Prerequisites:**

- Python 3.8 or higher
- No other dependencies needed

**Installation:**

```bash
git clone https://github.com/gitstq/InvoiceForge.git
cd InvoiceForge
pip install -e .
```

**Get Started (3 ways):**

1. **Web Dashboard:**
```bash
invoiceforge serve
# Open http://localhost:8080 in your browser
```

2. **CLI - Setup wizard:**
```bash
invoiceforge setup
```

3. **CLI - Create invoice:**
```bash
invoiceforge create-invoice
```

---

### 📖 Detailed Usage Guide

#### CLI Commands

```bash
invoiceforge serve              # Start web server (default port 8080)
invoiceforge serve --port 3000  # Custom port
invoiceforge setup              # Organization setup wizard
invoiceforge create-invoice     # Create new invoice
invoiceforge list invoices      # List all invoices
invoiceforge list clients       # List all clients
invoiceforge pdf <id>           # Generate PDF for invoice
invoiceforge stats              # Show revenue statistics
invoiceforge export json        # Export to JSON
invoiceforge export csv         # Export to CSV
invoiceforge import data.json   # Import from JSON
```

#### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/clients | List all clients |
| POST | /api/clients | Create client |
| GET | /api/invoices | List all invoices |
| POST | /api/invoices | Create invoice |
| GET | /api/invoices/{id} | Get invoice detail |
| PUT | /api/invoices/{id} | Update invoice |
| DELETE | /api/invoices/{id} | Delete invoice |
| POST | /api/invoices/{id}/send | Mark as sent |
| POST | /api/invoices/{id}/pay | Record payment |
| GET | /api/invoices/{id}/pdf | Download PDF |
| GET | /api/stats/revenue | Revenue statistics |
| GET | /api/stats/overview | Dashboard overview |
| GET | /api/organization | Get organization info |
| PUT | /api/organization | Update organization |

#### Web Dashboard Features

- 📊 Dashboard overview with key metrics
- 📋 Invoice list with status filtering
- 👥 Client management
- ⚙️ Organization settings
- 📄 One-click PDF download

---

### 💡 Design Philosophy & Roadmap

#### Design Philosophy

- **Zero-dependency first**: no `pip install` of third-party packages beyond the project itself
- **Privacy by design**: all data stays local, always
- **Simplicity over complexity**: easy to set up, easy to use
- **Extensibility**: clean API for integration with other systems

#### Roadmap

- [ ] Email sending integration (SMTP)
- [ ] Recurring invoices
- [ ] Payment gateway integration (Stripe, PayPal)
- [ ] Multi-user support with authentication
- [ ] Invoice template customization
- [ ] Mobile-responsive improvements
- [ ] Docker deployment support
- [ ] Plugin system

---

### 📦 Packaging & Deployment

#### Direct Run

```bash
python -m invoiceforge serve
```

#### Install as CLI Tool

```bash
pip install -e .
invoiceforge serve
```

#### Configuration

Config file location: `~/.invoiceforge/config.json`

```json
{
  "database_path": "~/.invoiceforge/invoices.db",
  "server_port": 8080,
  "default_currency": "USD",
  "default_tax_rate": 0.10
}
```

#### Compatible Environments

- ✅ Linux (Ubuntu 18+, Debian 10+, CentOS 7+)
- ✅ macOS 10.15+
- ✅ Windows 10+
- ✅ Python 3.8, 3.9, 3.10, 3.11, 3.12

---

### 🤝 Contributing

Contributions of all kinds are welcome! Here's how to get started:

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

**Commit Message Convention (Angular):**

- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation update
- `refactor:` Code refactoring
- `test:` Test addition/modification
- `chore:` Build/tooling changes

---

### 📄 License

This project is licensed under the [MIT License](LICENSE).

---

<div align="center">

**InvoiceForge** — Lightweight, open-source, privacy-first billing for everyone.

Made with ❤️ by the InvoiceForge contributors

</div>
