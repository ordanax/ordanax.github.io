---
layout: post
title: "Два микрофона одновременно: объединение через loopback"
description: "Как записать микрофон и системный звук вместе на Arch Linux: module-null-sink, module-loopback, монитор источника и настройка OBS"
date: 2026-11-29 20:57:08 +0300
permalink: /dva-mikrofona-obedinenie
categories:
  - linux
  - arch linux
  - audio
tags:
  - arch-linux
  - pipewire
  - wireplumber
  - microphone
  - recording
---
<p>Для записи стрима или подкаста нужен голос с микрофона и звук с компьютера в одном файле. Обычно система отдаёт приложению только один источник. На Arch Linux проблему решают виртуальный выход и модули пересылки звука, которые смешивают оба потока.</p>

<h2>Как это работает</h2>

<p>Создаётся пустой выход, в который направляются микрофон и звук приложений. У этого выхода есть монитор, источник, который и записывает программа. В результат попадают оба сигнала, при этом реальные динамики остаются свободными.</p>

<h2>Создание виртуального выхода</h2>

<pre><code># Пустой выход для смешивания
pactl load-module module-null-sink sink_name=mix sink_properties=device.description=Mix

# Переслать микрофон в виртуальный выход
pactl load-module module-loopback source=@DEFAULT_SOURCE@ sink=mix

# Переслать звук с реального выхода в виртуальный
pactl load-module module-loopback source=@DEFAULT_SINK@.monitor sink=mix

# Проверить результат
pactl list short sinks
pactl list short sources</code></pre>

<p>В списке источников появится <code>mix.monitor</code>. Именно его нужно выбрать в программе записи или в OBS в качестве микрофона.</p>

<h2>Запись и проверка</h2>

<pre><code># Записать пять секунд смешанного звука
parec --device=mix.monitor --format=s16le --rate=48000 \
  --channels=2 --file-format=wav запись.wav

# Прослушать
mpv запись.wav

# Посмотреть загруженные модули
pactl list short modules | grep -E 'null-sink|loopback'</code></pre>

<p>Говорите в микрофон и одновременно включите музыку. В записи должны быть слышны и голос, и музыка. Если слышно только одно, проверьте источник в команде <code>module-loopback</code>.</p>

<h2>Два физических микрофона</h2>

<p>Если нужно объединить именно два микрофона, а не микрофон и системный звук, загрузите модуль для каждого источника:</p>

<pre><code># Список источников с индексами
pactl list short sources

# Переслать два разных источника
pactl load-module module-loopback source=1 sink=mix
pactl load-module module-loopback source=2 sink=mix</code></pre>

<p>Индексы берите из вывода <code>pactl list short sources</code>. Если микрофоны имеют разную громкость, выровняйте её в <code>pavucontrol</code> на вкладке «Запись».</p>

<h2>Настройка в OBS</h2>

<p>Добавьте источник «Захват аудио», выберите устройство <code>mix.monitor</code> и отключите контроль мониторинга, чтобы не получить эхо. Проверьте индикатор уровня во время тестовой записи.</p>

<h2>Частые проблемы</h2>

<ul>
 <li>В записи только микрофон, проверьте второй источник с суффиксом monitor</li>
 <li>Появилось эхо, отключите мониторинг в программе записи</li>
 <li>Звук идёт с задержкой, модули loopback добавляют несколько миллисекунд</li>
 <li>Настройки исчезли после перезагрузки, модули живут только до конца сеанса</li>
</ul>

<h2>Как убрать модули</h2>

<pre><code># Индексы из pactl list short modules
pactl unload-module индекс_модуля

# Проверить, что виртуальный выход исчез
pactl list short sinks</code></pre>

<p>Чтобы закрепить схему, добавьте команды загрузки в автозапуск пользовательской сессии. Для разовых записей достаточно выполнять их вручную.</p>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://wiki.archlinux.org/title/PipeWire">ArchWiki: PipeWire</a>, виртуальные устройства</li>
 <li><a href="https://wiki.archlinux.org/title/PulseAudio">ArchWiki: PulseAudio</a>, модули loopback и null-sink</li>
</ul>

<h2>Заключение</h2>

<p>Объединение звука через <code>module-null-sink</code> и <code>module-loopback</code> работает в любой среде и не требует изменения системных настроек. Создайте виртуальный выход, перешлите нужные источники и записывайте с его монитора, а реальные устройства оставьте для прослушивания.</p>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/test-mikrofona-komandy">Статья про тест микрофона</a></small></p>
