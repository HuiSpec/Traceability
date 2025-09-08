import json
import mysql.connector
from mysql.connector import errorcode

# 数据库连接信息
config = {
    'user': 'text',
    'password': 'liwenhui211314',
    'host': '192.168.1.104',
    'database': 'text',
    'port': 3306,
    'raise_on_warnings': True
}

# JSON文件路径
json_file_path = './resource/production_lines.json'

# SQL插入或更新语句
insert_production_line_sql = """
INSERT INTO Production_Line (production_line_id, name) 
VALUES (%s, %s) 
AS new_values
ON DUPLICATE KEY UPDATE name = new_values.name
"""


def sync_production_lines_to_database():
    try:
        # 连接到数据库
        cnx = mysql.connector.connect(**config)
        cursor = cnx.cursor()

        # 读取JSON文件
        with open(json_file_path, 'r', encoding='utf-8') as file:
            production_lines_data = json.load(file)

        # 遍历JSON数组并插入或更新数据
        for production_line in production_lines_data:
            production_line_id = production_line['production_line_id']
            name = production_line.get('name', '默认名称')  # 使用get方法提供默认值

            # 插入或更新Production_Line表
            cursor.execute(insert_production_line_sql, (production_line_id, name))

        # 提交事务
        cnx.commit()
        print("数据同步成功")

    except mysql.connector.Error as err:
        if err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
            print("用户名或密码错误")
        elif err.errno == errorcode.ER_BAD_DB_ERROR:
            print("数据库不存在")
        else:
            print(err)
    finally:
        # 关闭游标和连接
        if 'cursor' in locals():
            cursor.close()
        if 'cnx' in locals() and cnx.is_connected():
            cnx.close()

if __name__ == "__main__":
    sync_production_lines_to_database()
