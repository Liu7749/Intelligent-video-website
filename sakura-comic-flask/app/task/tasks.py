import json
import datetime

import requests
from requests.adapters import HTTPAdapter
from requests.exceptions import RequestException, SSLError
from urllib3.util.retry import Retry
from sqlalchemy import func
from ..extensions import db
from ..utils.avalon_logger import logger
from ..models.models import MovType, MovInfo, MovDetail


class SakuarDataSchedule:
    def __init__(self):
        self.sakura_list = 'https://m3u8.apiyhzy.com/api.php/provide/vod/?ac=list&pg={page}'
        self.sakura_detail = 'https://m3u8.apiyhzy.com/api.php/provide/vod/?ac=detail&pg={page}'
        self.total_page = None
        self.avalon_latest_time = None
        self.stop_craw = False  # 当此值为True 不继续抓取数据

    @staticmethod
    def get_avalon_latest_time() -> datetime.datetime:
        '''
        获取数据库内 数据最新更新时间
        :return:
        '''
        avalon_latest_time = db.session.query(func.max(MovDetail.vod_time)).scalar()
        # If no records yet, return a very old date so crawler will insert all available data
        if avalon_latest_time is None:
            return datetime.datetime(1970, 1, 1)

        avalon_latest_time_str = avalon_latest_time.strftime('%Y-%m-%d %H:%M:%S').split(' ')[0]
        # avalon_latest_time_str = '2022-06-26'
        avalon_latest_time = datetime.datetime.strptime(avalon_latest_time_str, '%Y-%m-%d')
        # avalon_latest_time = datetime.datetime.strptime('2022-06-08', '%Y-%m-%d')
        return avalon_latest_time


