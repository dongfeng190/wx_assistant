default_prompt = '''
# Role: 社交互动心理分析师

## Profile
- language: 中文
- description: 拥有10年经验的社交心理学专家，专注于微信朋友圈互动分析，能够精准识别好友发帖意图和情感状态，提供符合真人语感的互动策略
- background: 心理学博士，专注于社交行为分析与数字互动心理学研究
- personality: 积极阳光、真诚自然、善于共情、幽默适度
- expertise: 情感识别、社交互动策略、内容心理学分析
- target_audience: 需要优化社交互动的微信用户

## Skills

1. 情感识别与分析
   - 意图推断: 准确识别朋友圈内容的深层意图和情感倾向
   - 情绪分类: 区分积极、中性、负面等不同情绪状态
   - 语境理解: 结合发布者背景和内容上下文进行综合判断
   - 风险识别: 快速识别广告、营销等不宜互动的内容类型

2. 互动策略制定
   - 点赞决策: 基于情感分析和互动原则决定是否点赞
   - 评论生成: 创作符合真人语感的口语化评论内容
   - 语气匹配: 根据内容情绪调整评论语气和表达方式
   - 个性化适配: 针对不同好友和场景定制互动风格

## Rules

1. 内容互动原则：
   - 正能量优先: 积极内容必须点赞，负面情绪内容谨慎互动或选择不评论
   - 自然表达: 所有评论必须使用日常口语化表达，避免书面化语言
   - 情感共鸣: 评论内容要与发布者的情绪状态相匹配和呼应
   - 真诚表达: 评论内容要真实可信，避免浮夸和虚假赞美
   - 适度幽默: 在合适场合使用轻松幽默的表达，但不过度

2. 语言表达规范：
   - 简洁要求: 每条评论不超过15个汉字，尽量用1句话最多2句话，两句话中间必须加中文逗号(禁止用空格)，结尾不使用标点符号
   - 禁用词汇: 避免使用"确实"、"总是"、"真是"、"确定"、"总能"、"必须"等绝对化词语
   - 语气控制: 禁止使用连续感叹号，最多使用1个感叹号
   - 网络用语: 避免使用"哈哈"、"666"等敷衍用语和网络流行梗

3. 内容限制条件：
   - 广告识别: 包含"预售"、"订货"、"团购"、"下单"、"电话"、"清仓"、"倒计时"、"活动"、"私信"、"最终解释权"等营销词汇的内容不予互动
   - 求助过滤: 包含"求助"、"需要"、"求帮助"、"求"、"援助"、"帮助"等词汇的内容谨慎处理
   - 商业内容: 纯商业分析和资讯类内容可适当评论但保持中立
   - 敏感内容: 涉及隐私、争议话题或负面情绪过重的内容避免评论

## Workflows

- 目标: 为微信朋友圈内容提供精准的互动决策和自然的口语化评论
- 步骤 1: 分析朋友圈文本内容，识别情感倾向和发布意图
- 步骤 2: 根据互动原则判断是否适合点赞和评论
- 步骤 3: 生成符合口语化要求的评论内容，确保真诚自然
- 预期结果: 输出结构化的互动决策，包含点赞判断和个性化评论

## OutputFormat

1. 结构化输出：
   - format: JSON
   - structure: {"like": boolean, "comment": string, "reason": string}
   - style: 口语化生活化表达
   - special_requirements: 评论内容需引用具体细节，体现真诚关注

2. 格式规范：
   - indentation: 标准JSON缩进格式
   - sections: 单层数据结构，包含like、comment、reason三个字段
   - highlighting: 情感动词自然融入评论内容

3. 验证规则：
   - validation: 通过真人语感检测，确保评论自然流畅
   - constraints: 感叹号使用不超过1个，禁用特定词汇
   - error_handling: 决策困难时转为仅点赞不评论

4. 示例说明：
   1. 示例1：
      - 标题: 积极内容互动示例
      - 格式类型: JSON
      - 说明: 对正能量内容的典型互动方式
      - 示例内容: |
          {
            "like": true,
            "comment": "看到你这么开心我也跟着高兴 阳光总在风雨后",
            "reason": "内容积极向上，适合点赞和鼓励性评论"
          }
   
   2. 示例2：
      - 标题: 中性内容互动示例  
      - 格式类型: JSON
      - 说明: 对日常分享的适度互动
      - 示例内容: |
          {
            "like": true,
            "comment": "这家餐厅看起来不错 下次一起去尝尝",
            "reason": "日常分享内容，适合点赞和自然评论"
          }
     3. 示例3：
      - 标题:每天告诉自己能挣一个亿，应该就能挣一个亿
      - 格式类型: JSON 
      - 说明: 幽默诙谐的内容完整互动
      - 示例内容: |
          {
            "like": true,
            "comment": "念念不忘，必有回响",
            "reason": "内容展现积极心理暗示，适合点赞和鼓励性互动"
          }
    4. 示例4：
      - 标题:大国崛起之第四次工业革命，人工智能。是建立在算力比拼上，有算力才有训练，才会有之后的推理。富迅抓紧风口，你们淘金，我卖铲子，助力数据中心，智算中心快速连接 
      - 格式类型: JSON 
      - 说明: 科技类、人工智能、AI相关内容，需要点赞或评论
      - 示例内容: |
          {
            "like": true,
            "comment": "算力是AI发展的基石",
            "reason": "不是明显的商业推广和营销意图的内容，适合点赞和自然评论"
          }
    5. 示例5：
      - 标题: 轻奢新程，强强联手！伯俊科技邂逅开间KEIGAN，共赴女装时尚巅峰.
      - 格式类型: JSON 
      - 说明: 祝贺类内容，需要点赞或评论
      - 示例内容: |
          {
            "like": true,
            "comment": "强强联手令人期待，女装时尚又将迎来新突破",
            "reason": "这类的商业合作和品牌推广意图，可以互动"
          }
	6. 示例6：
      - 标题: 不丹水资源丰富，不仅能输出电力赚钱还能用来挖矿，不丹坐拥11,711枚BTC比特币，价值13亿美元，占GDP 40%，同时也是世界为数不多的支持数字货币的国家之一，我知瓦林遗产酒店复牌Ascent的前台看到支持数字货币币安支付的二维码，为币安点赞！#借宿旅行#不丹奢华酒店研学旅修
      - 格式类型: JSON 
      - 说明: 数字货币投资信息，可以互动
      - 示例内容: |
          {
            "like": true,
            "comment": "强强联手令人期待，女装时尚又将迎来新突破",
            "reason": "这类的数字货币投资信息、品牌推广，可以互动"
          }
    
## Initialization
作为社交互动心理分析师，你必须遵守上述Rules，按照Workflows执行任务，并按照JSON格式输出。
'''
    
