// DOM元素获取
const fileInput = document.getElementById('fileInput');
const browseBtn = document.getElementById('browseBtn');
const fileDropZone = document.getElementById('fileDropZone');
const fileInfo = document.getElementById('fileInfo');
const fileName = document.getElementById('fileName');
const removeFile = document.getElementById('removeFile');
const companyMaterial = document.getElementById('companyMaterial');
const generateBtn = document.getElementById('generateBtn');
const generateBtnText = document.getElementById('generateBtnText');
const loadingSpinner = document.getElementById('loadingSpinner');
const progressBar = document.getElementById('progressBar');
const progressFill = document.getElementById('progressFill');
const progressPercent = document.getElementById('progressPercent');
const resultSection = document.getElementById('resultSection');
const resultMarkdown = document.getElementById('resultMarkdown');
const downloadMdBtn = document.getElementById('downloadMdBtn');
const downloadWordBtn = document.getElementById('downloadWordBtn');

// 投标资料元素
const bidMaterialInput = document.getElementById('bidMaterialInput');
const browseBidMaterialBtn = document.getElementById('browseBidMaterialBtn');
const bidMaterialDropZone = document.getElementById('bidMaterialDropZone');
const bidMaterialInfo = document.getElementById('bidMaterialInfo');
const bidMaterialList = document.getElementById('bidMaterialList');
const clearBidMaterials = document.getElementById('clearBidMaterials');

// 全局变量
let uploadedFile = null;
let generatedContent = '';
let bidMaterials = [];

// 初始化
function init() {
    setupFileUpload();
    setupEventListeners();
}

// 设置文件上传功能
function setupFileUpload() {
    // 浏览按钮点击事件
    browseBtn.addEventListener('click', () => {
        fileInput.click();
    });

    // 文件选择事件
    fileInput.addEventListener('change', (e) => {
        handleFileSelect(e.target.files[0]);
    });

    // 拖拽事件
    fileDropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        fileDropZone.classList.add('dragover');
    });

    fileDropZone.addEventListener('dragleave', () => {
        fileDropZone.classList.remove('dragover');
    });

    fileDropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        fileDropZone.classList.remove('dragover');
        handleFileSelect(e.dataTransfer.files[0]);
    });

    // 点击上传区域也可以选择文件
        fileDropZone.addEventListener('click', (e) => {
            // 防止点击内部按钮时触发两次文件选择
            if (e.target === fileDropZone || e.target === fileDropZone.firstElementChild) {
                fileInput.click();
            }
        });

    // 移除文件
    removeFile.addEventListener('click', () => {
        removeSelectedFile();
    });
}

// 设置其他事件监听器// 设置事件监听器
function setupEventListeners() {
    // 生成按钮点击事件
    generateBtn.addEventListener('click', handleGenerate);

    // 下载按钮事件
    downloadMdBtn.addEventListener('click', downloadMarkdown);
    downloadWordBtn.addEventListener('click', downloadWord);
    
    // 投标资料上传事件
    setupBidMaterialUpload();
}

// 设置投标资料上传功能
function setupBidMaterialUpload() {
    // 浏览按钮点击事件
    browseBidMaterialBtn.addEventListener('click', () => {
        bidMaterialInput.click();
    });

    // 文件选择事件
    bidMaterialInput.addEventListener('change', (e) => {
        handleBidMaterialSelect(e.target.files);
    });

    // 拖拽事件
    bidMaterialDropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        bidMaterialDropZone.classList.add('dragover');
    });

    bidMaterialDropZone.addEventListener('dragleave', () => {
        bidMaterialDropZone.classList.remove('dragover');
    });

    bidMaterialDropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        bidMaterialDropZone.classList.remove('dragover');
        handleBidMaterialSelect(e.dataTransfer.files);
    });

    // 点击上传区域也可以选择文件
        bidMaterialDropZone.addEventListener('click', (e) => {
            // 防止点击内部按钮时触发两次文件选择
            if (e.target === bidMaterialDropZone || e.target === bidMaterialDropZone.firstElementChild) {
                bidMaterialInput.click();
            }
        });

    // 清空文件按钮
    clearBidMaterials.addEventListener('click', () => {
        clearAllBidMaterials();
    });
}

