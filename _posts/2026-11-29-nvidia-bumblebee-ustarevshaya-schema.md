---
layout: post
title: "NVIDIA и bumblebee: устаревшая, но всё ещё живая схема"
description: "Когда на старом ноутбуке помогает bumblebee с bbswitch и primus, как настроить optirun и почему современный PRIME вытеснил эту схему"
date: 2026-11-29 00:00:00 +0300
permalink: /nvidia-bumblebee-ustarevshaya-schema
categories:
  - linux
  - arch linux
  - nvidia
tags:
  - arch-linux
  - nvidia
  - bumblebee
  - bbswitch
  - primus
---
<p>На старых ноутбуках с гибридной графикой до сих пор встречается связка bumblebee, bbswitch и primus. Она появилась задолго до современного механизма PRIME и решала ту же задачу: запускать отдельные программы на дискретной карте и экономить батарею в остальное время. Схема считается устаревшей, но на ноутбуках со старыми драйверами остаётся рабочим вариантом.</p>

<h2>Как работала эта схема</h2>

<p>Демон bumblebee держит второй графический сервер, а команда <code>optirun</code> направляет туда нужную программу. Модуль bbswitch отключает дискретную карту от питания, когда она не используется. Пакет primus вместо копирования картинки через шину ускоряет вывод и даёт команду <code>primusrun</code>.</p>

<p>Позже bumblebee появился официальный механизм PRIME с направленной загрузкой, и необходимость в стороннем демоне исчезла. На новых драйверах NVIDIA и в Wayland старая схема не поддерживается, поэтому её стоит использовать только там, где PRIME не работает.</p>

<h2>Когда схема ещё нужна</h2>

<ul>
 <li>Ноутбук со старой картой и драйвером NVIDIA 340 или 390, где нет поддержки направленной загрузки</li>
 <li>Старое ядро, на котором модуль bbswitch собирается без ошибок</li>
 <li>Только сеанс Xorg, без Wayland, когда <code>optirun</code> решает задачу одной командой</li>
 <li>Небольшая экономия батареи за счёт полного отключения карты через bbswitch</li>
</ul>

<h2>Установка на Arch Linux</h2>

<pre><code># Пакеты из AUR и репозиториев
yay -S bumblebee primus bbswitch-dkms nvidia

# Добавить пользователя в группу bumblebee
sudo gpasswd -a $USER bumblebee

# Включить службу
sudo systemctl enable --now bumblebeed</code></pre>

<h2>Настройка конфигурации</h2>

<p>Основной файл находится по пути <code>/etc/bumblebee/bumblebee.conf</code>. Проверьте несколько параметров:</p>

<pre><code>[bumblebeed]
Driver=nvidia
Bridge=primus
KeepUnusedXServer=false

[driver-nvidia]
KernelDriver=nvidia
ModuleName=nvidia
LibraryPath=/usr/lib/nvidia:/usr/lib32/nvidia
XorgModulePath=/usr/lib/nvidia/xorg,/usr/lib/xorg/modules</code></pre>

<p>Пути к библиотекам должны совпадать с путями установленного драйвера. После правки перезапустите службу <code>sudo systemctl restart bumblebeed</code>.</p>

<h2>Проверка работы</h2>

<pre><code># Какой графический процессор видит программа
optirun glxinfo | grep \"OpenGL renderer\"

# То же самое через primus
primusrun glxinfo | grep \"OpenGL renderer\"

# Состояние дискретной карты
cat /proc/acpi/bbswitch

# Запуск игры через primus
primusrun steam</code></pre>

<p>В выводе должен быть NVIDIA, а не встроенная графика. Если команда завершается ошибкой, смотрите журнал службы и логи второго графического сервера в каталоге <code>/var/log/bumblebee/</code>.</p>

<h2>Частые ошибки</h2>

<h3>Cannot access secondary GPU</h3>
<p>Проверьте, загружен ли модуль NVIDIA, совпадает ли версия драйвера с ядром и правильно ли указаны пути в конфиге. После обновления ядра часто помогает пересборка модуля из DKMS.</p>

<h3>Модуль bbswitch не загружается</h3>
<p>На новых ядрах модуль может не собираться из-за изменений в интерфейсе управления питанием. Тогда его просто удаляют и оставляют карту включённой, схема продолжает работать через <code>optirun</code>, но без экономии батареи.</p>

<h3>Конфликт с nvidia-prime</h3>
<p>Одновременно использовать две схемы выбора графического процессора не стоит. Удалите конфликтующие пакеты и оставьте один способ запуска программ.</p>

<h2>Переход на современный механизм</h2>

<p>Если драйвер и ядро поддерживают направленную загрузку, лучше перейти на <code>nvidia-prime</code> и запускать программы через <code>prime-run</code>. Это убирает лишнего демона, второй графический сервер и проблемы с конфигурацией. Подробнее о запуске игр через PRIME написано в статье про NVIDIA и Steam.</p>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://wiki.archlinux.org/title/Bumblebee">ArchWiki: Bumblebee</a>, настройка старой схемы</li>
 <li><a href="https://wiki.archlinux.org/title/PRIME">ArchWiki: PRIME</a>, современный способ выбора карты</li>
</ul>

<h2>Заключение</h2>

<p>Связка bumblebee, bbswitch и primus не исчезла, но стала инструментом для старого железа. Пока драйвер и ядро не поддерживают PRIME, она остаётся рабочим решением. На современной системе проще и надёжнее использовать <code>prime-run</code> и не держать дополнительный демон.</p>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/net-vyvoda-video-posle-obnovleniya">Статья о потере видеовывода после обновления</a></small></p>
