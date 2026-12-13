<div align="center">

# Sapphire

**Интерактивный глаз в Windows Terminal**

Радужка следит за курсором по всему рабочему столу. Нажми <kbd>F</kbd>, чтобы пролететь сквозь зрачок к звёздам.

[![Windows Terminal](https://img.shields.io/badge/Windows-Terminal-0969da?style=flat-square)](https://aka.ms/terminal)
[![Python](https://img.shields.io/badge/Python-3.12%2B-3776ab?style=flat-square)](https://www.python.org/downloads/windows/)
[![Release](https://img.shields.io/github/v/release/lovlyDev/Sapphire?style=flat-square&color=00a6bc)](https://github.com/lovlyDev/Sapphire/releases/latest)

[**Скачать ZIP**](https://github.com/lovlyDev/Sapphire/releases/latest/download/Sapphire-Windows.zip) · [Установка](#install) · [Управление](#controls) · [English](#english)

<img src="docs/demo.gif" width="924" alt="Синий глаз из символов переводит взгляд, моргает и открывает путь к звёздам и фиолетовой туманности">

</div>

<a id="install"></a>
## Установка на Windows

1. Установи [Python 3.12 или новее](https://www.python.org/downloads/windows/). В установщике выбери **Add Python to PATH**, если этот пункт доступен.
2. [Скачай Sapphire-Windows.zip](https://github.com/lovlyDev/Sapphire/releases/latest/download/Sapphire-Windows.zip) и распакуй архив целиком.
3. Открой папку **Sapphire** и дважды нажми **Start.cmd**.

При первом запуске нужен интернет. Скрипт создаст рядом с программой окружение `.venv` и установит в него NumPy. Следующие запуски работают без сети.

<details>
<summary><b>Установка через GitHub CLI или Git</b></summary>

Открой PowerShell и выполни команды для своего инструмента.

**GitHub CLI**

```powershell
gh repo clone lovlyDev/Sapphire
cd Sapphire
.\Start.cmd
```

**Git**

```powershell
git clone https://github.com/lovlyDev/Sapphire.git
cd Sapphire
.\Start.cmd
```

Чтобы обновиться, закрой программу и выполни `git pull --ff-only` в папке проекта.

</details>

<a id="controls"></a>
## Управление

| Действие | Что произойдёт |
| --- | --- |
| Двигай мышью | Глаз следует за курсором, даже если активно другое окно |
| <kbd>F</kbd> | Камера приближается к текущему зрачку и проходит через звёздное поле |
| <kbd>R</kbd> | Глаз открывается снова и определяет положение терминала |
| <kbd>Пробел</kbd> | Пауза или продолжение |
| <kbd>Esc</kbd> или <kbd>Q</kbd> | Выход и возврат в терминал |

Для горячих клавиш выбери окно терминала и английскую раскладку. Координаты мыши обрабатываются локально, без записи и отправки по сети.

## Как получить больше деталей

Разверни [Windows Terminal](https://aka.ms/terminal) и уменьши шрифт с помощью **Ctrl + колеса мыши**. Sapphire подстраивается под окно и использует до 72 строк. Цвет фона и прозрачность берутся из профиля терминала.

- **Вместо штрихов видны квадраты.** Выбери шрифт **Cascadia Mono** в настройках профиля.
- **Взгляд смещён.** Активируй вкладку с глазом и нажми <kbd>R</kbd>. Если программа не распознает окно, она будет считать направление от центра основного экрана.
- **Windows не находит Python.** Открой новый PowerShell и проверь `python --version`. Если команда не работает, добавь Python в PATH через установщик.

## Как это устроено

[eye.py](eye.py) рассчитывает форму радужки, освещение и движение звёзд с помощью NumPy. Терминал получает только изменившиеся символы и цвета. [fine_lines.py](fine_lines.py) рисует тонкие линии век и ресницы с помощью символов Unicode, а [desktop_gaze.py](desktop_gaze.py) переводит координаты курсора Windows в направление взгляда.

<a id="english"></a>
## English quick start

Sapphire draws an interactive eye in Windows Terminal using Python, NumPy and Unicode. It tracks the cursor across your desktop, even when another app has focus.

Install [Python 3.12+](https://www.python.org/downloads/windows/) with Python on PATH. [Download the ZIP](https://github.com/lovlyDev/Sapphire/releases/latest/download/Sapphire-Windows.zip), extract it and run **Start.cmd**. The first launch needs internet access to install NumPy in a local virtual environment.

Press **F** to fly into space, **R** to return, **Space** to pause and **Esc** to quit. Use Cascadia Mono for fine linework.

---

[lovlyDev](https://github.com/lovlyDev) · На основе [eyeTutorial](https://github.com/iremcnar/eyeTutorial) от [İrem Çınar](https://github.com/iremcnar).
