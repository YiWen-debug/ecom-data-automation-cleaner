import pandas as pd
import numpy as np

def clean_data_for_shopify(input_csv_path, output_csv_path):
    # 读取原始数据
    df = pd.read_csv(input_csv_path)

    # 1. 去除所有字段前后的多余空格
    # 这一步应该在所有其他字符串操作之前进行
    for col in df.columns:
        if df[col].dtype == 'object':
            df[col] = df[col].astype(str).str.strip()

    # 2. 统一标题
    # 定义原始列名到Shopify标准列名的映射
    column_mapping = {
        'Product Name': 'Title',
        'Description': 'Body (HTML)',
        'Manufacturer': 'Vendor',
        'Category': 'Type',
        'Tags_List': 'Tags',
        'Is_Published': 'Published',
        'Size': 'Option1 Name',
        'Color': 'Option1 Value',
        'SKU_Code': 'Variant SKU',
        'Weight_g': 'Variant Grams',
        'Stock': 'Variant Inventory Qty',
        'Price': 'Variant Price'
    }
    df = df.rename(columns=column_mapping)

    # 添加Shopify需要的其他列，如果它们不存在
    shopify_columns = [
        'Handle', 'Title', 'Body (HTML)', 'Vendor', 'Type', 'Tags', 'Published',
        'Option1 Name', 'Option1 Value', 'Variant SKU', 'Variant Grams',
        'Variant Inventory Tracker', 'Variant Inventory Qty', 'Variant Price'
    ]

    for col in shopify_columns:
        if col not in df.columns:
            df[col] = np.nan # 默认为NaN，后续处理

    # 3. 格式化 Title：将产品名称（Title）改为“首字母大写”格式。
    # 确保在生成Handle之前Title列已经去除空格并格式化
    df['Title'] = df['Title'].str.title().str.strip() # Ensure stripping after title case

    # Handle的生成，通常是Title的slugified版本
    df['Handle'] = df['Title'].str.lower().str.replace(' ', '-')

    # Variant Inventory Tracker 默认设为 'shopify'
    df['Variant Inventory Tracker'] = 'shopify'

    # 4. 清洗价格：去除价格中的“$”符号，并统一保留两位小数。
    # 确保价格列是字符串，然后去除$符号
    df['Variant Price'] = df['Variant Price'].astype(str).str.replace('$', '', regex=False)
    # 转换为数值类型，如果遇到无法转换的，设为NaN
    df['Variant Price'] = pd.to_numeric(df['Variant Price'], errors='coerce')
    # 确保价格总是保留两位小数
    df['Variant Price'] = df['Variant Price'].apply(lambda x: "{:.2f}".format(x) if pd.notna(x) else x)

    # 6. 处理缺失值：
    # 如果 Body (HTML) 为空，请填入 "No description provided"。
    df['Body (HTML)'] = df['Body (HTML)'].astype(str).str.strip() # 确保在处理缺失值前去除空格
    df['Body (HTML)'] = df['Body (HTML)'].replace('', np.nan) # 将空字符串也视为缺失值
    df['Body (HTML)'] = df['Body (HTML)'].fillna("No description provided")

    # 如果库存为空，填入 0。
    df['Variant Inventory Qty'] = pd.to_numeric(df['Variant Inventory Qty'], errors='coerce').fillna(0).astype(int)

    # 5. 去重：如果 SKU 和名称完全相同，只保留一行。
    # 需要确保 'Variant SKU' 和 'Title' 列在去重前已经处理好，例如去除空格
    df.drop_duplicates(subset=['Variant SKU', 'Title'], inplace=True)

    # 调整列顺序以匹配Shopify的导入格式
    df = df[shopify_columns]

    # 保存处理后的数据
    df.to_csv(output_csv_path, index=False)
    print(f"数据清洗完成，已保存至：{output_csv_path}")

if __name__ == "__main__":
    input_file = "e:\\wen_ai_studio\\raw_data.csv"
    output_file = "e:\\wen_ai_studio\\shopify_ready_data.csv"
    clean_data_for_shopify(input_file, output_file)