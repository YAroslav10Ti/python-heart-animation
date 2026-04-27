import psutil

def get_cpu_percent() -> float:
    """
    Возвращает текущую загрузку CPU в процентах (0..100).
    psutil считает её как среднее по всем ядрам.
    """
    return float(psutil.cpu_percent(interval=None))