import json
import os
import time
import mysql.connector
import fcntl

def sync_to_database():
    signal_path = './resource/sync_signal.txt'
    
    # 检查信号文件是否存在且不为空
    if not os.path.exists(signal_path) or os.path.getsize(signal_path) == 0:
        print("信号文件 sync_signal.txt 为空或不存在，不进行同步。")
        return
    
    with open(signal_path, 'r') as signal_file:
        fcntl.flock(signal_file, fcntl.LOCK_EX)  # 获取独占锁
        try:
            file_path = signal_file.read().strip()
            print(f"从信号文件中读取到的文件路径: {file_path}")
        finally:
            fcntl.flock(signal_file, fcntl.LOCK_UN)  # 释放锁
    
    if not file_path:
        print("从信号文件中读取到的文件路径为空，不进行同步。")
        return
     
    lock_path = file_path + '.lock'
    
    # 检查锁文件是否存在
    if not os.path.exists(lock_path):
        print(f"锁文件 {lock_path} 不存在，不进行同步。")
        return
    
    with open(lock_path, 'w') as lock_file:
        fcntl.flock(lock_file, fcntl.LOCK_EX)  # 获取独占锁
        try:
            if not os.path.exists(file_path) or os.path.getsize(file_path) == 0:
                print(f"JSON文件 {file_path} 为空或不存在，不进行同步。")
                return
            
            with open(file_path, 'r', encoding='utf-8') as file:
                try:
                    boxes = json.load(file)
                    print(f"要同步的数据: {boxes}")  # 添加调试日志
                except json.JSONDecodeError:
                    print(f"JSON文件格式错误，重置为空数组: {file_path}")
                    boxes = []
                    print(f"重置后的数据: {boxes}")
            
            if not boxes:
                print("没有数据需要同步。")
                return
            
            conn = None
            try:
                conn = mysql.connector.connect(
                    host='192.168.1.104',
                    port=3306,
                    user='text',
                    password='liwenhui211314',
                    database='text'
                )
                cursor = conn.cursor()
                
                for box in boxes:
                    box_id = box['box_id']
                    production_line_id = box['production_line_id']
                    host_id = box['host_id']
                    Factory_time = box['Factory_time']
                    sql_box = "INSERT INTO Box (box_id, production_line_id, host_id, Factory_time) VALUES (%s, %s, %s, %s)"
                    cursor.execute(sql_box, (box_id, production_line_id, host_id, Factory_time))
                    print(f"执行 SQL: {sql_box % (box_id, production_line_id, host_id, Factory_time)}")  # 添加调试日志
                
                conn.commit()
                print(f"数据已同步到 {file_path} 文件。")
                
                # 同步完成后清空 JSON 文件
                with open(file_path, 'w', encoding='utf-8') as file:
                    json.dump([], file, ensure_ascii=False, indent=4)
                print(f"清空了 JSON 文件 {file_path} 的数据。")
            except mysql.connector.Error as err:
                print(f"数据库错误: {err}")
            finally:
                if conn and conn.is_connected():
                    cursor.close()
                    conn.close()
                    print("数据库连接已关闭。")
        finally:
            fcntl.flock(lock_file, fcntl.LOCK_UN)  # 释放锁
            print(f"释放了锁文件 {lock_path} 的锁。")
    
    # 清空信号文件
    with open(signal_path, 'w') as signal_file:
        fcntl.flock(signal_file, fcntl.LOCK_EX)  # 获取独占锁
        try:
            signal_file.write('')
            print(f"清空了信号文件 {signal_path} 的内容。")
        finally:
            fcntl.flock(signal_file, fcntl.LOCK_UN)  # 释放锁
            print(f"释放了信号文件 {signal_path} 的锁。")

def ensure_signal_file_exists():
    signal_path = './resource/sync_signal.txt'
    if not os.path.exists(signal_path):
        with open(signal_path, 'w') as signal_file:
            pass  # 创建空文件
        print(f"创建了信号文件 {signal_path}。")

def main():
    while True:
        sync_to_database()
        time.sleep(1)  # 每秒检查一次信号文件

if __name__ == '__main__':
    ensure_signal_file_exists()
    main()
