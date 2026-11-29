---
layout: post
title: "Hyprland: автоматический тайлинг и мастер-слои"
description: "Как работает раскладка окон в Hyprland: dwindle, master и monocle, параметры master, принудительное разделение и переключение раскладки на лету"
date: 2026-11-29 00:00:00 +0300
permalink: /hyprland-avtotajling-master
categories:
  - linux
  - arch linux
  - wayland
tags:
  - arch-linux
  - hyprland
  - wayland
  - tiling
  - config
---
<p>Hyprland раскладывает окна сам, но алгоритм можно выбрать. По умолчанию работает схема dwindle с постоянным делением области, а многим удобнее мастер-слой, где одно окно занимает большую часть экрана. Ниже разобраны доступные раскладки и параметры, которые влияют на размеры окон.</p>

<h2>Три раскладки</h2>

<pre><code># ~/.config/hypr/hyprland.conf
general {
    layout = dwindle
}

# Посмотреть текущую раскладку
hyprctl getoption general:layout

# Переключить без правки конфига
hyprctl setlayout master
hyprctl setlayout dwindle
hyprctl setlayout monocle</code></pre>

<p>Схема <code>dwindle</code> делит каждое новое окно пополам последнего. В <code>master</code> есть главная область и стек остальных окон. Режим <code>monocle</code> разворачивает окна на весь экран одно поверх другого и напоминает обычный рабочий стол.</p>

<h2>Параметры мастер-слоя</h2>

<pre><code>master {
    new_is_master = true
    new_on_top = false
    new_on_active = false
    mfact = 0.6
    always_center_master = false
}</code></pre>

<p>Параметр <code>mfact</code> задаёт долю экрана, которую занимает главное окно. Значение 0.6 означает, что мастер получит шестьдесят процентов ширины. Если <code>new_is_master</code> включено, каждое новое окно становится главным, а предыдущее уходит в стек.</p>

<pre><code># Сделать активное окно главным
hyprctl dispatch swapmaster

# Изменить долю мастера на лету
hyprctl dispatch setmfact +0.05
hyprctl dispatch setmfact -0.05</code></pre>

<p>Команды <code>swapmaster</code> и <code>setmfact</code> удобно повесить на клавиши. Тогда размеры можно подгонять прямо во время работы, не открывая конфиг.</p>

<h2>Параметры dwindle</h2>

<pre><code>dwindle {
    pseudotile = true
    force_split = 2
    preserve_split = true
    special_scale_factor = 0.8
}</code></pre>

<p><code>pseudotile</code> сохраняет размер окна, заданный вручную, но оставляет его в сетке. <code>force_split</code> определяет направление деления: ноль означает автоматический выбор, единица вертикальное деление, двойка горизонтальное. <code>preserve_split</code> запоминает направление после закрытия соседнего окна.</p>

<h2>Разная раскладка для рабочих столов</h2>

<pre><code># Правила для конкретных столов
workspace = 1, layout:master
workspace = 2, layout:dwindle
workspace = 3, layout:monocle

# Проверить результат
hyprctl workspaces
hyprctl activeworkspace -j | jq '.layoutName'</code></pre>

<p>Такие правила позволяют держать мастер-слой для чтения и обычную сетку для терминалов. Проверить активную раскладку можно через команду <code>hyprctl getoption general:layout</code> или поле в выводе активного стола.</p>

<h2>Исключения для окон</h2>

<pre><code># Не тайлить конкретные приложения
windowrule = float, class:^pavucontrol$
windowrule = float, title:^Настройки$

# Размер плавающего окна
windowrule = size 900 600, class:^kitty$</code></pre>

<p>Правила задаются регулярными выражениями, поэтому специальные символы стоит экранировать. Если правило не сработало, проверьте точное значение класса через <code>hyprctl clients</code>.</p>

<h2>Практические привязки</h2>

<pre><code>bind = $mainMod, F, togglefloating,
bind = $mainMod, space, swapmaster,
bind = $mainMod, plus, setmfact, +0.05
bind = $mainMod, minus, setmfact, -0.05

# Переключение всех окон на monocle
bind = $mainMod SHIFT, M, exec, hyprctl setlayout monocle</code></pre>

<p>После правки выполните <code>hyprctl reload</code>. Если привязка не работает, проверьте, не занята ли комбинация другим приложением.</p>

<h2>Частые ошибки</h2>

<ul>
 <li>Окна накладываются друг на друга, проверьте force_split и направление деления</li>
 <li>Мастер занимает весь экран, уменьшите mfact</li>
 <li>Размер окна не сохраняется, включите pseudotile</li>
 <li>Раскладка не меняется, используйте hyprctl setlayout для проверки</li>
 <li>Правило не применяется, сверьте класс окна через hyprctl clients</li>
</ul>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://wiki.hyprland.org/Configuring/Variables/">Документация Hyprland: layout</a>, параметры раскладок</li>
 <li><a href="https://wiki.hyprland.org/Configuring/Window-Rules/">Документация Hyprland: window rules</a>, исключения для окон</li>
</ul>

<h2>Заключение</h2>

<p>Hyprland позволяет подобрать раскладку под задачу: dwindle подходит для сети терминалов, master, для работы с одним главным окном, а monocle, для чтения. Измените <code>general.layout</code>, настройте <code>mfact</code> и добавьте привязки для переключения, чтобы подгонять окна без правки конфига.</p>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/tachskrin-wayland-libinput">Статья про тачскрин в Wayland</a></small></p>