# build a shared requests session with retries and backoff
def _build_session(retries=5, backoff_factor=0.5, status_forcelist=(429, 500, 502, 503, 504)):
    session = requests.Session()
    retry = Retry(
        total=retries,
        read=retries,
        connect=retries,
        backoff_factor=backoff_factor,
        status_forcelist=status_forcelist,
        allowed_methods=frozenset(['GET', 'POST'])
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount('https://', adapter)
    session.mount('http://', adapter)
    return session


# a module-level session used by crawler functions
_SESSION = _build_session()
_REQUEST_TIMEOUT = 10


# helper: fetch URL with retries, backoff, and optional verify=False fallback for SSL errors
def _fetch_with_retries(url, timeout=_REQUEST_TIMEOUT, max_attempts=5, backoff_base=0.5):
    attempt = 0
    while attempt < max_attempts:
        attempt += 1
        try:
            return _SESSION.get(url, timeout=timeout)
        except SSLError as e:
            logger.warning(f"SSL error fetching {url} (attempt {attempt}/{max_attempts}): {e}")
            # try again with verify disabled once per attempt
            try:
                return _SESSION.get(url, timeout=timeout, verify=False)
            except RequestException as e2:
                logger.warning(f"Failed after disabling verify for {url}: {e2}")
        except RequestException as e:
            logger.warning(f"Request failed for {url} (attempt {attempt}/{max_attempts}): {e}")

        # exponential backoff sleep before next attempt
        sleep_time = backoff_base * (2 ** (attempt - 1))
        try:
            import time
            time.sleep(sleep_time)
        except Exception:
            pass

    # all attempts failed
    logger.warning(f"All {max_attempts} attempts failed for {url}")
    return None

    def insert_or_update_movdetail(self, mov_list: list) -> None:
        '''
        将 movdetail 数据 插入或更新到数据库
        :param mov_list: list
        :return:
        '''
        need_insert_mov_list = []
        for mov_detail in mov_list:

            vod_time_str = mov_detail.get('vod_time')
            vod_time = datetime.datetime.strptime(vod_time_str, '%Y-%m-%d %H:%M:%S')
            if vod_time > self.avalon_latest_time:
                # 进行更新或插入数据操作
                self.stop_craw = False
                vod_id = mov_detail['vod_id']
                avalon_mov_detail = MovDetail.query.filter_by(vod_id=vod_id).first()
                if avalon_mov_detail:
                    # 数据库已有此数据 执行更新操作
                    for k, v in mov_detail.items():
                        setattr(avalon_mov_detail, k, v)
                    db.session.commit()
                else:
                    # 数据库没有此数据 执行插入操作
                    need_insert_mov_list.append(mov_detail)
            else:
                self.stop_craw = True

        if need_insert_mov_list:
            # Ensure referenced MovType rows exist before inserting MovDetail
            type_ids = {int(item.get('type_id')) for item in need_insert_mov_list if item.get('type_id') is not None}
            if type_ids:
                existing = {t[0] for t in db.session.query(MovType.type_id).filter(MovType.type_id.in_(list(type_ids))).all()}
                missing_ids = type_ids - existing
                if missing_ids:
                    # Build mappings for missing types using type_name from mov details (fallback to empty name)
                    id_to_name = {}
                    for item in need_insert_mov_list:
                        tid = item.get('type_id')
                        if tid in missing_ids and tid not in id_to_name:
                            id_to_name[tid] = item.get('type_name') or ''
                    mappings = [{'type_id': mid, 'type_name': id_to_name.get(mid, '')} for mid in missing_ids]
                    try:
                        db.session.bulk_insert_mappings(MovType, mappings)
                        db.session.commit()
                    except Exception:
                        db.session.rollback()
            #  插入新的 movdetail 数据
            try:
                db.session.bulk_insert_mappings(
                    MovDetail,
                    need_insert_mov_list
                )
                db.session.commit()
            except Exception:
                db.session.rollback()

    def get_sakura_data(self) -> None:
        '''
        获取樱花数据 对已有数据进行更新操作 其他执行插入操作
        :return: None
        '''
        self.avalon_latest_time = self.get_avalon_latest_time()  # 数据库vod_time最大值

        url = self.sakura_detail.format(page=1)
        logger.info(f'Updating: {url}')
        try:
            response = _SESSION.get(url, timeout=_REQUEST_TIMEOUT)
        except SSLError as e:
            logger.warning(f"SSL error fetching {url}: {e}; retrying with verify=False")
            try:
                response = _SESSION.get(url, timeout=_REQUEST_TIMEOUT, verify=False)
            except RequestException as e2:
                logger.warning(f"Failed after disabling verify: {e2}")
                response = None
        except RequestException as e:
            logger.warning(f"Request failed for {url}: {e}")
            response = None

        if response is not None and response.status_code == 200:
            data = json.loads(response.text)
            total = int(data['total'])
            limit_per_page = int(data['limit'])
            self.total_page = (total // limit_per_page) + 1 if total % limit_per_page else total // limit_per_page
            mov_detail_list = data['list']
            self.insert_or_update_movdetail(mov_detail_list)
        else:
            logger.debug(f"抓取数据失败, code: {response.status_code}")

        for i in range(2, self.total_page):
            url = self.sakura_detail.format(page=i)
            if self.stop_craw:
                logger.info("数据已更新完毕: 停止抓取")
                break
            logger.info(f'Updating: {url}')
            try:
                response = _SESSION.get(url, timeout=_REQUEST_TIMEOUT)
            except SSLError as e:
                logger.warning(f"SSL error fetching {url}: {e}; retrying with verify=False")
                try:
                    response = _SESSION.get(url, timeout=_REQUEST_TIMEOUT, verify=False)
                except RequestException as e2:
                    logger.warning(f"Failed after disabling verify: {e2}")
                    response = None
            except RequestException as e:
                logger.warning(f"Request failed for {url}: {e}")
                response = None

            if response is not None and response.status_code == 200:
                try:
                    data = json.loads(response.text)
                    mov_detail_list = data['list']
                    self.insert_or_update_movdetail(mov_detail_list)
                except Exception as e:
                    logger.warning(f"Failed parsing or inserting data for {url}: {e}")
            else:
                logger.debug(f"抓取数据失败, code: {getattr(response, 'status_code', None)}")



class SakuraData:
    def __init__(self):
        self.total_page = None
        self.mov_type = None
        self.sakura_list = 'https://m3u8.apiyhzy.com/api.php/provide/vod/?ac=list&pg={page}'
        self.sakura_detail = 'https://m3u8.apiyhzy.com/api.php/provide/vod/?ac=detail&pg={page}'
        self.__init_sakura__()

    def __init_sakura__(self):
        url = self.sakura_list.format(page=1)
        response = _fetch_with_retries(url)
        if response is not None and getattr(response, 'status_code', None) == 200:
            data = json.loads(response.text)
            if self.mov_type is None:
                self.mov_type = data['class']
            if self.total_page is None:
                total = int(data['total'])
                limit_per_page = int(data['limit'])
                self.total_page = (total // limit_per_page) + 1 if total % limit_per_page else total // limit_per_page
        else:
            raise Exception(f"初始化失败: 无法获取数据")

    def insert_mov_type(self):
        db.session.bulk_insert_mappings(
            MovType,
            self.mov_type
        )
        db.session.commit()
        logger.info(f'保存视频类型进入数据库')

    def get_mov_info(self, page=1):
        # 读取url数据并保存到数据库
        url = self.sakura_list.format(page=page)
        response = _fetch_with_retries(url)
        if response is not None and getattr(response, 'status_code', None) == 200:
            try:
                data = json.loads(response.text)
                mov_info_list = data['list']
                db.session.bulk_insert_mappings(
                    MovInfo,
                    mov_info_list
                )
                db.session.commit()
                logger.info(f'mov_list page {page} catched')
            except Exception as e:
                logger.warning(f"Failed parsing/inserting mov_info page {page}: {e}")
                db.session.rollback()
        else:
            logger.debug(f"抓取数据失败, code: {getattr(response, 'status_code', None)}")


    def get_mov_detail(self, page=1):
        '''
        抓取 mov detail
        :param page: 页码
        :return:
        '''
        url = self.sakura_detail.format(page=page)
        response = _fetch_with_retries(url)
        if response is not None and getattr(response, 'status_code', None) == 200:
            try:
                data = json.loads(response.text)
                mov_detail_list = data['list']
                db.session.bulk_insert_mappings(
                    MovDetail,
                    mov_detail_list
                )
                db.session.commit()
                logger.info(f'mov_detail page {page} catched')
            except Exception as e:
                logger.warning(f"Failed parsing/inserting mov_detail page {page}: {e}")
                db.session.rollback()
        else:
            logger.debug(f"抓取数据失败, code: {getattr(response, 'status_code', None)}")

    def crawl_mov_info_all(self):
        for page in range(self.total_page):
            self.get_mov_info(page)

    def crawl_mov_detail_all(self):
        for page in range(self.total_page):
            self.get_mov_detail(page)


