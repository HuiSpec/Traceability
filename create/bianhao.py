import uuid

def generate_box_number(year, category):
    # 确保年份是四位数
    if not (1000 <= year <= 9999):
        raise ValueError("年份必须是四位数")
    
    # 确保类别是两位数的16进制字符串
    if not (0 <= category <= 255):
        raise ValueError("类别必须在0到255之间")
    
    category_hex = f'{category:02X}'  # 格式化类别为两位16进制数，例如 '01'
    
    # 生成UUID（这里使用16进制表示）
    unique_id = uuid.uuid4().hex  # 生成一个128位的UUID并转换为16进制字符串
    
    # 确保UUID长度为32位（128位的UUID转换为16进制后是32位）
    uuid_hex = unique_id[:16]  # 取前32位以确保唯一性
    
    # 组合成完整的编号
    box_number = f'{year}{category_hex}{uuid_hex}'
    
    return box_number

def generate_multiple_box_numbers(year, category, count):
    box_numbers = []
    for _ in range(count):
        box_number = generate_box_number(year, category)
        box_numbers.append(box_number)
    return box_numbers

def write_box_numbers_to_file(box_numbers, file_path):
    with open(file_path, 'w') as file:
        for box_number in box_numbers:
            file.write(f'{box_number}\n')

def main():
    try:
        # 手动输入年份
        year = int(input("请输入年份（四位数）："))
        
        # 手动输入类别
        category = int(input("请输入类别（0到255之间）："))
        
        # 手动输入生成的编号数量
        count = int(input("请输入要生成的编号数量："))
        
        # 手动输入文件路径
        file_path = input("请输入要保存编号的文件路径：")
        
        # 生成编号
        box_numbers = generate_multiple_box_numbers(year, category, count)
        
        # 将编号写入文件
        write_box_numbers_to_file(box_numbers, file_path)
        
        print(f'编号已成功写入文件: {file_path}')
    
    except ValueError as e:
        print(f"输入错误: {e}")

if __name__ == "__main__":
    main()
