import json
from typing import Dict, Any, Optional
from backend.services.file_parser import file_parser
from backend.services.llm_client import llm_client


class BidGenerator:
    def __init__(self):
        pass
    
    def generate_bid_document(
        self, 
        file_path: Optional[str], 
        file_type: Optional[str], 
        company_material: str, 
        mode: str = "short",
        bid_material_paths: list = None
    ) -> Dict[str, Any]:
        """
        完整的标书生成流程
        
        Args:
            file_path: 招标文件路径（可选）
            file_type: 文件类型（可选）
            company_material: 企业素材
            mode: 生成模式，short 或 long
            bid_material_paths: 投标资料文件路径列表
            
        Returns:
            包含生成结果的字典
        """
        print("\n" + "="*50)
        print("开始生成标书文档")
        print(f"文件路径: {file_path}")
        print(f"文件类型: {file_type}")
        print(f"生成模式: {mode}")
        print(f"投标资料数量: {len(bid_material_paths) if bid_material_paths else 0}")
        
        try:
            # 1. 解析投标资料文件
            print(f"\n1. 开始解析投标资料文件...")
            bid_material_content = ""
            if bid_material_paths:
                for i, bid_file_path in enumerate(bid_material_paths):
                    bid_file_name = bid_file_path.split("/")[-1]
                    bid_file_type = "pdf" if bid_file_name.lower().endswith(".pdf") else "word"
                    print(f"  解析第 {i+1} 个投标资料: {bid_file_name} (类型: {bid_file_type})")
                    
                    # 解析投标资料文件
                    bid_parsed = file_parser.parse_file(bid_file_path, bid_file_type)
                    print(f"  解析完成，内容长度: {len(bid_parsed)}字符")
                    
                    # 添加到投标资料内容
                    bid_material_content += f"\n\n--- 投标资料：{bid_file_name} ---\n\n"
                    bid_material_content += bid_parsed
            
            # 2. 文件解析（主要招标文件）
            print("\n2. 开始解析文件...")
            parsed_content = ""
            structured_data = {}
            
            if file_path and file_type:
                # 如果提供了主要文件，解析它
                parsed_content = file_parser.parse_file(file_path, file_type)
                print(f"主要文件解析完成，内容长度: {len(parsed_content)}字符")
                
                # 提取结构化数据
                print("\n3. 提取结构化数据...")
                structured_data = file_parser.extract_structured_data(parsed_content)
                print(f"结构化数据提取完成")
            else:
                # 如果没有提供主要文件，使用投标资料作为主要内容
                parsed_content = bid_material_content
                print(f"未提供主要文件，使用投标资料作为主要内容，长度: {len(parsed_content)}字符")
            
            # 3. 合并企业素材和投标资料（投标资料优先级高，文本框作为兜底）
            print("\n4. 合并企业素材...")
            # 将投标资料内容作为主要企业素材，文本框内容作为补充
            merged_company_material = f"""
# 投标资料（主要企业素材）
{bid_material_content}

# 补充企业素材（文本框输入）
{company_material if company_material else ''}
            """
            print(f"合并完成，总长度: {len(merged_company_material)}字符")
            
            # 4. 使用LLM解析招标文件，提取招标要求和目录
            print("\n5. 调用LLM解析文件内容...")
            content_to_parse = parsed_content
            
            # 如果没有可解析的文件内容，使用合并后的企业素材
            if not content_to_parse:
                content_to_parse = merged_company_material
                print(f"没有可解析的文件内容，使用企业素材作为解析内容，长度: {len(content_to_parse)}字符")
            
            if not content_to_parse:
                raise Exception("没有可解析的内容，请至少上传一个文件或填写企业素材")
            
            tender_requirements = llm_client.parse_document(content_to_parse)
            print(f"LLM解析完成，响应长度: {len(tender_requirements)}字符")
            print(f"响应前100字符: {tender_requirements[:100]}...")
            
            # 5. 将字符串响应转换为字典，添加错误处理
            print("\n6. 解析LLM返回的JSON格式...")
            try:
                tender_req_dict = json.loads(tender_requirements)
                print("JSON解析成功")
                print(f"  招标要求清单数量: {len(tender_req_dict.get('招标要求清单', []))}")
                print(f"  投标书目录数量: {len(tender_req_dict.get('投标书目录', []))}")
            except json.JSONDecodeError as e:
                # 如果JSON解析失败，记录原始响应并尝试修复
                print(f"LLM返回的JSON格式错误: {e}")
                print(f"原始响应内容: {tender_requirements}")
                
                # 尝试从响应中提取JSON部分
                import re
                json_match = re.search(r'\{.*\}', tender_requirements, re.DOTALL)
                if json_match:
                    print(f"找到可能的JSON部分，长度: {len(json_match.group(0))}字符")
                    try:
                        tender_req_dict = json.loads(json_match.group(0))
                        print("从响应中提取JSON并解析成功")
                    except json.JSONDecodeError as e2:
                        print(f"提取的JSON仍解析失败: {e2}")
                        raise Exception("LLM返回的内容无法解析为有效的JSON格式")
                else:
                    raise Exception("LLM返回的内容不包含有效的JSON格式")
            
            # 6. 生成投标文档
            print("\n7. 调用LLM生成投标文档...")
            bid_content = llm_client.generate_bid_content(
                tender_req_dict,
                merged_company_material,
                mode
            )
            print(f"投标文档生成完成，内容长度: {len(bid_content)}字符")
            print(f"生成内容前100字符: {bid_content[:100]}...")
            
            # 7. 生成事实清单和应标偏离表（在LLM生成时已包含）
            
            print("\n标书生成成功！")
            print("="*50)
            
            return {
                "success": True,
                "message": "标书生成成功",
                "data": {
                    "bid_content": bid_content,
                    "tender_requirements": tender_req_dict,
                    "structured_data": structured_data,
                    "mode": mode,
                    "bid_material_count": len(bid_material_paths) if bid_material_paths else 0
                }
            }
        
        except Exception as e:
            print(f"\n标书生成失败: {e}")
            import traceback
            traceback.print_exc()
            print("="*50)
            return {
                "success": False,
                "message": f"标书生成失败: {str(e)}",
                "data": {}
            }
    
    def generate_bid_from_content(
        self, 
        document_content: str, 
        company_material: str, 
        mode: str = "short"
    ) -> Dict[str, Any]:
        """
        从文本内容生成投标文档
        
        Args:
            document_content: 招标文件内容
            company_material: 企业素材
            mode: 生成模式
            
        Returns:
            生成结果
        """
        try:
            # 1. 使用LLM解析招标文件
            tender_requirements = llm_client.parse_document(document_content)
            tender_req_dict = json.loads(tender_requirements)
            
            # 2. 生成投标文档
            bid_content = llm_client.generate_bid_content(
                tender_req_dict,
                company_material,
                mode
            )
            
            return {
                "success": True,
                "message": "标书生成成功",
                "data": {
                    "bid_content": bid_content,
                    "tender_requirements": tender_req_dict,
                    "mode": mode
                }
            }
        
        except Exception as e:
            return {
                "success": False,
                "message": f"标书生成失败: {str(e)}",
                "data": {}
            }
    
    def validate_material(self, company_material: str) -> Dict[str, Any]:
        """
        验证企业素材的完整性
        
        Args:
            company_material: 企业素材
            
        Returns:
            验证结果
        """
        required_fields = [
            "公司名称",
            "法定代表人",
            "注册资本",
            "成立时间",
            "经营范围",
            "资质证书",
            "过往案例",
            "项目经理信息"
        ]
        
        missing_fields = []
        for field in required_fields:
            if field not in company_material:
                missing_fields.append(field)
        
        return {
            "success": len(missing_fields) == 0,
            "message": f"素材验证完成，缺少{len(missing_fields)}个必填字段",
            "data": {
                "missing_fields": missing_fields,
                "required_fields": required_fields,
                "material_length": len(company_material)
            }
        }
