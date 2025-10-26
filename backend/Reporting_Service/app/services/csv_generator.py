import csv
import io
from typing import List, Dict, Any

def generate_csv_from_data(data: List[Dict[str, Any]]) -> io.StringIO:
    """Генерирует CSV файл в памяти из списка словарей."""
    if not data:
        return None

    output = io.StringIO()
    headers = data[0].keys()
    writer = csv.DictWriter(output, fieldnames=headers)
    
    writer.writeheader()
    writer.writerows(data)
    
    output.seek(0)
    return output