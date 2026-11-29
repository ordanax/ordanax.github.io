---
layout: post
title: "Уровни записи микрофона: как выставить усиление"
description: "Как настроить громкость микрофона на Arch Linux: alsamixer и pactl, пики звука, аппаратное и программное усиление, проверка через volumedetect"
date: 2026-11-29 00:00:00 +0300
permalink: /urovni-zapisi-mikrofona
categories:
  - linux
  - arch linux
  - audio
tags:
  - arch-linux
  - alsa
  - pipewire
  - microphone
  - audio
---
<p>Слишком тихий микрофон заставляет собеседника переспрашивать, а слишком громкий искажает голос и даёт щелчки. Правильный уровень находится между этими крайностями. На Arch Linux его можно выставить через ALSA или PipeWire и проверить по пикам записи, а не на слух.</p>

<h2>Аппаратное усиление через alsamixer</h2>

<pre><code>alsamixer -c 0

# Клавиши:
# F4, показать Devices captures
# F6, выбрать звуковую карту
# стрелки влево и вправо, изменить уровень</code></pre>

<p>В столбце Capture выставьте усиление примерно на 60 или 70 процентов. Не ставьте максимум: вместе с голосом усиливается шум микрофона и электрические помехи. Сохранить состояние можно командой <code>alsactl store</code>.</p>

<h2>Программный уровень через pactl</h2>

<pre><code># Текущий уровень
pactl get-source-volume @DEFAULT_SOURCE@

# Поднять или опустить
pactl set-source-volume @DEFAULT_SOURCE@ 80%
pactl set-source-volume @DEFAULT_SOURCE@ +5%

# Снять блокировку
pactl set-source-mute @DEFAULT_SOURCE@ 0</code></pre>

<p>Программный уровень удобно менять на лету, но он не заменяет аппаратный. Сначала выставьте усиление в <code>alsamixer</code>, а затем подправьте громкость через <code>pactl</code> или <code>pavucontrol</code>.</p>

<h2>Проверка пиков записи</h2>

<pre><code># Пять секунд записи с измерением уровня
ffmpeg -f pulse -i default -t 5 -af volumedetect -f null - 2&gt;&amp;1 | grep -E 'mean_volume|max_volume'</code></pre>

<p>Для голоса max_volume должен оказаться в районе минус 12 или минус 6 децибел. Если значение близко к нулю, звук искажается, если ниже минус 25, микрофон слишком тихий. Говорите во время замера нормальным голосом.</p>

<h2>Осмотр узлов PipeWire</h2>

<pre><code># Список узлов и идентификаторы источников
pw-cli ls Node | grep -i -A3 capture

# Свойства выбранного узла
pw-cli info 42

# Источники через PulseAudio-совместимый интерфейс
pactl list sources | grep -E 'Name:|Volume:|Mute:'</code></pre>

<p>Идентификатор из <code>pw-cli ls Node</code> используют в команде <code>info</code>. Это полезно, когда один и тот же микрофон виден несколько раз и нужно понять, какой узел реально используется.</p>

<h2>Рекомендованный порядок настройки</h2>

<ol>
 <li>Подключите микрофон и выберите его источником по умолчанию</li>
 <li>В alsamixer выставьте усиление 60 или 70 процентов</li>
 <li>Проверьте запись через volumedetect и посмотрите пик</li>
 <li>Подправьте программный уровень через pactl до нужного диапазона</li>
 <li>Запишите короткий образец и прослушайте его в наушниках</li>
</ol>

<h2>Частые ошибки</h2>

<ul>
 <li>Максимальное усиление в alsamixer, из-за чего голос хрипит</li>
 <li>Микрофон не выбран по умолчанию, и уровень меняется не у того устройства</li>
 <li>Источник заблокирован, проверьте <code>pactl set-source-mute @DEFAULT_SOURCE@ 0</code></li>
 <li>Разные уровни в приложениях, каждое из них может применять свою обработку</li>
</ul>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://wiki.archlinux.org/title/Advanced_Linux_Sound_Architecture">ArchWiki: ALSA</a>, настройка уровня записи</li>
 <li><a href="https://wiki.archlinux.org/title/PipeWire">ArchWiki: PipeWire</a>, источники и уровни</li>
</ul>

<h2>Заключение</h2>

<p>Уровень микрофона настраивается в два этапа: аппаратное усиление в alsamixer и программная громкость в PipeWire. Проверяйте результат через <code>volumedetect</code>, держа пик между минус 12 и минус 6 децибел. Так голос будет громким, но без искажений.</p>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/shumopodavlenie-mikrofona">Статья про шумоподавление</a></small></p>
