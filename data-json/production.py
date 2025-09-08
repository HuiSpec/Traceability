import json

# 读取文件中的ID
def read_ids(file_path):
    with open(file_path, 'r') as file:
        ids = [line.strip() for line in file]
    return ids

# 读取JSON文件中的现有数据
def read_existing_json(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            existing_data = json.load(file)
    except FileNotFoundError:
        print(f"文件 {file_path} 未找到，请检查文件路径。")
        existing_data = []  # 如果文件不存在，返回一个空的列表
    except json.JSONDecodeError:
        print(f"文件 {file_path} 的 JSON 格式不正确，请检查内容。")
        existing_data = []  # 如果JSON格式不正确，返回一个空的列表
    return existing_data

# 生成新的location信息（仅用于host）
def generate_new_locations(existing_data, new_ids):
    existing_locations = set()
    # 如果是host类型，则提取location
    if 'host' in [item.get('host_id') for item in existing_data]:
        existing_locations = {item['location'] for item in existing_data if 'location' in item}
    
    new_locations = []
    counter = len(existing_locations) + 1  # 从现有location的数量加一开始编号
    
    for _id in new_ids:
        while True:
            location = f"中国贵州省贵阳市花溪区{counter}号果园"
            if location not in existing_locations:
                new_locations.append(location)
                existing_locations.add(location)
                break
            counter += 1
    
    return new_locations

# 生成新的ID信息（不需要location）
def generate_new_ids(existing_data, new_ids):
    existing_ids = {item['production_line_id'] for item in existing_data}
    new_ids = [_id for _id in new_ids if _id not in existing_ids]
    return new_ids

# 更新或添加新的ID及其location信息
def update_json_data(existing_data, new_ids, new_locations, data_type):
    if data_type == 'production':
        for _id in new_ids:
            existing_data.append({
                "production_line_id": _id,
                "name": f"生产线{len(existing_data) + 1}",
            })
    elif data_type == 'host':
        for _id, location in zip(new_ids, new_locations):
            existing_data.append({
                "host_id": _id,
                "location": location
            })
    return existing_data

# 将JSON数据保存到文件
def save_json_data(json_data, file_path):
    with open(file_path, 'w', encoding='utf-8') as file:
        json.dump(json_data, file, ensure_ascii=False, indent=4)

# 主函数
def main():
    print("请选择要生成的数据类型：")
    print("1. 生产线 (production)")
    print("2. 主机 (host)")
    choice = input("请输入选项 (1 或 2): ").strip()

    if choice == '1':
        data_type = 'production'
        ids = read_ids('data/production_data.txt')
        file_path = 'resource/production_lines.json'
        existing_data = read_existing_json(file_path)
        # 筛选出在文件中但不在JSON中的新的ID
        new_ids = generate_new_ids(existing_data, ids)
        new_locations = []  # 对于production，不需要location
    elif choice == '2':
        data_type = 'host'
        ids = read_ids('data/host_data.txt')
        file_path = 'resource/hosts.json'
        existing_data = read_existing_json(file_path)
        # 筛选出在文件中但不在JSON中的新的ID
        existing_ids = {item['host_id'] for item in existing_data}
        new_ids = [_id for _id in ids if _id not in existing_ids]
        # 生成新的location信息
        new_locations = generate_new_locations(existing_data, new_ids)
    else:
        print("无效的选择，请重新运行程序并选择有效的选项。")
        return

    # 更新或添加新的ID及其location信息
    updated_data = update_json_data(existing_data, new_ids, new_locations, data_type)
    
    # 保存更新后的JSON数据到文件
    save_json_data(updated_data, file_path)
    print(f"JSON文件已更新：{file_path}")

if __name__ == '__main__':
    main()
