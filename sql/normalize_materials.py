from pathlib import Path, PureWindowsPath
import re

def format_image_path(path: str) -> str:
    path = path.strip()

    if re.match(r'^\\materials\\', path):
        return PureWindowsPath(path).as_posix()

    return '/materials/picture.png'

def format_price(price: str) -> str:
    match = re.search(r'(?P<price>\d+\.?\d+)', price)
    if not match:
        raise ValueError('Некорректная цена')

    return match.group('price')

def format_quantity(quantity: str) -> str:
    match = re.search(r'(?P<quantity>\d+)', quantity)
    if not match:
        raise ValueError('Некорректное количество товара')

    return match.group('quantity')



def normalize_materials():
    suppliers_data = Path(str(Path.cwd()) + '/docs/materials_k_import.csv')
    file_contents = suppliers_data.read_text(encoding='utf-8')
    
    initial_rows = file_contents.splitlines()[1:]
    normalized_rows = []

    for row in initial_rows:
        current_row = row.split(';')
        current_row[2] = format_image_path(current_row[2])
        current_row[3] = format_price(current_row[3])
        current_row[4] = format_quantity(current_row[4])

        normalized_rows.append(current_row)

    data = list(map(lambda row: ', '.join(row), normalized_rows))
    
    new_file_path = Path(str(Path.cwd()) + '/docs/normalized_materials.txt')
    Path.write_text(new_file_path, '\n'.join(data))

normalize_materials()