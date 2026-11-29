---
layout: post
title: "Failed to initialize NVML: разбор ошибки nvidia-smi"
description: "Почему nvidia-smi пишет Failed to initialize NVML: несовпадение версий драйвера и ядра, DKMS, конфликт nvidia и nvidia-open, перезагрузка после обновления"
date: 2026-11-29 00:00:00 +0300
permalink: /nvml-inicializaciya
categories:
  - linux
  - arch linux
  - nvidia
tags:
  - arch-linux
  - nvidia
  - dkms
  - nvidia-smi
  - recovery
---
<p>Команда <code>nvidia-smi</code> внезапно перестала работать и выдаёт <code>Failed to initialize NVML</code>. Распространённая причина, версия модуля в ядре не совпадает с версией библиотек драйвера. Ниже разобрано, как быстро понять причину и восстановить работу без переустановки системы.</p>

<h2>Что означает ошибка</h2>

<p>NVML, это интерфейс библиотеки для управления картой. Команда <code>nvidia-smi</code> обращается к загруженному модулю ядра через этот интерфейс. Если модуль собран под другое ядро или от другой версии пакета, вызов завершается ошибкой. Чаще всего это происходит после <code>pacman -Syu</code>, когда обновились пакеты драйвера, а перезагрузка ещё не выполнялась.</p>

<h2>Шаг 1: проверьте версии</h2>

<pre><code># Версия активного ядра
uname -r

# Установленные пакеты драйвера
pacman -Q | grep -E '^(nvidia|nvidia-utils|nvidia-dkms|nvidia-open|linux)'

# Версия загруженного модуля
cat /proc/driver/nvidia/version

# Информация о файле модуля
modinfo nvidia | grep -E '^(version|filename):'</code></pre>

<p>Если версия в <code>/proc/driver/nvidia/version</code> отличается от версии пакета <code>nvidia-utils</code>, причина найдена. В этом случае чаще всего помогает обычная перезагрузка: новое ядро загрузит новый модуль.</p>

<h2>Шаг 2: посмотрите журнал загрузки</h2>

<pre><code># Сообщения драйвера в журнале ядра
sudo journalctl -b -k | grep -i nvidia

# Загружен ли модуль
lsmod | grep nvidia

# Файлы устройств NVIDIA
ls -l /dev/nvidia*</code></pre>

<p>Ищите сообщения о версии, несовпадении символов или отказе загрузки модуля. Если модуль не загружен вообще, проверьте заголовки ядра и сборку DKMS.</p>

<h2>Шаг 3: пересоберите модуль DKMS</h2>

<p>Для пакета <code>nvidia-dkms</code> модуль собирается под конкретное ядро. После обновления ядра старая сборка может остаться активной:</p>

<pre><code># Список сборок DKMS
dkms status

# Пересобрать модуль для текущего ядра
sudo dkms install --force -m nvidia -v &lt;версия&gt; -k $(uname -r)

# Или переустановить пакет целиком
sudo pacman -Syu nvidia-dkms nvidia-utils
sudo mkinitcpio -P
reboot</code></pre>

<p>Замените <code>&lt;версия&gt;</code> на версию из вывода <code>dkms status</code>. Для проприетарного варианта без DKMS достаточно полного обновления и перезагрузки.</p>

<h2>Шаг 4: проверьте конфликт драйверов</h2>

<p>Одновременная установка <code>nvidia</code> и <code>nvidia-open</code> приводит к конфликту файлов и нестабильной работе. Оставьте один вариант:</p>

<pre><code># Удалить ненужный вариант и поставить нужный
sudo pacman -Rns nvidia-open
sudo pacman -Syu nvidia
sudo mkinitcpio -P
reboot</code></pre>

<p>Для открытой ветки команды меняются наоборот: удалите <code>nvidia</code> и установите <code>nvidia-open</code>.</p>

<h2>Шаг 5: проверьте secure boot</h2>

<pre><code># Включён ли защищённый запуск
mokutil --sb-state

# Статус подписи модуля
modinfo nvidia | grep signer</code></pre>

<p>Если защищённый запуск включён, ядро может отклонить неподписанный модуль. Тогда нужно либо подписать модуль через MOK, либо отключить защищённый запуск в настройках прошивки. Для рабочего ноутбука предпочтительнее первый вариант.</p>

<h2>Частые причины и решения</h2>

<ul>
 <li>Обновление без перезагрузки, перезагрузитесь и повторите nvidia-smi</li>
 <li>Сборка DKMS под старое ядро, пересоберите модуль через dkms install</li>
 <li>Конфликт nvidia и nvidia-open, оставьте один пакет</li>
 <li>Защищённый запуск отклонил модуль, подпишите его или отключите проверку</li>
 <li>Остатки старого ядра в загрузчике, выберите актуальное ядро меню GRUB</li>
</ul>

<h2>Как убедиться, что проблема решена</h2>

<pre><code>nvidia-smi

# Версия модуля должна совпадать с версией пакета
cat /proc/driver/nvidia/version
pacman -Q nvidia-utils</code></pre>

<p>Команда должна вывести таблицу с состоянием карты, а версии в двух последних строках должны совпадать.</p>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://wiki.archlinux.org/title/NVIDIA">ArchWiki: NVIDIA</a>, установка и обновление драйвера</li>
 <li><a href="https://wiki.archlinux.org/title/Dynamic_Kernel_Module_Support">ArchWiki: DKMS</a>, сборка модулей под ядра</li>
</ul>

<h2>Заключение</h2>

<p><code>Failed to initialize NVML</code> почти всегда означает несовпадение версий модуля и библиотек. Начните с перезагрузки после обновления, затем проверьте DKMS и конфликт пакетов. Если загрузчик всё ещё предлагает старое ядро, проверьте, какая версия выбрана при старте системы.</p>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/gsync-freesync-arch">Статья про G-Sync и FreeSync</a></small></p>
