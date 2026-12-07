# Уменьшает фото съёмок для сайта. Запуск в папке сайта (рядом с index.html):
#   pip install pillow
#   python optimize.py
# Оригиналы сохраняются в папку originals_backup (она не попадает в GitHub),
# в папках съёмок остаются уменьшенные копии с теми же именами.
# Затем обновляется photos.json. Скрипт можно запускать повторно.
import json, os, re, shutil
from PIL import Image, ImageOps

# всегда работаем в папке, где лежит сам скрипт (не важно, откуда его запустили)
os.chdir(os.path.dirname(os.path.abspath(__file__)))
print('Рабочая папка:', os.getcwd())

FOLDERS = ['underground', 'golden-hour', 'birthday', 'golden-autumn', 'winter-forest', 'mas-wrestling', 'diploma-ceremony']      # новые съёмки добавляйте сюда
MAX_SIDE = 1800                # длинная сторона, px
QUALITY = 82
SKIP_BELOW_KB = 900            # файлы меньше этого размера (и не больше MAX_SIDE) считаются уже уменьшенными
EXT = ('.jpg', '.jpeg', '.png', '.webp')
nat = lambda x: [int(t) if t.isdigit() else t.lower() for t in re.split(r'(\d+)', x)]

for folder in FOLDERS:
    if not os.path.isdir(folder):
        print(f'ПРОПУЩЕНО: папка {folder} не найдена')
        continue
    backup = os.path.join('originals_backup', folder)
    os.makedirs(backup, exist_ok=True)
    files = sorted((f for f in os.listdir(folder) if f.lower().endswith(EXT)), key=nat)
    for name in files:
        dst = os.path.join(folder, name)
        src = os.path.join(backup, name)
        # уже уменьшенные фото не трогаем (иначе качество портилось бы при каждом запуске)
        try:
            with Image.open(dst) as probe:
                small = max(probe.size) <= MAX_SIDE
        except Exception as e:
            print(f'ОШИБКА с файлом {dst}: {e}')
            continue
        if small and (os.path.exists(src) or os.path.getsize(dst) <= SKIP_BELOW_KB * 1024):
            print(f'{dst}: уже оптимизировано, пропускаю')
            continue
        shutil.copy2(dst, src)   # это ещё не уменьшенный оригинал: сохраняем его в бэкап
        try:
            im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
            im.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
            if name.lower().endswith('.png'):
                im.save(dst, optimize=True)
            elif name.lower().endswith('.webp'):
                im.save(dst, quality=QUALITY)
            else:
                im.save(dst, quality=QUALITY, optimize=True, progressive=True)
        except Exception as e:
            print(f'ОШИБКА с файлом {dst}: {e}')
            continue
        print(f'{dst}: {os.path.getsize(src)//1024} КБ -> {os.path.getsize(dst)//1024} КБ')
    print(f'{folder}: найдено фото — {len(files)}')
    json.dump(files, open(os.path.join(folder, 'photos.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

ignore = '.gitignore'
lines = open(ignore, encoding='utf-8').read().splitlines() if os.path.exists(ignore) else []
if 'originals_backup/' not in lines:
    open(ignore, 'a', encoding='utf-8').write('originals_backup/\n')
print('Готово. Закоммитьте и отправьте изменения (Commit, Push).')
input('Нажмите Enter, чтобы закрыть окно...')
