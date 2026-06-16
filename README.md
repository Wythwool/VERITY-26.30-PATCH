# Verity v26.30 fixer

Патчер для Verity - Bedrock Edition на Minecraft Bedrock v26.30.

Оригинальный аддон:  
https://www.curseforge.com/minecraft-bedrock/addons/verity-bedrock-edition

Автор оригинального аддона: PnTMC.

В репозитории нет готового `.mcaddon`. Здесь лежит только патчер. Оригинальный аддон нужно скачать отдельно с CurseForge.

## Что делает патчер

- удаляет зависимость `@minecraft/server-admin` из Behavior Pack;
- ставит зависимость `@minecraft/server` на `2.9.0-beta`;
- меняет UUID у паков;
- переименовывает Resource Pack и Behavior Pack;
- добавляет команду `!verityping`;
- добавляет команду `!verityspawn`.

`!verityping` проверяет запуск скриптов.

`!verityspawn` спавнит Verity рядом с игроком.

## Что нужно

- Minecraft Bedrock v26.30;
- оригинальный файл Verity `.mcaddon`;
- Python 3, если запускаете патчер на Windows.

## Установка на Windows

1. Скачайте этот репозиторий через GitHub: `Code`, затем `Download ZIP`.
2. Распакуйте архив.
3. Скачайте оригинальный Verity `.mcaddon` с CurseForge.
4. Положите оригинальный `.mcaddon` в папку с патчером.
5. Запустите `patch_windows.bat`.
6. Дождитесь окончания работы.
7. В папке появится файл `ThatMob-Verity-PnTMC-v26.30-PATCH-2.9beta.mcaddon`.
8. Откройте этот файл через Minecraft.

В одной папке должны лежать:

```text
patch_windows.bat
patch_verity_v2630.py
ThatMob's Verity by PnTMC [Add-on] - V26+.mcaddon
```

Название оригинального `.mcaddon` может отличаться. Это нормально.

## Если Python не найден

Если `patch_windows.bat` пишет, что `py` или `python` не найден, установите Python:

```text
https://www.python.org/downloads/
```

При установке включите галку:

```text
Add Python to PATH
```

После установки снова запустите `patch_windows.bat`.

## Ручной запуск

Откройте терминал в папке с патчером и выполните:

```bash
py patch_verity_v2630.py "ThatMob's Verity by PnTMC [Add-on] - V26+.mcaddon"
```

Если `py` не работает:

```bash
python patch_verity_v2630.py "ThatMob's Verity by PnTMC [Add-on] - V26+.mcaddon"
```

Если файл называется иначе, укажите своё имя файла:

```bash
py patch_verity_v2630.py "Verity.mcaddon"
```

Кавычки нужны, если в названии есть пробелы.

## Выходной файл

После успешного запуска появится файл:

```text
ThatMob-Verity-PnTMC-v26.30-PATCH-2.9beta.mcaddon
```

Его нужно импортировать в Minecraft.

## Включение в мире

Создайте новый мир для проверки.

Включите в настройках мира:

```text
Наборы ресурсов: ThatMob's Verity v26.30 PATCH [RP]
Наборы параметров: ThatMob's Verity v26.30 PATCH [BP]
Эксперименты: Бета-версии API
```

Для теста можно включить читы.

## Проверка

В мире напишите в чат:

```text
!verityping
```

Если скрипты работают, появится ответ:

```text
[Verity patch] скрипты живые. API: 2.9.0-beta.
```

Потом напишите:

```text
!verityspawn
```

После спавна Verity можно написать:

```text
Hey Verity
```

Лучше писать на английском.

## Ошибки

### `!verityping` не отвечает

Проверьте:

- включён PATCH Behavior Pack, а не старый Behavior Pack;
- включён PATCH Resource Pack;
- включены Бета-версии API;
- мир создан заново;
- другие аддоны отключены;
- версия Minecraft Bedrock v26.30.

### Предмет есть, но Verity не отвечает

Предмет может появляться даже при неработающих скриптах. Сначала проверяйте команду:

```text
!verityping
```

### Файл не найден

Оригинальный `.mcaddon` лежит не в папке с патчером или в команде указано неправильное имя файла.

### Не найден BP/RP внутри `.mcaddon`

Скорее всего выбран не тот файл или структура оригинального аддона изменилась.

### Minecraft не импортирует файл

Проверьте, что файл имеет расширение `.mcaddon`, а не `.zip`.

## Телефон

Патч проще сделать на ПК.

После создания PATCH `.mcaddon` файл можно передать на телефон и открыть через Minecraft.

## Консоли

Патчер не решает импорт `.mcaddon` на консолях. Он только создаёт исправленный файл.

## Другие версии Minecraft

Фикс делался под Minecraft Bedrock v26.30.

На других версиях он может не работать.
