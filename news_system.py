import random
from datetime import datetime
from typing import List

from models import News, NewsType


class NewsSystem:
    def __init__(self):
        self.news_history: List[News] = []
        
        self.positive_news = [
            {
                "title": "央行宣布降准",
                "content": "中国人民银行宣布下调存款准备金率0.5个百分点，释放流动性约1万亿元。市场普遍认为这将提振股市信心。"
            },
            {
                "title": "科技巨头发布超预期财报",
                "content": "多家科技公司发布财报，营收和利润均大幅超出市场预期，带动科技板块集体上涨。"
            },
            {
                "title": "国际贸易协议达成",
                "content": "多国签署自由贸易协定，市场预期全球经济增长将加速，贸易相关板块大涨。"
            },
            {
                "title": "行业政策利好出台",
                "content": "政府发布产业扶持政策，对重点行业给予税收优惠和补贴，相关上市公司受益明显。"
            },
            {
                "title": "重大技术突破",
                "content": "某龙头企业宣布在关键技术领域取得重大突破，市场预期将带来业绩爆发式增长。"
            },
            {
                "title": "外资大幅流入",
                "content": "北向资金单日净流入超百亿，外资机构普遍看好A股市场中长期投资价值。"
            },
            {
                "title": "并购重组利好",
                "content": "多家上市公司发布并购重组公告，市场预期将带来协同效应和业绩提升。"
            },
            {
                "title": "消费数据超预期",
                "content": "最新公布的社会消费品零售总额增速远超市场预期，消费板块迎来估值修复行情。"
            }
        ]
        
        self.negative_news = [
            {
                "title": "通胀数据超预期",
                "content": "最新CPI数据大幅高于市场预期，市场担忧央行将采取更紧缩的货币政策，股市承压下跌。"
            },
            {
                "title": "地缘政治风险升级",
                "content": "某热点地区局势紧张，市场避险情绪升温，资金纷纷从股市撤出，大盘大幅回调。"
            },
            {
                "title": "行业监管趋严",
                "content": "监管部门发布行业整顿通知，对相关企业进行合规审查，板块整体遭遇重挫。"
            },
            {
                "title": "上市公司爆雷",
                "content": "某龙头企业曝出财务造假或业绩大幅下滑，引发市场对整个行业的信任危机。"
            },
            {
                "title": "美联储加息",
                "content": "美联储宣布加息，美元走强，新兴市场资本外流压力加大，A股市场受到波及。"
            },
            {
                "title": "疫情反弹",
                "content": "某地区疫情反弹，防控措施升级，市场担忧经济复苏进程受阻，消费和旅游板块大跌。"
            },
            {
                "title": "大宗商品价格暴涨",
                "content": "国际大宗商品价格大幅上涨，中下游企业成本压力骤增，利润空间被大幅压缩。"
            },
            {
                "title": "大股东减持",
                "content": "多家上市公司发布大股东减持计划，市场担忧大股东对公司前景不看好，股价承压。"
            }
        ]
    
    def generate_news(self) -> News:
        is_positive = random.choice([True, False])
        
        if is_positive:
            news_data = random.choice(self.positive_news)
            news_type = NewsType.POSITIVE
        else:
            news_data = random.choice(self.negative_news)
            news_type = NewsType.NEGATIVE
        
        news = News(
            news_type=news_type,
            title=news_data["title"],
            content=news_data["content"],
            timestamp=datetime.now()
        )
        
        self.news_history.append(news)
        
        if len(self.news_history) > 20:
            self.news_history = self.news_history[-20:]
        
        return news
    
    def get_recent_news(self, count: int = 5) -> List[News]:
        return self.news_history[-count:] if self.news_history else []
