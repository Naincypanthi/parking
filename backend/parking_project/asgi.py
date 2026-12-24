import os
import pymysql
pymysql.install_as_MySQLdb()
from django.core.asgi import get_asgi_application
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "parking_project.settings")
application = get_asgi_application()