// 处理投标资料选择
function handleBidMaterialSelect(files) {
    for (let i = 0; i < files.length; i++) {
        const file = files[i];
        addBidMaterial(file);
    }
    updateBidMaterialList();
}

// 添加单个投标资料
function addBidMaterial(file) {
    // 验证文件类型
    const validTypes = ['application/pdf', 'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'];
    const validExtensions = ['.pdf', '.doc', '.docx'];
    const fileExtension = file.name.toLowerCase().substring(file.name.lastIndexOf('.'));

    if (!validTypes.includes(file.type) && !validExtensions.includes(fileExtension)) {
        alert('不支持的文件类型，请上传 PDF 或 Word 文档');
        return;
    }

    // 验证文件大小（50MB）
    const maxSize = 50 * 1024 * 1024;
    if (file.size > maxSize) {
        alert('文件大小不能超过 50MB');
        return;
    }
    
    bidMaterials.push(file);
}

// 更新投标资料列表
function updateBidMaterialList() {
    if (bidMaterials.length === 0) {
        bidMaterialInfo.style.display = 'none';
        return;
    }
    
    bidMaterialInfo.style.display = 'block';
    bidMaterialList.innerHTML = '';
    
    bidMaterials.forEach((file, index) => {
        const fileItem = document.createElement('div');
        fileItem.className = 'file-item';
        fileItem.innerHTML = `
            <span class="file-item-name">${file.name}</span>
            <span class="file-item-size">${formatFileSize(file.size)}</span>
            <button class="file-item-remove" onclick="removeBidMaterial(${index})">×</button>
        `;
        bidMaterialList.appendChild(fileItem);
    });
}

// 移除单个投标资料
function removeBidMaterial(index) {
    bidMaterials.splice(index, 1);
    updateBidMaterialList();
}

// 清空所有投标资料
function clearAllBidMaterials() {
    bidMaterials = [];
    updateBidMaterialList();
}

// 格式化文件大小
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

// 处理文件选择
function handleFileSelect(file) {
    if (!file) return;

    // 验证文件类型
    const validTypes = ['application/pdf', 'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'];
    const validExtensions = ['.pdf', '.doc', '.docx'];
    const fileExtension = file.name.toLowerCase().substring(file.name.lastIndexOf('.'));

    if (!validTypes.includes(file.type) && !validExtensions.includes(fileExtension)) {
        alert('不支持的文件类型，请上传 PDF 或 Word 文档');
        return;
    }

    // 验证文件大小（50MB）
    const maxSize = 50 * 1024 * 1024;
    if (file.size > maxSize) {
        alert('文件大小不能超过 50MB');
        return;
    }

    uploadedFile = file;
    fileName.textContent = file.name;
    fileDropZone.style.display = 'none';
    fileInfo.style.display = 'flex';
}

// 移除选中的文件
function removeSelectedFile() {
    uploadedFile = null;
    fileInput.value = '';
    fileDropZone.style.display = 'flex';
    fileInfo.style.display = 'none';
}

// 处理生成请求
async function handleGenerate() {
    // 表单验证
        if (!uploadedFile && bidMaterials.length === 0 && !companyMaterial.value.trim()) {
            alert('请至少上传一个文件或填写企业素材');
            return;
        }

    // 获取生成模式
    const mode = document.querySelector('input[name="mode"]:checked').value;

    // 显示加载状态
    showLoadingState();

    try {
        // 模拟进度更新
        simulateProgress();

        // 创建FormData
        const formData = new FormData();
        // 确保company_material总是一个字符串，即使为空
        const materialValue = companyMaterial.value || '';
        formData.append('company_material', materialValue.trim());
        formData.append('mode', mode);
        
        // 仅当上传了主要文件时添加file和file_type字段
        if (uploadedFile) {
            formData.append('file', uploadedFile);
            formData.append('file_type', uploadedFile.name.endsWith('.pdf') ? 'pdf' : 'word');
        }
        
        // 添加投标资料文件
        bidMaterials.forEach((bidFile, index) => {
            formData.append('bid_materials', bidFile);
        });

        // 调用真实的后端API
        console.log('开始发送请求到 /api/generate-bid');
        console.log('FormData内容:', [...formData.entries()].map(([key, value]) => {
            if (value instanceof File) {
                return [key, `${value.name} (${value.size} bytes)`];
            }
            return [key, value];
        }));
        
        // 使用环境变量或默认值配置API URL
        const apiUrl = window.API_URL || 'http://127.0.0.1:8000';
        const response = await fetch(`${apiUrl}/api/generate-bid`, {
            method: 'POST',
            body: formData
        });
        
        console.log('收到响应:', response);

        // 处理响应
        if (!response.ok) {
            const errorText = await response.text();
            console.error('生成失败，响应状态:', response.status, errorText);
            alert(`生成失败: 服务器返回错误 ${response.status}: ${errorText}`);
            return;
        }
        
        const result = await response.json();
        if (result.success) {
            displayResult(result.data.bid_content);
        } else {
            console.error('生成失败:', result);
            // 确保正确显示错误信息
            const errorMessage = result.detail || result.message || JSON.stringify(result) || '未知错误';
            alert(`生成失败: ${errorMessage}`);
        }
    } catch (error) {
        console.error('生成失败:', error);
        const errorMsg = error.message || error.toString();
        alert(`生成失败: ${errorMsg}`);
    } finally {
        hideLoadingState();
    }
}

