# Запустите в папке сайта: python make_list.py
# Создаёт photos.json в каждой папке съёмок (список фото по алфавиту).
import json, os, re
EXT = ('.jpg', '.jpeg', '.png', '.webp')
for folder in ['underground', 'golden-hour', 'birthday', 'golden-autumn', 'winter-forest', 'mas-wrestling', 'diploma-ceremony']:
    if not os.path.isdir(folder):
        continue
    nat = lambda x: [int(t) if t.isdigit() else t.lower() for t in re.split(r'(\d+)', x)]
    files = sorted((f for f in os.listdir(folder) if f.lower().endswith(EXT)), key=nat)
    json.dump(files, open(os.path.join(folder, 'photos.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(folder, len(files), 'фото')
