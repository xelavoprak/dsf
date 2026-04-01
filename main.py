
import os
from aiohttp import web
import mimetypes

# Пути к файлам (укажите свои)
FILE1_PATH = "f1.7z"      # Путь к первому бинарному файлу
FILE2_PATH = "f2.7z"      # Путь ко второму бинарному файлу

# Имена файлов при скачивании
FILE1_NAME = "f1.7z"
FILE2_NAME = "f1.7z"

async def download_file1(request):
    """Эндпоинт для скачивания первого файла"""
    return await send_binary_file(request, FILE1_PATH, FILE1_NAME)

async def download_file2(request):
    """Эндпоинт для скачивания второго файла"""
    return await send_binary_file(request, FILE2_PATH, FILE2_NAME)

async def send_binary_file(request, file_path, download_name):
    """Универсальная функция для отправки бинарного файла"""

    # Проверяем существование файла
    if not os.path.exists(file_path):
        return web.Response(
            text=f"File {download_name} not found",
            status=404
        )

    try:
        # Открываем файл в бинарном режиме
        with open(file_path, 'rb') as f:
            content = f.read()

        # Определяем MIME-тип
        content_type, _ = mimetypes.guess_type(file_path)
        if not content_type:
            content_type = 'application/octet-stream'  # Общий тип для бинарных данных

        # Отправляем файл
        return web.Response(
            body=content,
            status=200,
            headers={
                'Content-Type': content_type,
                'Content-Disposition': f'attachment; filename="{download_name}"',
                'Content-Length': str(os.path.getsize(file_path))
            }
        )

    except Exception as e:
        return web.Response(
            text=f"Error reading file: {str(e)}",
            status=500
        )

async def index(request):
    """Главная страница со ссылками на файлы"""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Binary File Server</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; }
            .file-link { display: block; margin: 10px 0; padding: 10px; 
                         background: #f0f0f0; border-radius: 5px; text-decoration: none; color: #333; }
            .file-link:hover { background: #e0e0e0; }
        </style>
    </head>
    <body>
        <h1>Binary File Server</h1>
        <h2>Available files:</h2>
        <a href="/file1" class="file-link">📁 Download File 1 (data1.bin)</a>
        <a href="/file2" class="file-link">📁 Download File 2 (data2.bin)</a>
    </body>
    </html>
    """
    return web.Response(text=html, content_type='text/html')

async def handle_options(request):
    """Обработка CORS preflight запросов"""
    return web.Response(
        headers={
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
            'Access-Control-Allow-Headers': '*',
        }
    )

# Создаем приложение
app = web.Application()

# Добавляем маршруты
app.router.add_get('/', index)
app.router.add_get('/file1', download_file1)
app.router.add_get('/file2', download_file2)

# Добавляем CORS поддержку (опционально)
app.router.add_options('/file1', handle_options)
app.router.add_options('/file2', handle_options)

if __name__ == '__main__':
    # Запускаем сервер
    web.run_app(app, host='0.0.0.0', port=8081)