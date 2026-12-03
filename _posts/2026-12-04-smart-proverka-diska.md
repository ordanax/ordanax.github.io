---
layout: post
title: "SMART: проверка здоровья диска"
description: "Как читать атрибуты SMART, запускать короткий и длинный тест, отслеживать перераспределённые сектора и настроить уведомления о сбоях"
date: 2026-12-04 01:00:00 +0300
scheduled: true
permalink: /smart-proverka-diska
categories:
  - linux
  - arch linux
  - storage
tags:
  - arch-linux
  - storage
  - smart
  - diagnostics
---
<p>Диск редко умирает мгновенно. Обычно за несколько недель до отказа растут ошибки чтения, число переназначенных секторов и время ответа. <code>SMART</code> показывает эти признаки заранее, если уметь читать атрибуты и запускать тесты.</p>

<h2>Установка и доступ</h2>

<pre><code>sudo pacman -S smartmontools
sudo smartctl -i /dev/sda
sudo smartctl --scan
systemctl status smartd</code></pre>

<p><code>smartctl -i</code> показывает модель, серийный номер и поддержку <code>SMART</code>. Для <code>USB</code>-дисков может понадобиться ключ <code>-d sat</code> или <code>-d usbjmicron</code>. Служба <code>smartd</code> следит за атрибутами и пишет предупреждения в журнал.</p>

<h2>Атрибуты</h2>

<pre><code>sudo smartctl -A /dev/sda
sudo smartctl -H /dev/sda
sudo smartctl -a /dev/sda</code></pre>

<p>Ключ <code>-H</code> выводит общий итог: <code>PASSED</code> или <code>FAILED</code>. Но одного итога мало. Смотрите на атрибуты <code>Reallocated_Sector_Ct</code>, <code>Pending_Sector_Ct</code>, <code>Offline_Uncorrectable</code> и <code>UDMA_CRC_Error_Count</code>. Растущие значения важнее абсолютных.</p>

<ul>
  <li><code>Reallocated_Sector_Ct</code>: переназначенные сектора, рост говорит об износе;</li>
  <li><code>Pending_Sector_Ct</code>: сектора, которые не удалось прочитать;</li>
  <li><code>Offline_Uncorrectable</code>: ошибки, найденные при самотестировании;</li>
  <li><code>UDMA_CRC_Error_Count</code>: ошибки кабеля или контроллера;</li>
  <li><code>Power_On_Hours</code>: наработка, полезно для оценки возраста.</li>
</ul>

<h2>Запуск тестов</h2>

<pre><code>sudo smartctl -t short /dev/sda
sudo smartctl -l selftest /dev/sda
sudo smartctl -t long /dev/sda
sudo smartctl -l selftest /dev/sda</code></pre>

<p>Короткий тест занимает минуты и проверяет электронику и часть поверхности. Длинный читает весь диск и может идти часами. Результат появляется не сразу: команда <code>-l selftest</code> показывает журнал и процент выполнения.</p>

<h2>Автоматические проверки</h2>

<pre><code># /etc/smartd.conf
/dev/sda -a -o on -S on -s (S/../.././02|L/../../6/03) -m root

sudo systemctl enable --now smartd
journalctl -u smartd -b --no-pager | tail -20</code></pre>

<p>Строка в <code>smartd.conf</code> включает атрибуты, автоматические тесты и почтовое уведомление. Расписание задаётся в формате <code>тип/месяц/день/день_недели/час</code>. Для домашней машины достаточно короткого теста раз в сутки и длинного раз в неделю.</p>

<h2>Что делать при сбое</h2>

<ul>
  <li>сразу сделайте резервную копию важных файлов;</li>
  <li>сравните атрибуты с прошлым выводом, чтобы увидеть рост;</li>
  <li>проверьте кабель и порт при ошибках <code>CRC</code>;</li>
  <li>замените диск при растущих <code>Pending</code> и <code>Reallocated</code>;</li>
  <li>не запускайте длинный тест на диск, который уже сбоит, без копии.</li>
</ul>

<h2>Итог</h2>

<p>Начните с <code>smartctl -H</code> и <code>smartctl -A</code>: они дают быстрый ответ. Настройте <code>smartd</code> для регулярных проверок и уведомлений. Любой рост переназначенных или нечитаемых секторов считайте поводом сохранить данные и готовить замену диска.</p>
