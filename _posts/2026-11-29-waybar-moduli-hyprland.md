---
layout: post
title: "Waybar в Hyprland: модули и кастомизация панели"
description: "Как настроить waybar в Hyprland: структура конфига, встроенные и собственные модули, стили CSS, несколько мониторов и типичные ошибки"
date: 2026-11-29 21:14:33 +0300
permalink: /waybar-moduli-hyprland
categories:
  - linux
  - arch linux
  - wayland
tags:
  - arch-linux
  - hyprland
  - wayland
  - waybar
  - config
---
<p>Waybar это панель для Wayland, которая управляется текстовым конфигом и стилями. В Hyprland она показывает рабочие столы, заголовок окна, сеть, батарею и часы. Ниже разобрано, как устроен конфиг, как добавить собственный модуль и как заставить панель выглядеть одинаково на нескольких мониторах.</p>

<h2>Установка и запуск</h2>

<pre><code>sudo pacman -S waybar

# Запуск вручную
waybar &amp;

# Добавить в автозапуск Hyprland
# ~/.config/hypr/hyprland.conf
exec-once = waybar

# Проверить процесс
pgrep -a waybar</code></pre>

<p>Если панель не появилась, запустите команду в терминале: так сразу видно сообщение об ошибке. Чаще всего проблема в неверном конфиге или в отсутствии шрифтов.</p>

<h2>Структура конфига</h2>

<p>Файл лежит по пути <code>~/.config/waybar/config</code> и хранится в формате JSON:</p>

<pre><code>{
    "layer": "top",
    "position": "top",
    "height": 32,
    "spacing": 4,
    "modules-left": ["hyprland/workspaces", "hyprland/window"],
    "modules-center": ["clock"],
    "modules-right": ["network", "battery", "cpu", "memory", "tray"],
    "clock": {
        "format": "{:%H:%M}",
        "tooltip-format": "{:%d.%m.%Y}"
    }
}</code></pre>

<p>Поле <code>layer</code> определяет, над какими окнами находится панель, а <code>height</code> задаёт толщину. Списки модулей задают порядок слева, по центру и справа. Если модуль указан в списке, но не имеет настроек, он использует значения по умолчанию.</p>

<h2>Посмотреть доступные модули</h2>

<pre><code># Список встроенных модулей
waybar -m

# Проверить конфиг без запуска
waybar -c ~/.config/waybar/config -t

# Запустить с другим конфигом
waybar -c ~/.config/waybar/config-test</code></pre>

<p>Флаг <code>-t</code> проверяет синтаксис и показывает ошибку, если модуль написан с опечаткой. Перед перезапуском панели стоит выполнить именно его, чтобы не остаться без интерфейса.</p>

<h2>Собственный модуль</h2>

<p>Модуль типа <code>custom</code> выполняет команду и показывает её вывод. Пример со счётчиком окон:</p>

<pre><code>"custom/windows": {
    "exec": "hyprctl clients -j | jq 'length'",
    "interval": 3,
    "format": "Окон: {}",
    "tooltip-format": "Открыто окон: {}",
    "on-click": "hyprctl dispatch exec kitty"
}</code></pre>

<p>Добавьте имя модуля, например <code>custom/windows</code>, в один из списков <code>modules-left</code> или <code>modules-right</code>. Поле <code>interval</code> задаёт количество секунд между обновлениями, а <code>on-click</code> команду по нажатию.</p>

<p>Второй пример показывает активный рабочий стол:</p>

<pre><code>"custom/workspace": {
    "exec": "hyprctl activeworkspace -j | jq -r '.id'",
    "interval": 1,
    "format": "Стол: {}"
}</code></pre>

<p>Для однократного вывода вместо <code>interval</code> используйте <code>exec-once</code>. Это подходит для данных, которые меняются редко, например имени пользователя.</p>

<h2>Модуль рабочих столов Hyprland</h2>

<pre><code>"hyprland/workspaces": {
    "format": "{name}",
    "active-only": false,
    "all-outputs": false,
    "on-click": "activate",
    "on-scroll-up": "change_workspace -1",
    "on-scroll-down": "change_workspace 1"
}</code></pre>

<p>Параметр <code>all-outputs</code> показывает столы со всех мониторов. Для отдельной панели на каждом экране оставьте его выключенным, иначе списки будут дублироваться.</p>

<h2>Стили CSS</h2>

<p>Файл <code>~/.config/waybar/style.css</code> отвечает за внешний вид:</p>

<pre><code>* {
    font-family: sans-serif;
    font-size: 13px;
}

#waybar {
    background: #2e3440;
    color: #d8dee9;
    border-bottom: 2px solid #88c0d0;
}

#workspaces button {
    padding: 0 8px;
    color: #4c566a;
}

#workspaces button.active {
    color: #d8dee9;
    background: #434c5e;
}

#clock, #cpu, #memory {
    padding: 0 10px;
}</code></pre>

<p>Имена селекторов совпадают с именами модулей. Если стиль не применяется, проверьте, какой файл использует панель: путь можно задать флагом <code>-s</code>.</p>

<h2>Несколько мониторов</h2>

<p>Для каждого выхода можно создать отдельный конфиг со своим набором модулей:</p>

<pre><code>waybar -c ~/.config/waybar/config-main -s ~/.config/waybar/style.css &amp;
waybar -c ~/.config/waybar/config-second -s ~/.config/waybar/style.css &amp;</code></pre>

<p>В конфиге второго монитора укажите другой адрес через поле <code>output</code>:</p>

<pre><code>{
    "output": "HDMI-A-1",
    "modules-left": ["hyprland/workspaces"],
    "modules-right": ["clock"]
}</code></pre>

<p>Имена выходов берутся из <code>hyprctl monitors</code>. Если панель появляется не на том экране, проверьте точное написание имени.</p>

<h2>Перезапуск и отладка</h2>

<pre><code># Перезапустить панель
pkill waybar &amp;&amp; waybar &amp;

# Посмотреть ошибки
waybar 2&gt;&amp;1 | head -40

# Проверить команду модуля вручную
hyprctl clients -j | jq 'length'</code></pre>

<p>Если модуль показывает пустое значение, выполните его команду в терминале. Так сразу видно, проблема в самой команде или в конфиге панели.</p>

<h2>Частые ошибки</h2>

<ul>
 <li>Панель не стартует, проверьте конфиг через waybar -t</li>
 <li>Модуль пустой, выполните его команду вручную и проверьте установку jq</li>
 <li>Стили не применяются, укажите файл флагом -s</li>
 <li>Панели дублируются после reload, используйте exec-once в конфиге Hyprland</li>
 <li>Модуль обновляется слишком часто, увеличьте interval</li>
</ul>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://github.com/Alexays/Waybar/wiki">Документация Waybar</a>, модули и параметры</li>
 <li><a href="https://wiki.hyprland.org/Configuring/Variables/">Документация Hyprland</a>, автозапуск панели</li>
</ul>

<h2>Заключение</h2>

<p>Waybar настраивается парой файлов: JSON с модулями и CSS с внешним видом. Начните с минимального конфига, проверьте его флагом <code>-t</code> и добавьте один собственный модуль. Когда базовая панель работает, можно переходить к стилям и отдельным конфигам для каждого монитора.</p>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/hyprland-sobytiya-okna">Статья о событиях в Hyprland</a></small></p>
