---
layout: post
title: "Громкость и плеер из консоли: pamixer, playerctl, горячие клавиши"
description: "Как менять громкость и управлять воспроизведением из терминала и привязать команды к клавишам в Wayland: pactl, pamixer, wpctl, playerctl"
date: 2026-11-29 00:00:00 +0300
permalink: /gromkost-iz-konsoli
categories:
  - linux
  - arch linux
  - audio
tags:
  - arch-linux
  - pipewire
  - pamixer
  - playerctl
  - wayland
---
<p>Горячие клавиши для громкости обычно работают «из коробки», но стоит сменить оболочку или добавить второй монитор, как мультимедийные клавиши перестают реагировать. На Arch Linux проще всего взять обработку в свои руки и прописать конкретные команды. Ниже набор рабочих рецептов.</p>

<h2>Установка утилит</h2>

<pre><code>sudo pacman -S pamixer playerctl pipewire-pulse</code></pre>

<p><code>pamixer</code> меняет громкость через совместимый с PulseAudio интерфейс, <code>playerctl</code> управляет плеерами через D-Bus. Для чистого Wayland можно обойтись <code>wpctl</code>, который входит в состав WirePlumber.</p>

<h2>Основные команды</h2>

<pre><code># Громкость выхода
pamixer --get-volume
pamixer --increase 5
pamixer --decrease 5

# Беззвучный режим
pamixer --toggle-mute
pamixer --get-mute

# Управление микрофоном
pamixer --default-source --toggle-mute

# Через wpctl
wpctl get-volume @DEFAULT_AUDIO_SINK@
wpctl set-volume @DEFAULT_AUDIO_SINK@ 5%+</code></pre>

<p>Если устройств несколько, укажите номер выхода через <code>pactl list short sinks</code> и используйте <code>pamixer --sink 2</code>. Это удобно, когда Bluetooth-наушники и проводная акустика подключены одновременно.</p>

<h2>Управление плеером</h2>

<pre><code># Список активных плееров
playerctl -l

# Пауза и воспроизведение
playerctl play-pause

# Следующая и предыдущая композиция
playerctl next
playerctl previous

# Управление конкретным приложением
playerctl --player=spotify play-pause</code></pre>

<p>Команда выбирает первый попавшийся плеер, поэтому при нескольких одновременно работающих приложениях лучше указывать имя через <code>--player</code>.</p>

<h2>Горячие клавиши в Wayland</h2>

<p>В Hyprland строки добавляются в <code>~/.config/hypr/hyprland.conf</code>:</p>

<pre><code>bind = , XF86AudioRaiseVolume, exec, pamixer --increase 5
bind = , XF86AudioLowerVolume, exec, pamixer --decrease 5
bind = , XF86AudioMute, exec, pamixer --toggle-mute
bind = , XF86AudioPlay, exec, playerctl play-pause
bind = , XF86AudioNext, exec, playerctl next
bind = , XF86AudioPrev, exec, playerctl previous</code></pre>

<p>В Sway конфигурация выглядит похоже, команды указываются после <code>bindsym</code>. В X11 те же действия прописываются через <code>bindkeys</code> или настройки оконного менеджера.</p>

<h2>Скрипт с уведомлением</h2>

<pre><code>#!/bin/bash
pamixer --increase 5
LEVEL=$(pamixer --get-volume)
notify-send "Громкость" "$LEVEL %"</code></pre>

<p>Сохраните файл, дайте ему права на запуск через <code>chmod +x</code> и привяжите к клавише вместо прямой команды. Так вы видите текущий уровень без открытия настроек звука.</p>

<h2>Частые проблемы</h2>

<ul>
 <li>Команда не находит выход, проверьте <code>pactl info</code> и наличие активного выхода</li>
 <li>Клавиши не работают в Wayland, проверьте, что привязка добавлена в конфиг оболочки</li>
 <li>Playerctl не видит плеер, убедитесь, что приложение поддерживает D-Bus и запущено</li>
 <li>Громкость меняется не на том устройстве, укажите выход явно через номер</li>
</ul>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://wiki.archlinux.org/title/PipeWire">ArchWiki: PipeWire</a>, совместимость с PulseAudio</li>
 <li><a href="https://wiki.archlinux.org/title/Playerctl">ArchWiki: Playerctl</a>, управление плеерами</li>
</ul>

<h2>Заключение</h2>

<p>Консольные утилиты дают предсказуемое управление звуком в любой оболочке. Возьмите <code>pamixer</code> или <code>wpctl</code> для громкости, <code>playerctl</code> для воспроизведения и привяжите команды к мультимедийным клавишам. Проверка через <code>pamixer --get-volume</code> покажет результат без догадок.</p>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/bluetooth-kodeki-aac-aptx">Статья про Bluetooth-кодеки</a></small></p>
