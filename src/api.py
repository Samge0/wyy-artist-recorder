"""
API请求处理模块
"""
import hashlib
import json
import time
import requests
from datetime import datetime
import pytz
from typing import Optional, Dict, Any

from config import Config

# 上海时区
SHANGHAI_TZ = pytz.timezone('Asia/Shanghai')


class WyyAPI:
    def __init__(self, base_url: str = None):
        self.base_url = base_url or Config.API_BASE_URL

    @staticmethod
    def timestamp_to_datetime_str(timestamp: Optional[int]) -> Optional[str]:
        """将毫秒时间戳转换为日期字符串（年月日 时分秒，上海时区）"""
        if timestamp is None:
            return None
        try:
            # 网易云返回的是毫秒时间戳，需要除以1000，转换为上海时区
            dt = datetime.fromtimestamp(timestamp / 1000, SHANGHAI_TZ)
            return dt.strftime("%Y-%m-%d %H:%M:%S")
        except (ValueError, OSError):
            return None

    @staticmethod
    def extract_url_filename(url: Optional[str]) -> Optional[str]:
        """提取URL的文件名部分（用于MD5计算，避免CDN域名差异）"""
        if not url:
            return None
        # 取 / 分割后的最后一部分
        return url.rstrip('/').rsplit('/', 1)[-1]

    def get_artist_detail(self, artist_id: int) -> Optional[Dict[str, Any]]:
        """获取歌手详情"""
        url = f"{self.base_url}/artist/detail"
        params = {
            "id": artist_id,
            "t": int(time.time() * 1000)
        }

        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()

            if data.get("code") == 200 and data.get("data"):
                return data["data"]
            return None
        except Exception as e:
            print(f"请求歌手详情失败: {e}")
            return None

    def calculate_md5(self, data: Dict[str, Any]) -> str:
        """计算记录的MD5值"""
        # 转换时间戳为日期字符串
        birthday_ts = data.get('user', {}).get('birthday')
        last_login_time_ts = data.get('user', {}).get('lastLoginTime')
        create_time_ts = data.get('user', {}).get('createTime')
        vip_expire_time_ts = self._get_max_vip_expire_time(data.get('vipRights', {}))

        # 提取需要计算MD5的字段（使用转换后的日期字符串）
        md5_fields = {
            # 歌手信息
            'artist_id': data.get('artist', {}).get('id'),
            'artist_birthday': self.timestamp_to_datetime_str(birthday_ts),
            'artist_name': data.get('artist', {}).get('name'),
            'artist_brief_desc': data.get('artist', {}).get('briefDesc'),
            'artist_album_size': data.get('artist', {}).get('albumSize'),
            'artist_music_size': data.get('artist', {}).get('musicSize'),
            'artist_mv_size': data.get('artist', {}).get('mvSize'),
            'artist_avatar': self.extract_url_filename(data.get('artist', {}).get('avatar')),
            'artist_cover': self.extract_url_filename(data.get('artist', {}).get('cover')),
            # 用户信息
            'user_id': data.get('user', {}).get('userId'),
            'user_nickname': data.get('user', {}).get('nickname'),
            'user_signature': data.get('user', {}).get('signature'),
            'user_city': data.get('user', {}).get('city'),
            'user_last_login_ip': data.get('user', {}).get('lastLoginIP'),
            'user_last_login_time': self.timestamp_to_datetime_str(last_login_time_ts),
            'user_create_time': self.timestamp_to_datetime_str(create_time_ts),
            'user_avatar_url': self.extract_url_filename(data.get('user', {}).get('avatarUrl')),
            'user_background_url': self.extract_url_filename(data.get('user', {}).get('backgroundUrl')),
            'user_vip_type': data.get('user', {}).get('vipType'),
            'user_vip_expire_time': self.timestamp_to_datetime_str(vip_expire_time_ts),
        }

        # 将字段排序后生成JSON字符串，确保顺序一致
        sorted_fields = json.dumps(md5_fields, sort_keys=True, ensure_ascii=False)

        # 计算MD5
        return hashlib.md5(sorted_fields.encode('utf-8')).hexdigest()

    @staticmethod
    def _get_max_vip_expire_time(vip_rights: Dict[str, Any]) -> Optional[int]:
        """获取VIP最大到期时间"""
        rights_list = vip_rights.get('rightsInfoDetailDtoList', [])
        if not rights_list:
            return None

        expire_times = [item.get('expireTime') for item in rights_list if item.get('expireTime')]
        return max(expire_times) if expire_times else None

    def parse_record(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """解析API响应数据为记录格式"""
        artist = data.get('artist', {})
        user = data.get('user', {})

        # 转换时间戳为日期字符串
        birthday_ts = user.get('birthday')
        last_login_time_ts = user.get('lastLoginTime')
        create_time_ts = user.get('createTime')
        vip_expire_time_ts = self._get_max_vip_expire_time(data.get('vipRights', {}))

        # 当前时间（上海时区）
        now = datetime.now(SHANGHAI_TZ)

        return {
            'record_md5': self.calculate_md5(data),
            'artist_id': artist.get('id'),
            'artist_birthday': self.timestamp_to_datetime_str(birthday_ts),
            'artist_name': artist.get('name'),
            'artist_brief_desc': artist.get('briefDesc'),
            'artist_album_size': artist.get('albumSize'),
            'artist_music_size': artist.get('musicSize'),
            'artist_mv_size': artist.get('mvSize'),
            'artist_avatar': artist.get('avatar'),
            'artist_cover': artist.get('cover'),
            'user_id': user.get('userId'),
            'user_nickname': user.get('nickname'),
            'user_signature': user.get('signature'),
            'user_city': user.get('city'),
            'user_last_login_ip': user.get('lastLoginIP'),
            'user_last_login_time': self.timestamp_to_datetime_str(last_login_time_ts),
            'user_create_time': self.timestamp_to_datetime_str(create_time_ts),
            'user_avatar_url': user.get('avatarUrl'),
            'user_background_url': user.get('backgroundUrl'),
            'user_vip_type': user.get('vipType'),
            'user_vip_expire_time': self.timestamp_to_datetime_str(vip_expire_time_ts),
            'remark': None,
            'created_at': now.strftime("%Y-%m-%d %H:%M:%S"),
        }

    def compare_records(self, old_record: dict, new_record: dict) -> str:
        """
        对比新旧记录，生成变化备注

        Args:
            old_record: 旧记录
            new_record: 新记录

        Returns:
            str: 变化备注，多个变化用换行符分隔
        """
        # 字段中文名称映射
        field_names = {
            'artist_id': '歌手ID',
            'artist_birthday': '歌手生日',
            'artist_name': '歌手昵称',
            'artist_brief_desc': '歌手签名',
            'artist_album_size': '专辑数量',
            'artist_music_size': '音乐数量',
            'artist_mv_size': 'MV数量',
            'artist_avatar': '歌手头像',
            'artist_cover': '歌手背景',
            'user_id': '用户ID',
            'user_nickname': '用户昵称',
            'user_signature': '用户签名',
            'user_city': '用户城市',
            'user_last_login_ip': '最后登录IP',
            'user_last_login_time': '最后登录时间',
            'user_create_time': '用户创建时间',
            'user_avatar_url': '用户头像',
            'user_background_url': '用户背景',
            'user_vip_type': 'VIP类型',
            'user_vip_expire_time': 'VIP到期时间',
        }

        # URL类型的字段，需要提取文件名进行比较（与MD5计算逻辑保持一致）
        url_fields = {'artist_avatar', 'artist_cover', 'user_avatar_url', 'user_background_url'}

        changes = []
        for key, name in field_names.items():
            old_value = old_record.get(key)
            new_value = new_record.get(key)

            # 对于URL类型字段，提取文件名进行比较
            if key in url_fields:
                old_value = self.extract_url_filename(old_value)
                new_value = self.extract_url_filename(new_value)

            # 处理None值的比较
            if old_value != new_value:
                old_str = str(old_value) if old_value is not None else '空'
                new_str = str(new_value) if new_value is not None else '空'
                changes.append(f"{name}: {old_str} → {new_str}")

        return '\n'.join(changes) if changes else ""
