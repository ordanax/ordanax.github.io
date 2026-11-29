---
layout: post
title: "Как читать логи загрузки: journalctl и dmesg"
description: "Практическое руководство по логам загрузки в Arch Linux: journalctl -b и -b -1, dmesg, фильтры по службам и времени, уровень ошибок, сохранение журнала и разбор типичных проблем"
date: 2026-11-29 21:50:37 +0300
permalink: /kak-chitat-logi-zagruzki
categories:
  - linux
  - arch linux
  - systemd
tags:
  - arch-linux
  - systemd
  - journalctl
  - dmesg
  - logs
---
<p>Когда система грузится дольше обычного или не запускается служба, ответ почти всегда есть в журнале. Ниже собраны команды, с которых удобно начать разбор: <code>journalctl</code> для сообщений <code>systemd</code> и <code>dmesg</code> для событий ядра.</p>

<h2>Журнал текущей загрузки</h2>

<pre><code># Все сообщения текущей загрузки
journalctl -b

# Только ошибки
journalctl -b -p err

# Последние сто строк без постраничного вывода
journalctl -b -n 100 --no-pager

# Журнал в реальном времени
journalctl -f</code></pre>

<p>Флаг <code>-b</code> ограничивает вывод текущей загрузкой. Уровень <code>-p err</code> оставляет ошибки и более серьёзные сообщения. Опция <code>--no-pager</code> удобна, если нужно скопировать вывод в текст или передать его другой команде.</p>

<h2>Предыдущая загрузка</h2>

<pre><code># Предыдущая загрузка
journalctl -b -1

# Две загрузки назад
journalctl -b -2

# Список сохранённых загрузок
journalctl --list-boots

# Выбрать загрузку по идентификатору
journalctl -b 8f3a1c...</code></pre>

<p>Ключ <code>-b -1</code> показывает журнал предыдущего включения. Это главный инструмент, когда проблема проявилась при прошлой загрузке, а сейчас воспроизвести её не удаётся. Если список загрузок короткий, проверьте настройки сохранения журнала.</p>

<h2>Службы и их сообщения</h2>

<pre><code># Сообщения одной службы
journalctl -u NetworkManager.service

# Текущая и предыдущая загрузка сразу
journalctl -u gdm.service -b -1

# Статус службы и последние строки
systemctl status sshd.service --no-pager

# Список неудачно завершившихся служб
systemctl --failed</code></pre>

<p>Флаг <code>-u</code> выбирает сообщения конкретной службы. Команда <code>systemctl --failed</code> показывает юниты, которые завершились ошибкой. Начните с неё, если известен только факт сбоя, но не известно, какой компонент виноват.</p>

<h2>Фильтр по времени</h2>

<pre><code># За последние пятнадцать минут
journalctl --since "15 min ago"

# За конкретный интервал
journalctl --since "2026-11-29 09:00" --until "2026-11-29 10:00"

# С today и yesterday
journalctl --since today

# Показать время в локальном формате
journalctl -b --since "09:00" --no-pager</code></pre>

<p>Временные фильтры помогают сузить поиск, если известен момент появления проблемы. Формат даты и времени должен соответствовать локальным настройкам. Для короткого окна удобнее <code>--since "15 min ago"</code>.</p>

<h2>Сообщения ядра через <code>dmesg</code></h2>

<pre><code># Последние события ядра
dmesg | tail -50

# Только ошибки и предупреждения
dmesg --level=err,warn

# Поиск по драйверу
dmesg | grep -i -E 'nvidia|wifi|usb'

# Читать журнал ядра через journalctl
journalctl -k -b</code></pre>

<p>Команда <code>dmesg</code> показывает сообщения кольцевого буфера ядра: драйверы, диски, сеть и аппаратные ошибки. Флаг <code>-k</code> у <code>journalctl</code> даёт похожий вывод с удобными фильтрами по времени и загрузкам.</p>

