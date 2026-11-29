---
layout: post
title: "События в Hyprland: hyprctl clients и окна в скриптах"
description: "Как получать информацию об окнах в Hyprland: hyprctl clients в формате JSON, разбор через jq, подписка на события через сокет и статус в waybar"
date: 2026-11-29 21:13:37 +0300
permalink: /hyprland-sobytiya-okna
categories:
  - linux
  - arch linux
  - wayland
tags:
  - arch-linux
  - hyprland
  - wayland
  - hyprctl
  - scripts
---
<p>Hyprland отдаёт состояние окон и рабочих столов в удобном виде: команда <code>hyprctl</code> умеет выводить JSON, а через сокет можно подписаться на события. Это позволяет писать небольшие скрипты для статусной панели, автоматически переключать рабочие столы или реагировать на появление окна. Ниже разобраны рабочие примеры.</p>

<h2>Базовые команды</h2>

<pre><code># Список окон в читаемом виде
hyprctl clients

# Тот же список в формате JSON
hyprctl clients -j

# Активное окно
hyprctl activewindow -j

# Рабочие столы
hyprctl workspaces -j

# Мониторы
hyprctl monitors -j</code></pre>

<p>Флаг <code>-j</code> включает вывод JSON, который можно разбирать стандартными инструментами. Установите <code>jq</code>, если его ещё нет:</p>

<pre><code>sudo pacman -S jq socat</code></pre>

<h2>Разбор списка окон</h2>

<pre><code># Количество открытых окон
hyprctl clients -j | jq 'length'

# Классы всех окон
hyprctl clients -j | jq -r '.[].class'

# Заголовок активного окна
hyprctl activewindow -j | jq -r '.title'

# Найти окно по классу
hyprctl clients -j | jq -r '.[] | select(.class == "kitty") | .address'</code></pre>

<p>Поле <code>address</code> используется в командах управления конкретным окном. Например, можно отправить его на другой рабочий стол или закрыть из скрипта:</p>

<pre><code># Переместить окно на второй рабочий стол
hyprctl dispatch movetoworkspace 2,address:0x123456

# Закрыть окно по адресу
hyprctl dispatch closewindow address:0x123456

# Сфокусироваться на окне
hyprctl dispatch focuswindow address:0x123456</code></pre>

<p>Адрес берётся из вывода предыдущей команды, поэтому в скрипте его сохраняют в переменную. Не вписывайте адрес вручную: после перезапуска приложения он меняется.</p>

<h2>Подписка на события</h2>

<p>Hyprland держит сокет в каталоге сеанса. Через него можно читать события в реальном времени:</p>

<pre><code># Узнать путь к сокету
echo $XDG_RUNTIME_DIR/hypr/$HYPRLAND_INSTANCE_SIGNATURE/.socket2.sock

# Подписаться на поток событий
socat - UNIX-CONNECT:$XDG_RUNTIME_DIR/hypr/$HYPRLAND_INSTANCE_SIGNATURE/.socket2.sock</code></pre>

<p>Каждая строка начинается с названия события, например <code>windowopened</code>, <code>windowclosed</code>, <code>workspace&gt;</code> или <code>activewindow&gt;</code>. Дальше идут аргументы через запятую.</p>

<pre><code># Небольшой скрипт логирования событий
#!/bin/bash
SOCK="$XDG_RUNTIME_DIR/hypr/$HYPRLAND_INSTANCE_SIGNATURE/.socket2.sock"
socat - "UNIX-CONNECT:$SOCK" | while read -r line; do
    case "$line" in
        windowopened*) echo "Открыто окно: $line" ;;
        windowclosed*) echo "Закрыто окно: $line" ;;
        workspace>>*)  echo "Рабочий стол: $line" ;;
    esac
done</code></pre>

<p>Скрипт запускают через <code>exec-once</code> в конфиге Hyprland. Если сеанс перезапущен, переменная <code>HYPRLAND_INSTANCE_SIGNATURE</code> обновится, но запущенный процесс продолжит слушать старый сокет. Поэтому такой скрипт лучше перезапускать вместе с композитором.</p>