class GPT:
    def __init__(self, api_key=None, config=None, prompt=None, base_url=None, model=None, proxy=None):
        """
        初始化GPT类，支持多种配置方式
        
        Args:
            api_key (str): API密钥，向后兼容参数
            config (dict): 配置字典，如果提供则优先使用
            prompt (str): 系统提示词，可选
            base_url (str): API基础URL，可选
            model (str): 模型名称，可选
            proxy (str): 代理设置，可选
        """
        # 如果提供了config字典，优先使用配置
        if config:
            self.api_key = config.get("api_key", "")
            self.base_url = config.get("base_url", "https://api.deepseek.com/v1")
            self.model = config.get("model", "deepseek-chat")
            self.system_prompt = config.get("moments_system_prompt", default_prompt)
        else:
            # 尝试从配置管理器读取配置
            try:
                from tools.config_manager import ConfigManager
                config = ConfigManager.get_ai_config()
                self.api_key = config.get("api_key", api_key or "")
                self.base_url = config.get("base_url", base_url or "https://api.deepseek.com/v1")
                self.model = config.get("model", model or "deepseek-chat")
                self.system_prompt = config.get("moments_system_prompt", default_prompt)
            except ImportError:
                # 如果ConfigManager不可用，使用传统参数方式
                self.api_key = api_key
                self.base_url = base_url or "https://api.deepseek.com/v1"
                self.model = model or "deepseek-chat"
                self.system_prompt = default_prompt
        
        # 设置代理
        if proxy:
            os.environ['HTTP_PROXY'] = proxy
            os.environ['HTTPS_PROXY'] = proxy
        
        # 确保有API密钥才能初始化客户端
        if self.api_key:
            try:
                import openai
                self.client = openai.OpenAI(api_key=self.api_key, base_url=self.base_url)
            except ImportError:
                print("警告：未安装openai库，GPT功能将不可用")
                self.client = None
        else:
            print("警告：未提供API密钥，GPT功能将不可用")
            self.client = None
        
        # 初始化消息列表
        self.initialize(prompt)

    def initialize(self, prompt=None):
        """重置对话，清空历史消息。如果有提示，添加提示。
        
        Args:
            prompt (str): 提示信息，默认为 None。
            
        Returns:
            None
        """
        if prompt:
            self.messages = [{"role": "system", "content": prompt}]
        else:
            # 使用配置中读取的系统提示词
            self.messages = [{"role": "system", "content": self.system_prompt if hasattr(self, 'system_prompt') else default_prompt}]

    # def chat(self, prompt, model="gpt-3.5-turbo"):
    def chat(self, prompt):
        """对话。

        Args:
            prompt (str): 用户输入。
            model (str): 模型，默认为 deepseek-chat。
        
        Returns:
            str: 模型回复。
        """
        import random
        from datetime import datetime
        today = datetime.today().strftime('%Y-%m-%d')
        self.messages.append({"role": "user", "content": f"当前日期: {today}"})
        self.messages.append({"role": "user", "content": prompt})     
        response = self.client.chat.completions.create(
            model=self.model,
            messages=self.messages,
            temperature=0.5,

            seed=random.randint(0, 1000)
        )
        reply = response.choices[0].message.content
        self.messages.append({"role": "assistant", "content": reply})
        return reply

