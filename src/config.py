"""
配置管理模块
统一读取和管理所有环境变量
"""
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()


class Config:
    """应用配置类"""

    # 数据库配置
    DB_HOST: str = os.getenv('DB_HOST', 'localhost')
    DB_PORT: int = int(os.getenv('DB_PORT', '3306'))
    DB_USER: str = os.getenv('DB_USER', 'root')
    DB_PASSWORD: str = os.getenv('DB_PASSWORD', '')
    DB_NAME: str = os.getenv('DB_NAME', 'wyy_artist')

    # API配置
    API_BASE_URL: str = os.getenv('API_BASE_URL', '')

    # 通知配置
    SERVER_CHAN_SEND_KEY: str = os.getenv('SERVER_CHAN_SEND_KEY', '')

    # 业务配置
    ARTIST_IDS: str = os.getenv('ARTIST_IDS', '')
    INTERVAL_HOURS: float = float(os.getenv('INTERVAL_HOURS', '1'))

    @classmethod
    def get_artist_id_list(cls) -> list[int]:
        """获取歌手ID列表"""
        if not cls.ARTIST_IDS:
            return []
        return [int(aid.strip()) for aid in cls.ARTIST_IDS.split(',') if aid.strip()]

    @classmethod
    def validate(cls) -> tuple[bool, str]:
        """
        验证配置是否有效

        Returns:
            tuple[bool, str]: (是否有效, 错误信息)
        """
        if not cls.API_BASE_URL:
            return False, "未配置网易云API地址 (API_BASE_URL)"
        
        if not cls.ARTIST_IDS:
            return False, "未配置歌手ID (ARTIST_IDS)"

        artist_ids = cls.get_artist_id_list()
        if not artist_ids:
            return False, "歌手ID列表为空"

        if cls.INTERVAL_HOURS < 0.1:
            return False, "请求间隔必须大于等于0.1小时"

        return True, ""