<h2>Уровни сообщений</h2>

<ul>
 <li><code>emerg</code>, система не пригодна к работе</li>
 <li><code>alert</code>, требует немедленных действий</li>
 <li><code>crit</code>, критическое состояние</li>
 <li><code>err</code>, ошибка</li>
 <li><code>warning</code>, предупреждение</li>
 <li><code>notice</code>, важное событие</li>
 <li><code>info</code>, обычное сообщение</li>
 <li><code>debug</code>, подробные сведения для разработки</li>
</ul>

<p>Для поиска неисправностей обычно хватает уровней <code>err</code> и <code>warning</code>. Уровень <code>debug</code> полезен только при целенаправленной отладке: он быстро заполняет вывод лишними строками.</p>

<h2>Поиск по тексту</h2>

<pre><code># Искать без учёта регистра
journalctl -b | grep -i -E 'fail|error|denied'

# Исключить шумные строки
journalctl -b -p err | grep -v 'known noise'

# Показать строки с контекстом
journalctl -b | grep -C 3 -i 'timeout'

# Вывести в файл
journalctl -b -p err --no-pager &gt; ~/boot-errors.txt</code></pre>

<p>Сочетание <code>-p err</code> и <code>grep</code> быстрее, чем чтение всего журнала. Ключ <code>-C 3</code> показывает три строки до и после совпадения: часто именно они объясняют, что произошло перед ошибкой.</p>

<h2>Сохранение журнала</h2>

<pre><code># Размер текущего журнала
journalctl --disk-usage

# Ограничить размер
sudo journalctl --vacuum-size=500M

# Оставить записи за семь дней
sudo journalctl --vacuum-time=7d

# Сохранить копию перед чисткой
journalctl -b -1 --no-pager &gt; ~/previous-boot.log</code></pre>

<p>Журнал занимает место на диске, поэтому его периодически чистят. Перед чисткой сохраните нужный вывод в домашний каталог. Если журнал вообще не сохраняется между загрузками, проверьте каталог <code>/var/log/journal</code> и права.</p>

<h2>Частые проблемы и что смотреть</h2>

<ul>
 <li>Медленная загрузка, смотрите <code>systemd-analyze blame</code> и долгие задачи</li>
 <li>Нет сети, проверьте <code>journalctl -u NetworkManager</code> и <code>dmesg</code> по драйверу</li>
 <li>Не стартует графический вход, смотрите <code>journalctl -u sddm -b -1</code></li>
 <li>Ошибки диска, ищите сообщения ядра через <code>dmesg --level=err,warn</code></li>
 <li>Отказ доступа к службе, ищите <code>denied</code> и права через <code>journalctl</code></li>
</ul>

<pre><code># Самые медленные службы загрузки
systemd-analyze blame | head -20

# Общее время загрузки
systemd-analyze

# Критическая цепочка
systemd-analyze critical-chain</code></pre>

<p>Команда <code>systemd-analyze</code> не заменяет журнал, но подсказывает, какую службу проверять в первую очередь. Время из <code>blame</code> не всегда равно причинам задержки: служба может ждать сеть или диск.</p>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://wiki.archlinux.org/title/Journal">ArchWiki: <code>journald</code></a>, настройка и запросы</li>
 <li><a href="https://www.freedesktop.org/software/systemd/man/latest/journalctl.html">Руководство <code>journalctl</code></a>, все флаги</li>
</ul>

<h2>Заключение</h2>

<p>Чтение логов начинается с трёх команд: <code>journalctl -b</code> для текущей загрузки, <code>journalctl -b -1</code> для предыдущей и <code>dmesg</code> для ядра. Добавьте фильтр по уровню, службе или времени и сохраните вывод в файл, если нужно разобрать его позже. Так поиск причины занимает минуты, а не часы.</p>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/bash-prodvinutye-praktiki">Статья про практики Bash</a></small></p>