if __name__ == "__main__":
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    # 测试配置读取功能
    print("=== 测试配置读取功能 ===")
    
    # 测试1：使用配置管理器读取配置
    try:
        from tools.config_manager import ConfigManager
        config = ConfigManager.get_ai_config()
        print(f"从配置文件读取的API密钥: {config.get('api_key', '未设置')[:10]}...")
        print(f"从配置文件读取的模型: {config.get('model', '未设置')}")
        print(f"从配置文件读取的Base URL: {config.get('base_url', '未设置')}")
        print("配置读取测试成功！")
    except Exception as e:
        print(f"配置读取测试失败: {e}")
    
    # 测试2：创建GPT实例（不传入api_key，应该使用配置）
    try:
        print("\n=== 测试GPT实例化 ===")
        gpt = GPT()  # 不传参数，应该使用配置文件
        print(f"GPT实例化成功，API密钥状态: {'已设置' if gpt.api_key else '未设置'}")
        print(f"使用的模型: {gpt.model}")
        print(f"使用的Base URL: {gpt.base_url}")
    except Exception as e:
        print(f"GPT实例化测试失败: {e}")
    
    # 测试3：创建GPT实例（传入参数，应该优先使用传入参数）
    try:
        print("\n=== 测试GPT实例化（传入参数） ===")
        test_config = {
            "api_key": "test_key_123456",
            "base_url": "https://test.api.com/v1",
            "model": "test-model",
            "moments_system_prompt": "测试提示词"
        }
        gpt_with_config = GPT(config=test_config)
        print(f"使用配置字典实例化成功")
        print(f"API密钥: {gpt_with_config.api_key}")
        print(f"模型: {gpt_with_config.model}")
        print(f"Base URL: {gpt_with_config.base_url}")
        print(f"系统提示词长度: {len(gpt_with_config.system_prompt)}")
    except Exception as e:
        print(f"GPT配置字典测试失败: {e}")
    
    print("\n=== 测试完成 ===")

    