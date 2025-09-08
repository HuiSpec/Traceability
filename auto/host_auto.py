import json
import mysql.connector
from mysql.connector import errorcode

# 数据库连接配置
config = {
    'user': 'text',
    'password': 'liwenhui211314',
    'host': '192.168.1.104',
    'database': 'text',
    'port': 3306,
    'raise_on_warnings': True
}

# JSON文件路径
json_file_path = './resource/hosts.json'

insert_host_sql = """
INSERT INTO Host (host_id, location, image_url, Contact_number) 
VALUES (%s, %s, %s, %s) AS new_host
ON DUPLICATE KEY UPDATE location = new_host.location, image_url = new_host.image_url, Contact_number = new_host.Contact_number
"""


def sync_hosts_to_database():
    try:
        # 连接到数据库
        cnx = mysql.connector.connect(**config)
        cursor = cnx.cursor()

        # 读取JSON文件
        with open(json_file_path, 'r', encoding='utf-8') as file:
            hosts_data = json.load(file)

        # 遍历JSON数组并插入或更新数据
        for host in hosts_data:
            host_id = host.get('host_id', None)
            location = host.get('location', None)
            image_url = host.get('image_url', None)  # 使用get方法提供默认值
            Contact_number = host.get('Contact_number', None)  # 使用get方法提供默认值

            if host_id is None or location is None:
                print(f"跳过无效的host记录: {host}")
                continue

            # 插入或更新Host表
            cursor.execute(insert_host_sql, (host_id, location, image_url, Contact_number))

        # 提交事务
        cnx.commit()
        print("数据同步成功")

    except mysql.connector.Error as err:
        if err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
            print("用户名或密码错误")
        elif err.errno == errorcode.ER_BAD_DB_ERROR:
            print("数据库不存在")
        else:
            print(f"发生错误: {err}")
    finally:
        # 关闭游标和连接
        if 'cursor' in locals():
            cursor.close()
        if 'cnx' in locals() and cnx.is_connected():
            cnx.close()

if __name__ == "__main__":
    sync_hosts_to_database()