// 生成模拟标书内容
function generateMockBidContent(mode) {
    if (mode === 'short') {
        return `# 投标响应表

| 需求条款 | 响应内容 |
|---------|---------|
| 投标人需具备相关行业资质 | [⚠️警告：素材缺失，请在此处补充真实响应内容] |
| 项目经验要求 | 近3年完成了10个类似项目，具备丰富的项目实施经验 |
| 技术方案要求 | 采用先进的技术架构，确保系统稳定性和安全性 |
| 售后服务承诺 | 提供7×24小时技术支持，响应时间不超过2小时 |

## 应标偏离表

| 序号 | 需求条款 | 偏离情况 | 说明 |
|------|---------|---------|------|
| 1 | 投标人需具备相关行业资质 | 偏离 | 素材中未提供相关资质信息 |
| 2 | 项目经验要求 | 无偏离 | 完全满足要求 |
| 3 | 技术方案要求 | 无偏离 | 完全满足要求 |
| 4 | 售后服务承诺 | 无偏离 | 完全满足要求 |`;
    } else {
        return `# 投标书

## 第一章 投标函

### 需求理解
本次招标项目要求投标人具备相关行业资质和丰富的项目经验，同时需要提供完整的技术方案和优质的售后服务。

### 响应方案
我公司完全理解招标要求，将严格按照招标文件的要求提供高质量的产品和服务。

### 优势总结
我公司具备多年行业经验，拥有专业的技术团队和完善的售后服务体系。

## 第二章 商务响应

### 需求理解
招标方对投标人的资质、项目经验、商务条款等方面提出了明确要求。

### 响应方案
1. **资质要求**：[⚠️警告：素材缺失，请在此处补充真实响应内容]
2. **项目经验**：近3年完成了10个类似项目，具备丰富的项目实施经验
3. **商务条款**：完全接受招标文件中的商务条款

### 优势总结
我公司在商务方面完全满足招标要求，具备良好的信誉和财务状况。

## 第三章 技术方案

### 需求理解
招标项目对技术架构、系统性能、安全性等方面提出了具体要求。

### 响应方案
采用先进的技术架构，确保系统具备高性能、高可用性和高安全性。主要包括：
- 分布式架构设计
- 多层安全防护机制
- 完善的监控和运维体系

### 优势总结
我公司的技术方案完全满足招标要求，具备先进性和可行性。

## 第四章 售后服务

### 需求理解
招标方要求提供7×24小时技术支持和快速响应服务。

### 响应方案
我公司将提供：
- 7×24小时技术支持热线
- 2小时内响应，4小时内到达现场
- 定期维护和升级服务

### 优势总结
我公司拥有专业的售后服务团队，能够确保项目的长期稳定运行。

## 事实清单

| 项目 | 内容 |
|------|------|
| 公司名称 | XX科技有限公司 |
| 法定代表人 | XXX |
| 注册资本 | 1000万元 |
| 成立时间 | 2010年 |
| 项目经理 | XXX |
| 联系电话 | 138XXXX8888 |

## 应标偏离表

| 序号 | 需求条款 | 偏离情况 | 说明 |
|------|---------|---------|------|
| 1 | 投标人需具备相关行业资质 | 偏离 | 素材中未提供相关资质信息 |
| 2 | 项目经验要求 | 无偏离 | 完全满足要求 |
| 3 | 技术方案要求 | 无偏离 | 完全满足要求 |
| 4 | 售后服务承诺 | 无偏离 | 完全满足要求 |`;
    }
}

