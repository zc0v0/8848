import random
from datetime import datetime
from typing import List, Optional, Tuple

from config import STOCKS
from models import News, NewsType


class NewsSystem:
    def __init__(self):
        self.news_history: List[News] = []
        
        self.stock_positive_news = [
            {
                "title": "产品销量超预期",
                "content": "该公司最新季度产品销量大幅超出市场预期，分析师普遍上调目标价。",
                "specific": True
            },
            {
                "title": "重大合同签署",
                "content": "公司宣布与某大型企业签署战略合作协议，合同金额占年营收30%以上。",
                "specific": True
            },
            {
                "title": "高管增持",
                "content": "公司董事长及高管团队集体增持公司股票，显示对公司发展的信心。",
                "specific": True
            },
            {
                "title": "业绩预增公告",
                "content": "公司发布业绩预告，预计净利润同比增长50%以上，超出市场预期。",
                "specific": True
            },
            {
                "title": "回购计划",
                "content": "公司董事会通过股份回购计划，拟回购不超过10%的流通股份。",
                "specific": True
            }
        ]
        
        self.stock_negative_news = [
            {
                "title": "业绩不及预期",
                "content": "公司发布财报，营收和净利润均低于市场预期，多家机构下调评级。",
                "specific": True
            },
            {
                "title": "高管减持",
                "content": "公司重要股东发布减持计划，拟在未来6个月内减持不超过5%股份。",
                "specific": True
            },
            {
                "title": "产品召回",
                "content": "公司因质量问题宣布召回部分产品，可能对短期业绩造成影响。",
                "specific": True
            },
            {
                "title": "诉讼缠身",
                "content": "公司被诉侵犯知识产权，涉案金额巨大，可能面临巨额赔偿。",
                "specific": True
            },
            {
                "title": "监管处罚",
                "content": "公司因信息披露违规收到监管部门罚单，相关责任人被警告。",
                "specific": True
            }
        ]
        
        self.sector_positive_news = [
            {
                "title": "行业政策利好",
                "content": "政府发布{sector}行业扶持政策，对相关企业给予税收优惠和补贴。",
                "sector": "科技"
            },
            {
                "title": "行业需求爆发",
                "content": "最新数据显示，{sector}行业需求同比增长超过40%，行业景气度持续攀升。",
                "sector": "新能源"
            },
            {
                "title": "技术标准统一",
                "content": "{sector}行业技术标准正式发布，行业整合加速，龙头企业受益明显。",
                "sector": "科技"
            }
        ]
        
        self.sector_negative_news = [
            {
                "title": "行业监管趋严",
                "content": "监管部门加强对{sector}行业的合规审查，行业整体估值承压。",
                "sector": "金融"
            },
            {
                "title": "原材料涨价",
                "content": "{sector}行业主要原材料价格大幅上涨，中下游企业利润空间被压缩。",
                "sector": "新能源"
            },
            {
                "title": "行业产能过剩",
                "content": "最新调研显示，{sector}行业产能利用率不足60%，价格战风险加剧。",
                "sector": "电商"
            }
        ]
        
        self.market_positive_news = [
            {
                "title": "央行降准降息",
                "content": "央行宣布下调存款准备金率和基准利率，释放流动性，市场信心大增。",
            },
            {
                "title": "外资大幅流入",
                "content": "北向资金单日净流入超200亿元，外资机构普遍看好A股中长期投资价值。",
            },
            {
                "title": "并购重组潮起",
                "content": "多家上市公司发布并购重组公告，市场风险偏好提升，题材股活跃。",
            }
        ]
        
        self.market_negative_news = [
            {
                "title": "美联储加息",
                "content": "美联储宣布加息，美元走强，新兴市场资本外流压力加大。",
            },
            {
                "title": "地缘政治风险",
                "content": "某热点地区局势紧张，市场避险情绪升温，资金从风险资产撤出。",
            },
            {
                "title": "通胀数据超预期",
                "content": "最新CPI数据大幅高于市场预期，市场担忧货币政策将收紧。",
            }
        ]
    
    def generate_news(self) -> Tuple[News, str, Optional[str]]:
        news_type = random.choice([NewsType.POSITIVE, NewsType.NEGATIVE])
        is_positive = news_type == NewsType.POSITIVE
        
        news_category = random.choice(["stock", "sector", "market"])
        related_code = None
        related_sector = None
        
        if news_category == "stock":
            if is_positive:
                news_data = random.choice(self.stock_positive_news)
            else:
                news_data = random.choice(self.stock_negative_news)
            
            all_codes = list(STOCKS.keys())
            related_code = random.choice(all_codes)
            title = f"【{related_code}】{news_data['title']}"
            
            news = News(
                news_type=news_type,
                title=title,
                content=news_data["content"],
                related_stock=related_code,
                timestamp=datetime.now()
            )
            target_type = "stock"
            
        elif news_category == "sector":
            if is_positive:
                news_data = random.choice(self.sector_positive_news)
            else:
                news_data = random.choice(self.sector_negative_news)
            
            all_sectors = list(set(info["sector"] for info in STOCKS.values()))
            related_sector = news_data.get("sector", random.choice(all_sectors))
            
            title = f"【{related_sector}板块】{news_data['title']}"
            content = news_data["content"].replace("{sector}", related_sector)
            
            news = News(
                news_type=news_type,
                title=title,
                content=content,
                related_stock=None,
                timestamp=datetime.now()
            )
            target_type = "sector"
            
        else:
            if is_positive:
                news_data = random.choice(self.market_positive_news)
            else:
                news_data = random.choice(self.market_negative_news)
            
            title = f"【大盘】{news_data['title']}"
            
            news = News(
                news_type=news_type,
                title=title,
                content=news_data["content"],
                related_stock=None,
                timestamp=datetime.now()
            )
            target_type = "market"
        
        self.news_history.append(news)
        
        if len(self.news_history) > 30:
            self.news_history = self.news_history[-30:]
        
        if target_type == "stock":
            return news, target_type, related_code
        elif target_type == "sector":
            return news, target_type, related_sector
        else:
            return news, target_type, None
    
    def get_recent_news(self, count: int = 10) -> List[News]:
        return self.news_history[-count:] if self.news_history else []
