from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse, FileResponse
import os
import sys
import asyncio
import shutil
import tempfile
from datetime import datetime, timedelta
from typing import List

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.services.bid_generator import BidGenerator
from backend.config import settings

# 创建FastAPI应用
app = FastAPI(
    title=settings.app_name,
    description="基于DeepSeek-V3的智能标书自动生成系统",
    version="1.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 创建投标生成器实例
bid_generator = BidGenerator()

# 创建上传目录
os.makedirs(settings.upload_dir, exist_ok=True)

# API端点
@app.post("/api/generate-bid")
async def generate_bid(
    file: UploadFile = File(None),
    file_type: str = Form(None),
    company_material: str = Form(''),
    mode: str = Form(...),  # short or long
    bid_materials: List[UploadFile] = File(default_factory=list)  # 接受多个文件，默认为空列表
):
    """
    生成投标文档
    
    Args:
        file: 上传的招标文件
        file_type: 文件类型 (pdf/word)
        company_material: 企业素材
        mode: 生成模式 (short/long)
        bid_materials: 投标资料文件列表
        
    Returns:
        生成结果
    """
    try:
        temp_file_path = None
        
        # 验证并保存主要文件（如果提供）
        if file:
            # 使用更可靠的方法处理文件，避免流消耗问题
            with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as temp_file:
                # 读取文件内容并验证大小
                content = await file.read()
                if len(content) > settings.max_file_size_mb * 1024 * 1024:
                    raise HTTPException(status_code=400, detail=f"文件大小不能超过 {settings.max_file_size_mb}MB")
                # 写入文件
                temp_file.write(content)
                temp_file_path = temp_file.name
            
            # 确定文件类型（如果未提供）
            if not file_type:
                file_type = 'pdf' if file.filename.endswith('.pdf') else 'word'
        
        # 保存投标资料文件到临时目录
        bid_material_paths = []
        for bid_file in bid_materials:
            with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(bid_file.filename)[1]) as temp_bid_file:
                # 读取文件内容并验证大小
                bid_content = await bid_file.read()
                if len(bid_content) > settings.max_file_size_mb * 1024 * 1024:
                    # 清理已保存的文件
                    if temp_file_path:
                        os.unlink(temp_file_path)
                    for path in bid_material_paths:
                        os.unlink(path)
                    raise HTTPException(status_code=400, detail=f"文件 {bid_file.filename} 大小不能超过 {settings.max_file_size_mb}MB")
                # 写入文件
                temp_bid_file.write(bid_content)
                bid_material_paths.append(temp_bid_file.name)
        
        print("调用投标生成器...")
        print(f"文件路径: {temp_file_path}")
        print(f"文件类型: {file_type}")
        print(f"企业素材长度: {len(company_material)}字符")
        print(f"生成模式: {mode}")
        print(f"投标资料数量: {len(bid_material_paths)}个")
        
        # 调用投标生成器
        result = bid_generator.generate_bid_document(
            temp_file_path,
            file_type,
            company_material,
            mode,
            bid_material_paths
        )
        
        print(f"投标生成结果: {result}")
        
        # 删除临时文件
        if temp_file_path:
            os.unlink(temp_file_path)
        for path in bid_material_paths:
            os.unlink(path)
        
        if result["success"]:
            return JSONResponse(content=result)
        else:
            raise HTTPException(status_code=500, detail=result["message"])
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成失败: {str(e)}")

@app.post("/api/parse-document")
async def parse_document(
    file: UploadFile = File(...),
    file_type: str = Form(...)
):
    """
    解析招标文件
    
    Args:
        file: 上传的招标文件
        file_type: 文件类型 (pdf/word)
        
    Returns:
        解析结果
    """
    try:
        # 保存文件到临时目录
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as temp_file:
            shutil.copyfileobj(file.file, temp_file)
            temp_file_path = temp_file.name
        
        # 调用文件解析服务
        from backend.services.file_parser import file_parser
        parsed_content = file_parser.parse_file(temp_file_path, file_type)
        structured_data = file_parser.extract_structured_data(parsed_content)
        
        # 删除临时文件
        os.unlink(temp_file_path)
        
        return JSONResponse(content={
            "success": True,
            "message": "文件解析成功",
            "data": {
                "parsed_content": parsed_content,
                "structured_data": structured_data
            }
        })
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"解析失败: {str(e)}")

