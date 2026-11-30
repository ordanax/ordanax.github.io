---
layout: post
title: "Терминальные эмуляторы: kitty, alacritty, foot и ghostty"
description: "Сравнение четырёх терминальных эмуляторов на Arch Linux: установка, конфиги, поддержка Wayland, вывод через видеокарту и выбор под свою задачу"
date: 2026-11-30 10:00:00 +0300
scheduled: true
permalink: /terminalnye-emulyatory-sravnenie
categories:
  - linux
  - arch linux
  - desktop
tags:
  - arch-linux
  - terminal
  - wayland
  - gpu
---
<p>Терминал остаётся основным инструментом в <code>Arch Linux</code>, и от выбора эмулятора зависит скорость вывода, работа со шрифтами и поведение в графическом сеансе. Ниже сравнены четыре популярных варианта: <code>kitty</code>, <code>alacritty</code>, <code>foot</code> и <code>ghostty</code>. Речь не о том, какой «лучший», а о том, у какого какие компромиссы.</p>

<h2>Установка</h2>

<pre><code># Три эмулятора есть в официальных репозиториях
sudo pacman -S kitty alacritty foot

# Четвёртый ставится из AUR
paru -S ghostty

# Проверить версии
kitty --version
alacritty --version
foot --version
ghostty --version</code></pre>

<p>Для <code>ghostty</code> нужен помощник для <code>AUR</code>. Если его нет, пакет можно собрать через <code>makepkg</code> вручную. Остальные эмуляторы обновляются вместе с системой и не требуют дополнительных источников.</p>

<h2>Общий подход к настройке</h2>

<pre><code>~/.config/kitty/kitty.conf
~/.config/alacritty/alacritty.toml
~/.config/foot/foot.ini
~/.config/ghostty/config</code></pre>

<p>У каждого эмулятора свой формат файла настроек. В <code>kitty</code> это простой список параметров, в <code>alacritty</code> новый формат на основе <code>toml</code>, у <code>foot</code> классический <code>ini</code>, а <code>ghostty</code> использует свой текстовик. Проверяйте синтаксис после обновления: разработчики иногда меняют имена ключей.</p>

<h2><code>kitty</code></h2>

<pre><code># ~/.config/kitty/kitty.conf
font_family      JetBrains Mono
font_size        11.0
scrollback_lines 5000
enable_kitty_keyboard yes
background       #1e1e1e
foreground       #d4d4d4</code></pre>

<p><code>kitty</code> использует собственный протокол для клавиатуры и поддерживает возможности, которых нет у других эмуляторов: каскадное использование шрифтов, картинки в выводе и удалённое управление окнами. За это приходится платить более крупным конфигом и привязкой к своим расширениям.</p>

<ul>
  <li>подходит тем, кто хочет максимум возможностей из коробки;</li>
  <li>хорошо работает в <code>Wayland</code> и <code>X11</code>;</li>
  <li>требует времени на освоение настроек;</li>
  <li>некоторые возможности работают только в связке с одноимённым протоколом.</li>
</ul>

<h2><code>alacritty</code></h2>

<pre><code># ~/.config/alacritty/alacritty.toml
[font]
size = 11.0

[font.normal]
family = "JetBrains Mono"

[scrolling]
history = 5000

[window]
opacity = 0.95</code></pre>

<p><code>alacritty</code> делает упор на скорость и минимализм. Встроенных вкладок и меню нет, зато есть предсказуемый конфиг и поддержка <code>GPU</code>. Практически все удобства достигаются связкой с <code>tmux</code> или оболочкой.</p>

<ul>
  <li>быстрый запуск и вывод;</li>
  <li>мало настроек, легко переносить конфиг между машинами;</li>
  <li>нет вкладок и справки внутри эмулятора;</li>
  <li>шрифты с лигатурами требуют отдельной настройки.</li>
</ul>

<h2><code>foot</code></h2>

<pre><code># ~/.config/foot/foot.ini
[main]
font=monospace:size=11
term=xterm-256color

[scrollback]
lines=5000

[colors]
foreground=d4d4d4
background=1e1e1e</code></pre>

<p><code>foot</code> создан для <code>Wayland</code> и использует его протокол напрямую, без прослойки <code>XWayland</code>. Он небольшой, быстро стартует и почти не тянет зависимости. Для пользователей <code>sway</code> или <code>hyprland</code> это часто самый спокойный выбор.</p>

<ul>
  <li>работа в <code>Wayland</code> без прослойки;</li>
  <li>небольшой размер и быстрый запуск;</li>
  <li>скромные возможности по сравнению с <code>kitty</code>;</li>
  <li>для <code>X11</code> придётся искать другой эмулятор.</li>
</ul>

<h2><code>ghostty</code></h2>

<pre><code># ~/.config/ghostty/config
font-family = JetBrains Mono
font-size = 11
scrollback-limit = 5000
theme = dark</code></pre>

<p><code>ghostty</code> также ориентирован на современные протоколы и вывод через видеокарту. У него встроенные вкладки, разделение окна и собственная система тем. Проект моложе остальных, поэтому детали поведения могут меняться между версиями.</p>

<ul>
  <li>вкладки и разделение окна без внешних инструментов;</li>
  <li>собственные темы и настройка клавиш;</li>
  <li>пакет из <code>AUR</code>, а не из официальных репозиториев;</li>
  <li>поведение может меняться при обновлении.</li>
</ul>

<h2>Что важно при выборе</h2>

<p>Обратите внимание на три вещи: как эмулятор работает с вашим сеансом, нужен ли вам вывод через видеокарту и насколько сложный конфиг вы готовы вести. Для чистого <code>Wayland</code> разумно начать с <code>foot</code> или <code>ghostty</code>. Для универсального варианта с богатыми возможностями возьмите <code>kitty</code>. Если нужен только быстрый терминал под управлением <code>tmux</code>, хватит <code>alacritty</code>.</p>

<p>Попробуйте каждый эмулятор неделю, не перенося сразу все настройки. Когда найдёте подходящий, положите конфиг в отдельный каталог с резервной копией, чтобы восстановить окружение после переустановки системы.</p>
