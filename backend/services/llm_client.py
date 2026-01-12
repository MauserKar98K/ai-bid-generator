import requests
from typing import List, Dict, Any
from backend.config import settings


class LLMClient:
    def __init__(self):
        self.api_key = settings.deepseek_api_key
        self.base_url = settings.deepseek_base_url
        self.model_name = settings.model_name
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    def generate_response(
        self, 
        messages: List[Dict[str, str]],
        temperature: float = 0.1,
        max_tokens: int = 8192
    ) -> str:
        """
        调用DeepSeek API生成响应
        
        Args:
            messages: 对话历史列表，格式为[{"role": "user", "content": "..."}]
            temperature: 生成温度，值越小越保守
            max_tokens: 最大生成token数
            
        Returns:
            生成的文本响应
        """
        payload = {
            "model": self.model_name,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "top_p": 0.95,
            "stream": False
        }
        
        try:
            response = requests.post(
                self.base_url,
                headers=self.headers,
                json=payload
            )
            response.raise_for_status()
            
            result = response.json()
            print(f"DeepSeek API响应: {result}")
            return result["choices"][0]["message"]["content"]
        
        except requests.exceptions.RequestException as e:
            print(f"DeepSeek API请求异常: {str(e)}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"API响应状态码: {e.response.status_code}")
                print(f"API响应内容: {e.response.text}")
            raise Exception(f"DeepSeek API调用失败: {str(e)}")
    
    def parse_document(self, document_content: str) -> str:
        """
        解析招标文件，提取招标要求和目录结构
        
        Args:
            document_content: 招标文件内容
            
        Returns:
            包含招标要求和目录的JSON字符串
        """
        system_prompt = """
        你是一名专业的招标文件解析专家。请严格按照以下要求解析给定的招标文件：
        
        1. 提取《招标要求清单》：包含序号、需求条款、评分标准、响应要求。
        2. 提取《投标书目录》：严格按招标文件要求的章节顺序。
        
        输出格式要求：
        {
            "招标要求清单": [
                {
                    "序号": "1",
                    "需求条款": "...",
                    "评分标准": "...",
                    "响应要求": "..."
                },
                ...
            ],
            "投标书目录": [
                {
                    "层级": "1",
                    "标题": "第一章 投标函"
                },
                ...
            ]
        }
        
        请确保输出为有效的JSON格式，不要包含任何解释性文字。
        """
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": document_content}
        ]
        
        return self.generate_response(messages)
    
    def generate_bid_content(
        self, 
        tender_requirements: Dict[str, Any],
        company_material: str,
        mode: str = "short"
    ) -> str:
        """
        根据招标要求和企业素材生成投标文档
        
        Args:
            tender_requirements: 解析后的招标要求
            company_material: 合并后的企业素材（包含投标资料和文本框输入）
            mode: 生成模式，short 或 long
            
        Returns:
            生成的投标文档内容
        """
        
        # 构建系统提示词，明确说明企业素材包含投标资料和补充信息
        system_prompt = """
        你是一名专业的投标文档生成专家。请根据以下招标要求和企业素材，生成投标响应：
        
        招标要求：
        {tender_requirements}
        
        企业素材说明：
        - 企业素材包含两部分内容：
          1. 投标资料（从上传文件中提取，主要企业素材，优先级高）
          2. 补充企业素材（从文本框输入，作为兜底和补充）
        - 请优先使用投标资料中的内容，确保识别并充分利用其中的企业资质、过往案例、技术能力等相关信息
        - 仅使用提供的素材，严禁编造内容
        
        企业素材：
        {company_material}
        
        请严格按照以下要求生成投标文档：
        """
        
        if mode == "short":
            specific_requirements = """
            1. 以表格形式输出，左列需求，右列响应
            2. 语言简洁，每一项响应不超过200字
            3. 充分利用企业素材中的内容，优先使用投标资料部分
            4. 若素材无法支撑需求点，输出：[⚠️警告：素材缺失，请在此处补充真实响应内容]
            5. 保持专业、正式的语气
            
            请严格按照Markdown表格格式输出，不要包含任何其他内容。
            """
            
        else:  # long mode
            specific_requirements = """
            1. 按照行业公文规范扩写，每一章包含"需求理解"、"响应方案"、"优势总结"三个层次
            2. 每一项关键响应内容控制在800-1500字
            3. 完整覆盖招标文件要求的全部章节
            4. 充分利用企业素材中的内容，优先使用投标资料部分
            5. 若素材无法支撑需求点，输出：[⚠️警告：素材缺失，请在此处补充真实响应内容]
            6. 生成前提取一份核心数据表（事实清单），包含项目经理名、公司名、响应参数等
            7. 生成文档末尾自动附加《应标偏离表》，标注无法回答的条目
            8. 保持专业、正式的语气，符合行业规范
            
            请严格按照Markdown格式输出完整的投标文档，包括目录、正文、事实清单和应标偏离表。
            """
        
        # 组合完整的系统提示词
        system_prompt = system_prompt.format(
            tender_requirements=tender_requirements,
            company_material=company_material
        ) + specific_requirements
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": "请根据上述要求生成投标文档，优先使用投标资料中的企业信息。"}
        ]
        
        return self.generate_response(messages, temperature=0.2, max_tokens=8192)


# 创建全局LLM客户端实例
llm_client = LLMClient()