@app.post("/api/export-word")
async def export_word(
    markdown_content: str = Form(...)
):
    """
    将Markdown转换为Word文件
    
    Args:
        markdown_content: Markdown内容
        
    Returns:
        Word文件下载链接
    """
    try:
        # 使用python-docx将Markdown转换为Word
        from docx import Document
        from docx.shared import Inches
        
        doc = Document()
        
        # 简单的Markdown解析和转换
        lines = markdown_content.split('\n')
        for line in lines:
            if line.startswith('# '):
                doc.add_heading(line[2:], level=1)
            elif line.startswith('## '):
                doc.add_heading(line[3:], level=2)
            elif line.startswith('### '):
                doc.add_heading(line[4:], level=3)
            elif line.startswith('- '):
                # 处理列表
                if not hasattr(doc, '_current_list') or not doc._current_list:
                    doc._current_list = doc.add_paragraph().add_run()
                    doc._current_list.text = line[2:]
                else:
                    doc.add_paragraph(line[2:], style='ListBullet')
            elif line.startswith('|') and '|' in line[1:]:
                # 处理表格
                if '---' not in line:
                    cells = [cell.strip() for cell in line.split('|') if cell.strip()]
                    if not hasattr(doc, '_current_table') or not doc._current_table:
                        doc._current_table = doc.add_table(rows=1, cols=len(cells))
                        for i, cell in enumerate(cells):
                            doc._current_table.cell(0, i).text = cell
                    else:
                        row = doc._current_table.add_row()
                        for i, cell in enumerate(cells):
                            if i < len(row.cells):
                                row.cells[i].text = cell
            else:
                # 处理普通段落
                if line.strip():
                    doc.add_paragraph(line.strip())
        
        # 保存Word文件
        word_file_path = os.path.join(settings.upload_dir, f"投标文件_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx")
        doc.save(word_file_path)
        
        return JSONResponse(content={
            "success": True,
            "message": "Word文件生成成功",
            "data": {
                "download_url": f"/download/{os.path.basename(word_file_path)}"
            }
        })
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"转换失败: {str(e)}")

@app.get("/download/{filename}")
async def download_file(filename: str):
    """
    下载生成的文件
    
    Args:
        filename: 文件名
        
    Returns:
        文件下载响应
    """
    file_path = os.path.join(settings.upload_dir, filename)
    if os.path.exists(file_path):
        return FileResponse(
            path=file_path,
            filename=filename,
            media_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        )
    else:
        raise HTTPException(status_code=404, detail="文件不存在")

# 定时清理过期文件
@app.on_event("startup")
async def startup_event():
    """
    启动时清理过期文件
    """
    import asyncio
    asyncio.create_task(cleanup_expired_files())

async def cleanup_expired_files():
    """
    清理过期文件
    """
    while True:
        now = datetime.now()
        for filename in os.listdir(settings.upload_dir):
            file_path = os.path.join(settings.upload_dir, filename)
            if os.path.isfile(file_path):
                file_mtime = datetime.fromtimestamp(os.path.getmtime(file_path))
                if (now - file_mtime).total_seconds() > settings.file_retention_hours * 3600:
                    os.unlink(file_path)
        await asyncio.sleep(3600)  # 每小时清理一次

# 健康检查
@app.get("/health")
async def health_check():
    return {"status": "healthy", "app": settings.app_name}

# 挂载前端静态文件（必须放在API端点之后，否则会覆盖API路由）
frontend_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend")
app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
