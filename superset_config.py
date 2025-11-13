import os
import sys

config_dir = os.path.dirname(os.path.abspath(__file__))
if config_dir not in sys.path:
    sys.path.insert(0, config_dir)
# --------------------

from cachelib.redis import RedisCache

from custom_security import CustomSecurityManager

SECRET_KEY = os.environ.get('SECRET_KEY', 'YOUR_OWN_RANDOM_GENERATED_SECRET_KEY')
DATABASE_DIALECT = os.environ.get('DATABASE_DIALECT', 'postgresql')
DATABASE_HOST = os.environ.get('DATABASE_HOST', 'postgres')
DATABASE_PORT = os.environ.get('DATABASE_PORT', 5432)
DATABASE_DB = os.environ.get('DATABASE_DB', 'superset')
DATABASE_USER = os.environ.get('DATABASE_USER', 'superset')
DATABASE_PASSWORD = os.environ.get('DATABASE_PASSWORD', 'superset')


ROW_LIMIT = 5000
SUPERSET_WEBSERVER_TIMEOUT = 300


SQLALCHEMY_DATABASE_URI =  (f"{DATABASE_DIALECT}+psycopg2://"
                           f"{DATABASE_USER}:{DATABASE_PASSWORD}@"
                           f"{DATABASE_HOST}:{DATABASE_PORT}/{DATABASE_DB}")


REDIS_HOST = os.environ.get('REDIS_HOST', 'redis')
REDIS_PORT = os.environ.get('REDIS_PORT', 6379)
REDIS_CELERY_DB = os.environ.get('REDIS_CELERY_DB', 0)
REDIS_RESULTS_DB = os.environ.get('REDIS_RESULTS_DB', 1)


DATA_CACHE_CONFIG = {
    'CACHE_TYPE': 'RedisCache',
    'CACHE_DEFAULT_TIMEOUT': 300,
    'CACHE_KEY_PREFIX': 'superset_',
    'CACHE_REDIS_HOST': REDIS_HOST,
    'CACHE_REDIS_PORT': REDIS_PORT,
    'CACHE_REDIS_DB': REDIS_RESULTS_DB,
}

class CeleryConfig:
    broker_url = f'redis://{REDIS_HOST}:{REDIS_PORT}/{REDIS_CELERY_DB}'
    imports = ('superset.sql_lab', 'superset.tasks.scheduler')
    result_backend = f'redis://{REDIS_HOST}:{REDIS_PORT}/{REDIS_RESULTS_DB}'
    worker_prefetch_multiplier = 10
    task_acks_late = True
    task_annotations = {
        'sql_lab.get_sql_results': {
            'rate_limit': '100/s',
        },
    }

CELERY_CONFIG = CeleryConfig


FEATURE_FLAGS = {
    'ALERT_REPORTS': True,
    'DASHBOARD_NATIVE_FILTERS': True,
    'ENABLE_TEMPLATE_PROCESSING': True,
}

WTF_CSRF_ENABLED = True
WTF_CSRF_TIME_LIMIT = 60 * 60 * 24 * 365

ENABLE_PROXY_FIX = os.environ.get('ENABLE_PROXY_FIX', False)

ROW_LIMIT = 5000
SUPERSET_WEBSERVER_TIMEOUT = 300

ENABLE_CORS = True

CORS_OPTIONS = {
  'supports_credentials': True,
  'allow_headers': ['Authorization', 'Content-Type'],
  'resources': r'/*',
  
  'origins': ['http://localhost:3000',
              'https://baps-swaminarayan.web.app/'] 
}

CUSTOM_SECURITY_MANAGER = CustomSecurityManager