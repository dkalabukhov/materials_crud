from pathlib import Path
import re
from datetime import datetime
from typing import Match

MONTHS = {
    'января': '01',
    'февраля': '02',
    'марта': '03',
    'апреля': '04',
    'мая': '05',
    'июня': '06',
    'июля': '07',
    'августа': '08',
    'сентября': '09',
    'октября': '10',
    'ноября': '11',
    'декабря': '12'
}

def month_to_number(match: str | Match[str]) -> str:
    if isinstance(match, str):
        return MONTHS[match]
    else:
        month = match[0]
        return MONTHS[month]

def format_date(date: str) -> str:
    formats = [
        '%d.%m.%Y',
        '%Y-%m-%d',
        '%d %m %Y'
    ]

    for format in formats:
        try:
            return datetime.strptime(date, format).strftime('%Y-%m-%d')
        except ValueError:
            continue
    else:
        raise ValueError('Недопустимый формат даты')


def normalize_suppliers() -> None:
    suppliers_data = Path(str(Path.cwd()) + '/docs/supplier_k_import.txt')
    file_contents = suppliers_data.read_text(encoding='utf-8')

    initial_rows = file_contents.splitlines()[1:]
    normalized_rows = []

    for row in initial_rows:
        current_row = row.split(', ')
        current_row[3] = re.sub(r'\D', '', current_row[3], flags=re.IGNORECASE)
        current_row[4] = re.sub(r'г\.', '', current_row[4])
        current_row[4] = current_row[4].strip()
        current_row[4] = re.sub(r'[а-я]+', month_to_number, current_row[4], flags=re.IGNORECASE)
        current_row[4] = format_date(current_row[4])

        normalized_rows.append(current_row)

    data = list(map(lambda row: ', '.join(row), normalized_rows))

    new_file_path = Path(str(Path.cwd()) + '/docs/normalized_suppliers.txt')
    Path.write_text(new_file_path, '\n'.join(data))

normalize_suppliers()