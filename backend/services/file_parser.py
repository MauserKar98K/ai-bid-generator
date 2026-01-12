import os
import tempfile
from typing import Dict, Any, Optional
from PyPDF2 import PdfReader
from docx import Document
import marker


class FileParser:
    def __init__(self):
        pass
    
    def parse_pdf(self, file_path: str) -> str:
        """
        解析PDF文件，提取文本内容
        
        Args:
            file_path: PDF文件路径
            
        Returns:
            提取的文本内容
        """
        print(f"开始解析PDF文件: {file_path}")
        # 直接使用PyPDF2进行文本提取，避免marker库可能的问题
        with open(file_path, 'rb') as f:
            reader = PdfReader(f)
            text = ""
            page_count = len(reader.pages)
            print(f"PDF文件共有 {page_count} 页")
            for i, page in enumerate(reader.pages):
                page_text = page.extract_text() or ""
                text += page_text
                print(f"第 {i+1} 页提取到 {len(page_text)} 字符")
        print(f"PDF提取完成，总长度: {len(text)}字符")
        return text
    
    def parse_word(self, file_path: str) -> str:
        """
        解析Word文档，提取文本内容
        
        Args:
            file_path: Word文件路径
            
        Returns:
            提取的文本内容
        """
        doc = Document(file_path)
        content = []
        
        for paragraph in doc.paragraphs:
            # 处理标题层级
            if paragraph.style.name.startswith('Heading'):
                level = int(paragraph.style.name[-1])
                content.append(f"{'#' * level} {paragraph.text}")
            else:
                content.append(paragraph.text)
        
        # 处理表格
        for table in doc.tables:
            table_content = ["| " + " | ".join([cell.text.strip() for cell in row.cells]) + " |" for row in table.rows]
            header = table_content[0]
            separator = "| " + " | ".join(["---"] * len(table.rows[0].cells)) + " |"
            body = table_content[1:]
            table_markdown = [header, separator] + body
            content.extend(table_markdown)
        
        return "\n".join(content)
    
    def parse_file(self, file_path: str, file_type: str) -> str:
        """
        根据文件类型选择合适的解析方法
        
        Args:
            file_path: 文件路径
            file_type: 文件类型，pdf或word
            
        Returns:
            提取的文本内容
        """
        if file_type.lower() == "pdf":
            return self.parse_pdf(file_path)
        elif file_type.lower() == "word" or file_type.lower() == "docx":
            return self.parse_word(file_path)
        else:
            raise ValueError(f"不支持的文件类型: {file_type}")
    
    def extract_structured_data(self, file_content: str) -> Dict[str, Any]:
        """
        从文件内容中提取结构化数据
        
        Args:
            file_content: 提取的文件内容
            
        Returns:
            包含结构化数据的字典
        """
        # 这里可以添加更多结构化数据提取逻辑
        # 例如：提取关键日期、金额、资质要求等
        
        return {
            "原始内容": file_content,
            "字符数": len(file_content),
            "行数": len(file_content.splitlines()),
            # 可以添加更多提取的结构化数据
        }
    
    def validate_file(self, file_path: str, file_type: str) -> Dict[str, Any]:
        """
        验证文件的有效性
        
        Args:
            file_path: 文件路径
            file_type: 文件类型
            
        Returns:
            验证结果
        """
        try:
            if not os.path.exists(file_path):
                return {"valid": False, "message": "文件不存在"}
            
            if file_type.lower() == "pdf":
                with open(file_path, 'rb') as f:
                    PdfReader(f)
            elif file_type.lower() == "word" or file_type.lower() == "docx":
                Document(file_path)
            else:
                return {"valid": False, "message": "不支持的文件类型"}
            
            return {"valid": True, "message": "文件验证通过"}
        
        except Exception as e:
            return {"valid": False, "message": f"文件验证失败: {str(e)}"}


# 创建全局文件解析器实例
file_parser = FileParser()
