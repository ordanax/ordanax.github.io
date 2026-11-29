---
layout: post
title: "Тест микрофона: команды и утилиты на Arch Linux"
description: "Как проверить микрофон на Arch Linux: arecord, pw-record, ffmpeg volumedetect, Sound Recorder и проверка уровня записи"
date: 2026-11-29 20:56:35 +0300
permalink: /test-mikrofona-komandy
categories:
  - linux
  - arch linux
  - audio
tags:
  - arch-linux
  - pipewire
  - alsa
  - microphone
  - audio
---
<p>Прежде чем разбираться, почему вас не слышно в звонке, стоит записать короткий образец и прослушать его. Это отделяет проблему микрофона от проблем приложения или сети. Ниже набор команд, которые закрывают этот вопрос за минуту.</p>

<h2>Найдите устройство записи</h2>

<pre><code># Устройства ALSA
arecord -l

# Источники PipeWire
pactl list short sources
wpctl status

# Источник по умолчанию
pactl info | grep -i 'Default Source'</code></pre>

<p>Если нужного микрофона нет в списках, проверьте подключение и Profiles карты в <code>pavucontrol</code>. Когда устройство видно, но не выбрано по умолчанию, назначьте его командой <code>pactl set-default-source</code>.</p>

<h2>Запись через arecord</h2>

<pre><code># Пять секунд записи в компакт-диск формате
arecord -d 5 -f cd -t wav тест.wav

# Запись с конкретного устройства
arecord -D hw:1,0 -d 5 -f cd -t wav тест.wav

# Прослушать результат
mpv тест.wav</code></pre>

<p>Команда <code>arecord</code> работает напрямую с ALSA и подходит для проверки самого устройства. Если здесь тишина, причина в микрофоне или в усилении, а не в браузере.</p>

<h2>Запись через PipeWire</h2>

<pre><code># Через совместимый с PulseAudio интерфейс
parec --format=s16le --rate=48000 --channels=1 --file-format=wav тест.wav

# Через утилиту PipeWire
pw-record --rate 48000 --channels 1 тест.wav

# Через ffmpeg
ffmpeg -f pulse -i default -t 5 тест.wav</code></pre>

<p>Остановите запись по истечении времени или клавишами Ctrl+C. Эти команды проверяют весь путь сигнала через звуковой сервер, включая выбранный источник и уровень.</p>

<h2>Измерение уровня</h2>

<pre><code># Записать пять секунд и показать уровень
ffmpeg -f pulse -i default -t 5 -af volumedetect -f null - 2&gt;&amp;1 \
  | grep -E 'mean_volume|max_volume'</code></pre>

<p>Для речи ориентируйтесь на пик от минус 12 до минус 6 децибел. Если максимум около нуля, звук искажается, а если ниже минус 25, микрофон почти не слышно.</p>

<h2>Графические утилиты</h2>

<p>В GNOME есть приложение «Диктофон» для быстрой записи. Универсальный вариант, Audacity: он показывает форму волны и позволяет увеличить участок, чтобы рассмотреть слабый сигнал. В <code>pavucontrol</code> на вкладке «Запись» можно одновременно видеть активность источника во время разговора.</p>

<h2>Полезные команды</h2>

<ul>
 <li><code>arecord -l</code>, список устройств записи</li>
 <li><code>arecord -d 5 -f cd тест.wav</code>, простая запись через ALSA</li>
 <li><code>pw-record</code>, запись через PipeWire</li>
 <li><code>ffmpeg -af volumedetect</code>, измерение уровня</li>
</ul>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://wiki.archlinux.org/title/Advanced_Linux_Sound_Architecture">ArchWiki: ALSA</a>, утилиты записи</li>
 <li><a href="https://wiki.archlinux.org/title/PipeWire">ArchWiki: PipeWire</a>, мониторинг источников</li>
</ul>

<h2>Заключение</h2>

<p>Начните с <code>arecord</code>, чтобы проверить микрофон напрямую, затем запишите образец через <code>pw-record</code> и измерьте уровень через <code>volumedetect</code>. Если оба файла содержат чистый голос, проблема находится в приложении или в настройках звонка, а не в микрофоне.</p>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/mikrofon-v-brauzere">Статья о микрофоне в браузере</a></small></p>