<h2>Статус в waybar</h2>

<p>Модуль waybar может выполнять команду и показывать её вывод. Например, счётчик окон:</p>

<pre><code>// ~/.config/waybar/config
"custom/windows": {
    "exec": "hyprctl clients -j | jq 'length'",
    "interval": 2,
    "format": "Окон: {}",
    "on-click": "hyprctl dispatch exec kitty"
}</code></pre>

<p>Добавьте модуль в список правых или левых модулей и перезапустите панель. Для активного окна можно сделать отдельный модуль с заголовком:</p>

<pre><code>"custom/active": {
    "exec": "hyprctl activewindow -j | jq -r '.title // \"Нет окна\"'",
    "interval": 1,
    "format": "{}",
    "max-length": 50,
    "ellipsis": true
}</code></pre>

<p>Интервал в одну секунду подходит для теста, но на слабом компьютере лучше поставить две или три. Команда <code>hyprctl</code> при каждом вызове обращается к композитору, и слишком частые опросы заметны в нагрузке.</p>

<h2>Автоматические действия</h2>

<p>События удобно использовать для простых правил. Например, закрытие последнего окна на рабочем столе может переключать на предыдущий:</p>

<pre><code>#!/bin/bash
SOCK="$XDG_RUNTIME_DIR/hypr/$HYPRLAND_INSTANCE_SIGNATURE/.socket2.sock"
LAST="1"
socat - "UNIX-CONNECT:$SOCK" | while read -r line; do
    case "$line" in
        workspace>>*)
            LAST="${line#workspace>>}"
            ;;
        windowclosed*)
            COUNT=$(hyprctl activeworkspace -j | jq -r '.windows')
            if [ "$COUNT" = "0" ]; then
                hyprctl dispatch workspace "$LAST"
            fi
            ;;
    esac
done</code></pre>

<p>В скрипте запоминается последний рабочий стол, а при закрытии окна проверяется количество оставшихся. Если окон не осталось, фокус возвращается на предыдущий стол. Подобные правила стоит тестировать вручную, чтобы не получить цикл переключений.</p>

<h2>Отладка</h2>

<pre><code># Проверить вывод JSON
hyprctl clients -j | jq . | head -40

# Убедиться, что сокет доступен
ls -l "$XDG_RUNTIME_DIR/hypr/$HYPRLAND_INSTANCE_SIGNATURE/"

# Посмотреть события вручную
socat - "UNIX-CONNECT:$XDG_RUNTIME_DIR/hypr/$HYPRLAND_INSTANCE_SIGNATURE/.socket2.sock" | head -10</code></pre>

<p>Если команда <code>socat</code> завершается ошибкой, проверьте переменную <code>XDG_RUNTIME_DIR</code> и права на каталог с сокетом. Скрипт должен запускаться от того же пользователя, что и сеанс Hyprland.</p>

<h2>Частые ошибки</h2>

<ul>
 <li>Пустой вывод JSON, проверьте, запущен ли композитор и флаг <code>-j</code></li>
 <li>Скрипт не видит сокет, проверьте переменные сеанса и путь к каталогу</li>
 <li>Модуль waybar не обновляется, уменьшите интервал и проверьте команду вручную</li>
 <li>Действие срабатывает слишком часто, добавьте проверку состояния перед отправкой команды</li>
</ul>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://wiki.hyprland.org/Configuring/Dispatchers/">Документация Hyprland: команды управления</a>, команды управления окнами</li>
 <li><a href="https://wiki.hyprland.org/IPC/">Документация Hyprland: <code>IPC</code></a>, сокет и события</li>
</ul>

<h2>Заключение</h2>

<p>Команда <code>hyprctl clients -j</code> даёт готовую структуру для скриптов, а подписка через сокет позволяет реагировать на события без опроса. Начните с простого вывода количества окон в waybar, затем добавьте логирование событий и только потом автоматические действия. Так каждый шаг можно проверить до того, как он повлияет на рабочий стол.</p>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/wayfire-kompozitory-obzor">Статья про обзор композиторов</a></small></p>
