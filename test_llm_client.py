import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from backend.services.llm_client import llm_client

print("测试LLM客户端...")

try:
    # 测试简单的生成响应
    messages = [
        {"role": "system", "content": "你是一个测试助手，只返回简单的响应。"},
        {"role": "user", "content": "请返回'LLM客户端测试成功'"}
    ]
    
    print("\n1. 测试generate_response方法...")
    response = llm_client.generate_response(messages)
    print(f"响应: {response}")
    
    # 测试文档解析
    print("\n2. 测试parse_document方法...")
    test_document = """
# 测试招标文件

## 第一章 招标邀请

### 1.1 项目概述
本项目为测试项目，需要供应商具备相关资质。

### 1.2 资质要求
1. 供应商需具备营业执照
2. 供应商需具备相关行业经验

## 第二章 招标要求

### 2.1 技术要求
1. 系统需支持高并发
2. 系统需具备良好的扩展性

### 2.2 商务要求
1. 报价需包含所有费用
2. 交货期不超过30天
    """
    
    parsed_result = llm_client.parse_document(test_document)
    print(f"解析结果长度: {len(parsed_result)}字符")
    print(f"解析结果前200字符: {parsed_result[:200]}...")
    
    # 测试投标内容生成
    print("\n3. 测试generate_bid_content方法...")
    tender_requirements = {
        "招标要求清单": [
            {
                "序号": "1",
                "需求条款": "供应商需具备营业执照",
                "评分标准": "具备营业执照得5分",
                "响应要求": "提供营业执照扫描件"
            },
            {
                "序号": "2",
                "需求条款": "系统需支持高并发",
                "评分标准": "支持1000并发得10分",
                "响应要求": "提供性能测试报告"
            }
        ],
        "投标书目录": [
            {
                "层级": "1",
                "标题": "第一章 投标函"
            },
            {
                "层级": "1",
                "标题": "第二章 商务响应"
            }
        ]
    }
    
    company_material = """
公司名称：测试科技有限公司
成立时间：2010年
注册资本：1000万元
经营范围：软件开发、技术服务
资质证书：营业执照、ISO9001认证
过往案例：项目1、项目2
    """
    
    bid_content = llm_client.generate_bid_content(tender_requirements, company_material, "short")
    print(f"投标内容生成成功，长度: {len(bid_content)}字符")
    print(f"投标内容前200字符: {bid_content[:200]}...")
    
    print("\nLLM客户端测试成功！")
    
except Exception as e:
    print(f"\nLLM客户端测试失败: {e}")
    import traceback
    traceback.print_exc()
