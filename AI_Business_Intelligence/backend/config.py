import os
from dotenv import load_dotenv
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://root:password@localhost/business_intelligence")
SECRET_KEY = os.getenv("SECRET_KEY", "change-me")
