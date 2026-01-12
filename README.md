# AI 标书生成助手 (MVP)

基于 DeepSeek-V3 的标书自动生成系统，通过解析用户上传的招标文件和企业素材，自动生成符合招标要求的投标响应文档。

## 核心功能

- 📁 **文件解析**：支持 PDF/Word 招标文件解析
- 📝 **双模式生成**：精简模式（快速响应）和长文模式（正式应标）
- 🎯 **智能匹配**：自动对接企业素材与招标需求
- ✅ **合规性检查**：生成应标偏离表，标注需人工补充的内容
- 📄 **多格式导出**：支持 Markdown 和 Word 格式导出
- 🔄 **一致性保障**：生成事实清单，确保文档前后数据一致

## 技术栈

- **后端**：Python + FastAPI
- **大模型**：DeepSeek-V3 (128K 上下文)
- **文档处理**：Marker/Docling (PDF 转 Markdown)、python-docx (Word 生成)
- **前端**：HTML + CSS + JavaScript
- **API 框架**：FastAPI (异步处理)

## 项目结构

```
ai-bid-generator/
├── backend/                 # 后端服务
│   ├── app.py              # FastAPI 主应用
│   ├── config.py           # 配置文件
│   ├── models/             # 数据模型
│   ├── services/           # 业务逻辑
│   │   ├── file_parser.py  # 文件解析服务
│   │   ├── llm_client.py   # 大模型客户端
│   │   └── bid_generator.py # 标书生成服务
│   └── utils/              # 工具函数
├── frontend/               # 前端页面
│   ├── index.html         # 主页面
│   ├── styles.css         # 样式文件
│   └── script.js          # 交互逻辑
├── requirements.txt        # 依赖列表
└── README.md              # 项目说明
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

创建 `.env` 文件，配置 DeepSeek API 密钥：

```env
DEEPSEEK_API_KEY=your_api_key_here
```

### 3. 启动后端服务

```bash
cd backend
uvicorn app:app --reload
```

### 4. 访问前端页面

打开浏览器访问：http://localhost:8000

## 使用流程

1. **上传招标文件**：选择 PDF 或 Word 格式的招标文件
2. **输入企业素材**：粘贴或上传企业基本信息、项目案例等
3. **选择生成模式**：
   - 精简模式：快速响应，适合内部校对或小额标
   - 长文模式：正式应标，完整覆盖招标要求
4. **开始生成**：系统自动解析招标文件并生成投标文档
5. **下载结果**：选择 Markdown 或 Word 格式下载生成的标书

## 核心业务流程

1. **文件解析**：提取招标文件的招标要求和目录结构
2. **素材匹配**：将企业素材与招标需求进行匹配
3. **模式生成**：根据选择的模式生成响应内容
4. **一致性检查**：确保生成内容的前后一致性
5. **合规性核对**：生成应标偏离表
6. **格式导出**：转换为 Markdown 或 Word 格式

## API 接口

### 1. 文件上传与解析
- **POST** `/api/parse-document`
- 功能：上传并解析招标文件
- 参数：`file` (文件), `file_type` (pdf/word)
- 返回：解析后的招标要求和目录结构

### 2. 生成投标文档
- **POST** `/api/generate-bid`
- 功能：生成投标文档
- 参数：`tender_requirements` (招标要求), `company_material` (企业素材), `mode` (short/long)
- 返回：生成的投标文档内容

### 3. 导出 Word 文档
- **POST** `/api/export-word`
- 功能：将 Markdown 转换为 Word 格式
- 参数：`markdown_content` (Markdown 内容)
- 返回：Word 文件下载链接

## 技术亮点

1. **双轨生成逻辑**：适应不同场景的生成需求
2. **事实清单机制**：确保文档前后数据一致性
3. **合规性检查**：自动生成应标偏离表
4. **异步处理**：支持大文件的高效处理
5. **安全机制**：用户数据 24 小时自动删除

## MVP 验证指标

- ✅ 解析准确度：硬性资质要求提取准确率 > 95%
- ✅ 生成耗时：100 页以内招标文件 < 180 秒
- ✅ 文档可用性：无需大幅改写，仅需补充特定参数

## 后续迭代方向

1. 支持扫描版 PDF 解析（OCR）
2. 增加行业模板库
3. 实现文档协同编辑功能
4. 支持多语言标书生成
5. 增加智能推荐功能

## 许可证

MIT License
