import pandas as pd
from sqlalchemy import create_engine

# 数据库连接配置
username = 'text'
password = 'liwenhui211314'
host = '192.168.31.234'
port = '3306'
database = 'text'

# 创建 SQLAlchemy 引擎
engine = create_engine(f'mysql+pymysql://{username}:{password}@{host}:{port}/{database}')

try:
    # SQL查询语句
    query = """
    SELECT h.location, COALESCE(COUNT(b.box_id), 0) AS box_id_count
    FROM Host h
    LEFT JOIN Box b ON h.host_id = b.host_id
    GROUP BY h.location
    """
    
    # 使用pandas执行查询并将结果加载到DataFrame中
    df = pd.read_sql(query, engine)
    
    # 打印结果表格
    print(df)
    
    # 如果需要将结果保存为CSV文件，可以使用以下代码
    df.to_csv('host_id_box_id_count.csv', index=False)
    
except Exception as err:
    print(f"数据库连接失败: {err}")
finally:
    # SQLAlchemy 引擎不需要手动关闭，除非你显式地调用 dispose() 方法
    engine.dispose()
    print("数据库连接已关闭")