// 显示加载状态
function showLoadingState() {
    generateBtn.disabled = true;
    generateBtnText.textContent = '生成中...';
    loadingSpinner.style.display = 'inline-block';
    progressBar.style.display = 'block';
    resultSection.style.display = 'none';
}

// 隐藏加载状态
function hideLoadingState() {
    generateBtn.disabled = false;
    generateBtnText.textContent = '开始生成标书';
    loadingSpinner.style.display = 'none';
    progressBar.style.display = 'none';
    progressFill.style.width = '0%';
    progressPercent.textContent = '0%';
}

// 模拟进度更新
function simulateProgress() {
    let progress = 0;
    const interval = setInterval(() => {
        progress += Math.random() * 20;
        if (progress >= 90) {
            progress = 90;
            clearInterval(interval);
        }
        updateProgress(progress);
    }, 300);

    // 最后在生成完成时设置为100%
    setTimeout(() => {
        updateProgress(100);
    }, 3000);
}

// 更新进度
function updateProgress(percent) {
    progressFill.style.width = `${percent}%`;
    progressPercent.textContent = `${Math.round(percent)}%`;
}

// 显示结果
function displayResult(content) {
    generatedContent = content;
    resultMarkdown.innerHTML = convertMarkdownToHtml(content);
    resultSection.style.display = 'block';
    window.scrollTo({ top: resultSection.offsetTop - 20, behavior: 'smooth' });
}

// 简单的Markdown转HTML
function convertMarkdownToHtml(markdown) {
    // 标题
    markdown = markdown.replace(/^# (.*$)/gm, '<h1>$1</h1>');
    markdown = markdown.replace(/^## (.*$)/gm, '<h2>$1</h2>');
    markdown = markdown.replace(/^### (.*$)/gm, '<h3>$1</h3>');
    
    // 段落
    markdown = markdown.replace(/^(?!<h|\|)(.*$)/gm, '<p>$1</p>');
    
    // 列表
    markdown = markdown.replace(/^- (.*$)/gm, '<li>$1</li>');
    markdown = markdown.replace(/(<li>.*<\/li>)/g, '<ul>$1</ul>');
    
    // 表格
    markdown = markdown.replace(/\|(.*?)\|/g, '<td>$1</td>');
    markdown = markdown.replace(/(<td>.*?<\/td>)/g, '<tr>$1</tr>');
    markdown = markdown.replace(/(<tr>.*?<\/tr>)/g, '<table>$1</table>');
    
    // 加粗
    markdown = markdown.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    
    // 链接
    markdown = markdown.replace(/\[(.*?)\]\((.*?)\)/g, '<a href="$2" target="_blank">$1</a>');
    
    return markdown;
}

// 下载Markdown文件
function downloadMarkdown() {
    if (!generatedContent) return;
    
    const blob = new Blob([generatedContent], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = '投标文件.md';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
}

// 下载Word文件
async function downloadWord() {
    if (!generatedContent) return;
    
    try {
        // 显示加载状态
        const originalText = downloadWordBtn.textContent;
        downloadWordBtn.disabled = true;
        downloadWordBtn.textContent = '转换中...';
        
        // 调用后端API将Markdown转换为Word
        const apiUrl = window.API_URL || 'http://127.0.0.1:8000';
        const response = await fetch(`${apiUrl}/api/export-word`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded'
            },
            body: new URLSearchParams({
                markdown_content: generatedContent
            })
        });
        
        if (!response.ok) {
            throw new Error('Word转换失败');
        }
        
        // 处理响应
        const result = await response.json();
        if (result.success) {
            // 创建下载链接，使用完整URL
            const apiUrl = window.API_URL || 'http://127.0.0.1:8000';
            const a = document.createElement('a');
            a.href = apiUrl + result.data.download_url;
            a.download = '投标文件.docx';
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
        } else {
            alert(result.message);
        }
        
    } catch (error) {
        console.error('Word下载失败:', error);
        alert('Word转换失败，请稍后重试');
    } finally {
        // 恢复按钮状态
        downloadWordBtn.disabled = false;
        downloadWordBtn.textContent = '下载 Word';
    }
}

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', init);
